#!/usr/bin/env python3
"""
Render knowledge-graph.json as a Mermaid flowchart for README.md.
Part of the sre-knowledge-base skill; the wiki root (e.g. ai-docs) holds data only.

Usage:
  python3 render_knowledge_graph_mermaid.py
  python3 render_knowledge_graph_mermaid.py --update-readme
  python3 render_knowledge_graph_mermaid.py --wiki-root ~/github/ai-docs --update-readme
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

MARKER_START = "<!-- kg-mermaid-start -->"
MARKER_END = "<!-- kg-mermaid-end -->"


def mermaid_safe_label(text: str, max_len: int = 36) -> str:
    t = text.replace('"', "'").strip()
    if len(t) > max_len:
        t = t[: max_len - 1] + "…"
    return t


def node_subgraph_key(n: dict) -> str:
    t = n.get("type", "module")
    meta = n.get("metadata") or {}
    if meta.get("scope") == "topic":
        return "topic"
    if n["id"].startswith("topic_"):
        return "topic"
    if t == "cluster":
        return "cluster"
    if t == "service":
        return "service"
    if t == "module" and n["id"].startswith("doc_repo_"):
        return "repo"
    return "other"


def node_subtitle(n: dict) -> str:
    """Return a short subtitle line from node metadata for richer labels."""
    meta = n.get("metadata") or {}
    parts: list[str] = []
    if meta.get("product"):
        parts.append(meta["product"])
    if meta.get("tier"):
        parts.append(meta["tier"])
    if meta.get("orchestrator"):
        parts.append(meta["orchestrator"])
    if meta.get("region"):
        parts.append(meta["region"])
    return " · ".join(parts)


# ── Canvas lesson 3: node shapes per entity type ──────────────────────────────
# Mirrors the canvas using rect/rounded/pill shapes per semantic role.
#   cluster → cylinder  [( )] — K8s / infra feel
#   service → rounded   ( )   — "soft" runtime entities
#   repo    → rectangle [ ]   — boxes of code
#   topic   → pill      ([ ]) — cross-cutting concepts
#   other   → rectangle [ ]
SHAPE = {
    "cluster": ("[(", ")]"),
    "service": ("(",  ")"),
    "repo":    ("[",  "]"),
    "topic":   ("([", "])"),
    "other":   ("[",  "]"),
}

# ── Canvas lesson 2: edge arrow style per relationship ────────────────────────
# Mirrors the canvas using dashed / solid / thick lines by connection type.
#   deployed_on  → solid arrow  (strong placement)
#   depends_on   → dashed arrow (looser coupling)
#   managed_by   → thick arrow  (ownership / control)
#   routes_to    → solid arrow
#   defined_in   → dashed arrow (documentary link)
ARROW = {
    "deployed_on": "-->",
    "depends_on":  "-.->",
    "managed_by":  "==>",
    "routes_to":   "-->",
    "defined_in":  "-.->",
}

REL_SHORT = {
    "managed_by":  "mgd_by",
    "depends_on":  "dep_on",
    "deployed_on": "on",
    "routes_to":   "→",
    "defined_in":  "in",
}


def build_mermaid(data: dict) -> str:
    nodes = data.get("nodes", data.get("entities", []))
    edges = data.get("edges", data.get("relationships", []))
    last_updated = data.get("last_updated", "")

    date_short = last_updated[:10] if last_updated else "unknown"

    by_sub: dict[str, list[dict]] = {
        "cluster": [],
        "service": [],
        "repo": [],
        "topic": [],
        "other": [],
    }
    for n in nodes:
        k = node_subgraph_key(n)
        if k not in by_sub:
            k = "other"
        by_sub[k].append(n)

    # ── Canvas lesson 1: hub auto-detection ───────────────────────────────────
    # The canvas highlighted ops cluster because it had the most connections.
    # Here we auto-detect any node with out-degree ≥ HUB_THRESHOLD and give it
    # a distinct hubNode style — no hardcoding required.
    HUB_THRESHOLD = 4
    out_degree: dict[str, int] = defaultdict(int)
    for e in edges:
        out_degree[e["from"]] += 1
    hub_nodes = {nid for nid, cnt in out_degree.items() if cnt >= HUB_THRESHOLD}

    lines: list[str] = [
        "%%{init: {'layout': 'elk', 'elk': {'mergeEdges': true, 'nodePlacementStrategy': 'SIMPLE'}}}%%",
        f"%% Auto-generated · {len(nodes)} nodes · {len(edges)} edges · {last_updated}",
        "flowchart LR",
        "  %% ── Styles (canvas-inspired) ──────────────────────────────────",
        "  classDef cNode    fill:#dbeafe,stroke:#3b82f6,color:#1e3a5f",
        "  classDef sNode    fill:#dcfce7,stroke:#22c55e,color:#14532d",
        "  classDef rNode    fill:#f3e8ff,stroke:#a855f7,color:#3b0764",
        "  classDef tNode    fill:#fef9c3,stroke:#eab308,color:#713f12",
        "  classDef nNode    fill:#fee2e2,stroke:#ef4444,color:#7f1d1d",
        "  classDef metaNode fill:#f8fafc,stroke:#94a3b8,color:#475569,font-size:11px",
        # hubNode: accent orange border + bold — mirrors canvas PEERING HUB highlight
        "  classDef hubNode  fill:#fff7ed,stroke:#f97316,color:#7c2d12,stroke-width:2px,font-weight:600",
    ]

    order = ("cluster", "service", "repo", "topic", "other")
    titles = {
        "cluster": "Clusters",
        "service": "Services",
        "repo":    "Repos",
        "topic":   "Topics",
        "other":   "Network",
    }
    cls_map = {
        "cluster": "cNode",
        "service": "sNode",
        "repo":    "rNode",
        "topic":   "tNode",
        "other":   "nNode",
    }
    node_class: dict[str, str] = {}

    for key in order:
        ns = by_sub.get(key, [])
        if not ns:
            continue
        lines.append(f'  subgraph {key}G["{titles[key]}"]')
        lines.append("    direction TB")
        open_b, close_b = SHAPE.get(key, ("[", "]"))
        for n in ns:
            nid  = n["id"]
            name = mermaid_safe_label(n.get("name", nid))
            sub  = node_subtitle(n)
            if sub:
                lab = f"{name}<br/><small>{mermaid_safe_label(sub, max_len=32)}</small>"
            else:
                lab = name
            # hub nodes get a ★ prefix so they stand out even before styles render
            if nid in hub_nodes:
                lab = f"★ {lab}"
            lines.append(f'    {nid}{open_b}"{lab}"{close_b}')
            node_class[nid] = cls_map[key]
            cf = n.get("canonical_file", "")
            if cf:
                lines.append(f'    click {nid} "{cf}"')
        lines.append("  end")

    # ── Edge emission ─────────────────────────────────────────────────────────
    # Canvas lesson 2 applied: different arrow syntax per relationship type.
    # Collapse repetitive fan-outs (≥THRESHOLD targets) into one summary edge.
    COLLAPSE_THRESHOLD = 4

    grouped: dict[tuple[str, str], list[tuple[str, str]]] = defaultdict(list)
    for e in edges:
        rel  = e.get("relationship", "")
        desc = e.get("description", "")
        grouped[(e["from"], rel)].append((e["to"], desc))

    for (frm, rel), to_descs in grouped.items():
        tos        = [t for t, _ in to_descs]
        first_desc = to_descs[0][1] if to_descs else ""
        arrow      = ARROW.get(rel, "-->")
        if first_desc and len(first_desc) <= 16:
            rlab = first_desc
        else:
            rlab = REL_SHORT.get(rel, rel)[:14]

        if len(tos) >= COLLAPSE_THRESHOLD:
            lines.append(f'  {frm} {arrow}|"{rlab} ×{len(tos)}"| {tos[0]}')
        else:
            for to in tos:
                lines.append(f"  {frm} {arrow}|{rlab}| {to}")

    # Footer node (canvas Source annotation equivalent)
    lines.append(f'  _meta_["📅 {date_short} · {len(nodes)} nodes · {len(edges)} edges"]')
    node_class["_meta_"] = "metaNode"

    # Apply classDef — hub nodes override their base type class
    lines.append("  %% Apply styles")
    for nid, cls in node_class.items():
        if nid in hub_nodes:
            lines.append(f"  class {nid} hubNode")
        else:
            lines.append(f"  class {nid} {cls}")

    return "\n".join(lines) + "\n"


def update_readme(readme: Path, mermaid_body: str) -> None:
    text = readme.read_text(encoding="utf-8")
    if MARKER_START not in text or MARKER_END not in text:
        print("README.md missing markers", file=sys.stderr)
        sys.exit(1)
    block = f"{MARKER_START}\n```mermaid\n{mermaid_body}```\n{MARKER_END}\n"
    new_text = re.sub(
        re.escape(MARKER_START) + r".*?" + re.escape(MARKER_END),
        block.rstrip() + "\n",
        text,
        count=1,
        flags=re.DOTALL,
    )
    readme.write_text(new_text, encoding="utf-8")
    print(f"Updated {readme}", file=sys.stderr)


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Build Mermaid from knowledge-graph.json; optionally patch README.md markers.",
    )
    ap.add_argument(
        "--wiki-root",
        type=Path,
        default=None,
        help="Directory containing knowledge-graph.json and README.md (default: ~/github/ai-docs).",
    )
    ap.add_argument(
        "--knowledge-graph",
        type=Path,
        default=None,
        help="Override path to knowledge-graph.json (else <wiki-root>/knowledge-graph.json).",
    )
    ap.add_argument(
        "--readme",
        type=Path,
        default=None,
        help="Override path to README.md (else <wiki-root>/README.md).",
    )
    ap.add_argument(
        "--update-readme",
        action="store_true",
        help="Write Mermaid into README between HTML markers.",
    )
    args = ap.parse_args()

    wiki_root = (
        args.wiki_root
        or Path(
            "~/github/ai-docs",
        ).expanduser()
    ).resolve()
    kg_path = (
        args.knowledge_graph.resolve()
        if args.knowledge_graph
        else wiki_root / "knowledge-graph.json"
    )
    readme_path = args.readme.resolve() if args.readme else wiki_root / "README.md"

    with kg_path.open(encoding="utf-8") as f:
        data = json.load(f)
    mermaid = build_mermaid(data)
    if args.update_readme:
        update_readme(readme_path, mermaid)
    else:
        sys.stdout.write(mermaid)


if __name__ == "__main__":
    main()
