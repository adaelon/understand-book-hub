#!/usr/bin/env python3
"""Zero-dependency CLI helper for querying `.ubk` (Understand Book Package, ubk.v1) files.

Uses only Python 3 standard library (`sqlite3`, `json`, `urllib`, `hashlib`) so any Coding Agent
on Windows, macOS, or Linux can inspect and query `.ubk` books without installing external tools.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import sys
import urllib.request
from pathlib import Path

UBK_APP_ID = 0x55424B31  # "UBK1"


def connect_ro(ubk_path: Path) -> sqlite3.Connection:
    if not ubk_path.is_file():
        raise SystemExit(f"Error: .ubk file not found: {ubk_path}")
    uri = ubk_path.resolve().as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    app_id = conn.execute("PRAGMA application_id").fetchone()[0]
    if app_id != UBK_APP_ID:
        raise SystemExit(
            f"Error: {ubk_path} is not a valid UBK1 package (application_id=0x{app_id:08x})"
        )
    return conn


def dump_json(obj: object) -> None:
    sys.stdout.buffer.write((json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def cmd_info(conn: sqlite3.Connection) -> None:
    meta = {r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM book_meta ORDER BY key")}
    dump_json(meta)


def cmd_guide(conn: sqlite3.Connection) -> None:
    rows = [dict(r) for r in conn.execute("SELECT * FROM agent_guide ORDER BY step")]
    dump_json(rows)


def cmd_spine(conn: sqlite3.Connection, limit: int) -> None:
    spine = [
        dict(r)
        for r in conn.execute(
            "SELECT ord, lid, role, heading, summary, key_stop_ids_json, depends_on_json "
            "FROM structure_spine ORDER BY ord LIMIT ?",
            (limit,),
        )
    ]
    throughlines = [
        dict(r)
        for r in conn.execute(
            "SELECT id, name, summary, lids_json FROM structure_throughlines ORDER BY id"
        )
    ]
    dump_json({"spine": spine, "throughlines": throughlines})


def cmd_stops(conn: sqlite3.Connection, stop_type: str | None, limit: int) -> None:
    if stop_type:
        rows = conn.execute(
            "SELECT id, lid, stop_type, title, reason, evidence_lids_json "
            "FROM structure_key_stops WHERE stop_type = ? LIMIT ?",
            (stop_type, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT id, lid, stop_type, title, reason, evidence_lids_json "
            "FROM structure_key_stops LIMIT ?",
            (limit,),
        ).fetchall()
    dump_json([dict(r) for r in rows])


def cmd_search(conn: sqlite3.Connection, keyword: str, limit: int) -> None:
    mode_row = conn.execute("SELECT value FROM book_meta WHERE key = 'package_mode'").fetchone()
    mode = mode_row["value"] if mode_row else "full"
    if mode != "full":
        raise SystemExit(
            "Error: package is in 'lens' (skeleton-only) mode; hydrate with local source.txt first "
            "or query `spine`, `formula`, `discourse`, and `concept`."
        )
    rows = conn.execute(
        "SELECT lid, kind, substr(text, 1, 260) AS preview "
        "FROM nodes_fts WHERE text LIKE ? LIMIT ?",
        (f"%{keyword}%", limit),
    ).fetchall()
    dump_json({"query": keyword, "count": len(rows), "hits": [dict(r) for r in rows]})


def cmd_formula(conn: sqlite3.Connection, query: str, limit: int) -> None:
    pat = f"%{query}%"
    rows = conn.execute(
        "SELECT p.formula_lid, f.latex, p.symbol, p.label, p.meaning, p.unit, p.domain, "
        "p.evidence_lids_json, f.overall_meaning "
        "FROM formula_parameters p JOIN formulas f USING(formula_lid) "
        "WHERE p.symbol LIKE ? OR p.meaning LIKE ? OR f.overall_meaning LIKE ? "
        "ORDER BY p.ord LIMIT ?",
        (pat, pat, pat, limit),
    ).fetchall()
    dump_json({"query": query, "count": len(rows), "parameters": [dict(r) for r in rows]})


def cmd_discourse(conn: sqlite3.Connection, query: str, limit: int) -> None:
    pat = f"%{query}%"
    rows = conn.execute(
        "SELECT lid, mode, local_function, rhetorical_move, local_summary, relations_json "
        "FROM discourse WHERE lid = ? OR local_summary LIKE ? OR local_function = ? LIMIT ?",
        (query, pat, query, limit),
    ).fetchall()
    dump_json({"query": query, "count": len(rows), "items": [dict(r) for r in rows]})


def cmd_concept(conn: sqlite3.Connection, query: str, limit: int) -> None:
    pat = f"%{query}%"
    cols = {r[1] for r in conn.execute("PRAGMA table_info(concepts)")}
    if "aliases_json" in cols:
        nodes = [
            dict(r)
            for r in conn.execute(
                "SELECT id, node_type, name, aliases_json, source_lid, occurrences_json "
                "FROM concepts WHERE name LIKE ? OR aliases_json LIKE ? OR id LIKE ? LIMIT ?",
                (pat, pat, pat, limit),
            )
        ]
    else:
        nodes = [
            dict(r)
            for r in conn.execute(
                "SELECT id, node_type, name, source_lid, occurrences_json "
                "FROM concepts WHERE name LIKE ? OR id LIKE ? LIMIT ?",
                (pat, pat, limit),
            )
        ]
    ids = [n["id"] for n in nodes[:10]]
    edges = []
    if ids:
        placeholders = ",".join("?" for _ in ids)
        edges = [
            dict(r)
            for r in conn.execute(
                f"SELECT source, target, edge_type, direction, scope, weight FROM concept_edges "
                f"WHERE source IN ({placeholders}) OR target IN ({placeholders}) LIMIT ?",
                [*ids, *ids, limit],
            )
        ]
    dump_json({"query": query, "concepts": nodes, "edges": edges})


def cmd_read(conn: sqlite3.Connection, lid: str) -> None:
    rows = [
        dict(r)
        for r in conn.execute(
            "SELECT lid, parent_lid, depth, kind, is_leaf, heading, text "
            "FROM nodes WHERE lid = ? OR parent_lid = ? ORDER BY ord",
            (lid, lid),
        )
    ]
    if not rows:
        raise SystemExit(f"Error: LID `{lid}` not found")
    dump_json({"lid": lid, "nodes": rows})


def cmd_download(catalog_path: Path, book_id: str, out_dir: Path) -> None:
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    entry = next((b for b in catalog.get("books", []) if b["book_id"] == book_id), None)
    if not entry:
        available = ", ".join(b["book_id"] for b in catalog.get("books", []))
        raise SystemExit(f"Error: book_id `{book_id}` not in catalog. Available: {available}")
    url = entry.get("download_url")
    if not url:
        raise SystemExit(f"Error: book `{book_id}` has no download_url yet")
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / entry["file_name"]
    print(f"Downloading {book_id} -> {dest} ...", file=sys.stderr)
    urllib.request.urlretrieve(url, dest)
    actual_sha = hashlib.sha256(dest.read_bytes()).hexdigest()
    expected_sha = entry["sha256"]
    if actual_sha != expected_sha:
        dest.unlink(missing_ok=True)
        raise SystemExit(
            f"Error: SHA-256 mismatch for {dest.name}: expected {expected_sha}, got {actual_sha}"
        )
    dump_json({"ok": True, "book_id": book_id, "path": str(dest), "sha256": actual_sha})


def main() -> None:
    parser = argparse.ArgumentParser(description="Query `.ubk` Agent-Native Book packages.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    for simple in ("info", "guide"):
        p = sub.add_parser(simple)
        p.add_argument("ubk", type=Path)

    p_spine = sub.add_parser("spine")
    p_spine.add_argument("ubk", type=Path)
    p_spine.add_argument("--limit", type=int, default=40)

    p_stops = sub.add_parser("stops")
    p_stops.add_argument("ubk", type=Path)
    p_stops.add_argument("--type", dest="stop_type", default=None)
    p_stops.add_argument("--limit", type=int, default=30)

    for qcmd in ("search", "formula", "discourse", "concept"):
        p = sub.add_parser(qcmd)
        p.add_argument("ubk", type=Path)
        p.add_argument("query")
        p.add_argument("--limit", type=int, default=15)

    p_read = sub.add_parser("read")
    p_read.add_argument("ubk", type=Path)
    p_read.add_argument("lid")

    p_dl = sub.add_parser("download")
    p_dl.add_argument("book_id")
    p_dl.add_argument(
        "--catalog",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "catalog.json",
    )
    p_dl.add_argument("--out-dir", type=Path, default=Path(".books"))

    args = parser.parse_args()
    if args.cmd == "download":
        cmd_download(args.catalog, args.book_id, args.out_dir)
        return

    conn = connect_ro(args.ubk)
    try:
        if args.cmd == "info":
            cmd_info(conn)
        elif args.cmd == "guide":
            cmd_guide(conn)
        elif args.cmd == "spine":
            cmd_spine(conn, args.limit)
        elif args.cmd == "stops":
            cmd_stops(conn, args.stop_type, args.limit)
        elif args.cmd == "search":
            cmd_search(conn, args.query, args.limit)
        elif args.cmd == "formula":
            cmd_formula(conn, args.query, args.limit)
        elif args.cmd == "discourse":
            cmd_discourse(conn, args.query, args.limit)
        elif args.cmd == "concept":
            cmd_concept(conn, args.query, args.limit)
        elif args.cmd == "read":
            cmd_read(conn, args.lid)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
