#!/usr/bin/env python3
"""Export `spaces-llm-20261208.ubk` into a 1:1 `spaces-index`-aligned Static Cloud Lens (`spaces-lens/`).

Generates zero-backend static JSON endpoints for GitHub Pages so:
1. Local Coding Agents (Codex, Claude Code, Cursor) can query cross-article reasoning throughlines
   and 11,615 formula parameter definitions with ZERO binary installation and ZERO 239 MB download,
   pulling verbatim verified Markdown directly from `caojiaolong.github.io/spaces-index/mirror/<id>/article.md`.
2. Static web readers (such as `spaces-index`) can optionally fetch `spaces-lens/articles/<id>.json`
   on demand (~15-35 KB) to display formula symbol tables and cross-article prerequisites while
   keeping original author prose strictly separated from system-generated interpretation.
"""

from __future__ import annotations

import json
import re
import sqlite3
import unicodedata
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

SPACES_INDEX_BASE = "https://caojiaolong.github.io/spaces-index"
HUB_PAGES_BASE = "https://adaelon.github.io/understand-book-hub"
PART_LIDS = tuple(f"1.{i}" for i in range(9, 19))


def norm_title(s: str | None) -> str:
    s = unicodedata.normalize("NFKC", s or "").casefold()
    return re.sub(r"[\s\W_]+", "", s)


def article_root_lid(lid: str) -> str | None:
    parts = lid.split(".")
    if len(parts) >= 3 and f"{parts[0]}.{parts[1]}" in PART_LIDS:
        return f"{parts[0]}.{parts[1]}.{parts[2]}"
    return None


def main() -> None:
    hub_root = Path(__file__).resolve().parent.parent
    repo_root = hub_root.parent
    ubk_path = repo_root / "docs" / "evidence" / "ubk-20261209" / "packages" / "spaces-llm-20261208.ubk"
    out_dir = hub_root / "spaces-lens"
    articles_dir = out_dir / "articles"
    articles_dir.mkdir(parents=True, exist_ok=True)

    print("1. Fetching live spaces-index catalog.json ...")
    req = urllib.request.Request(
        f"{SPACES_INDEX_BASE}/catalog.json",
        headers={"User-Agent": "UnderstandBookHub-LensBuilder/1.0"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        si_catalog = json.loads(resp.read().decode("utf-8"))

    by_id = {p["id"]: p for p in si_catalog["posts"]}
    by_title = {norm_title(p["title"]): p for p in si_catalog["posts"]}

    conn = sqlite3.connect(ubk_path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row

    # Part headings (1.9 .. 1.18)
    spine_rows = [dict(r) for r in conn.execute("SELECT * FROM structure_spine ORDER BY ord")]
    part_headings = {r["lid"]: r["heading"] for r in spine_rows}

    # 2. Align all 495 depth=3 articles to spaces-index post_id
    print("2. Aligning 495 articles in .ubk to spaces-index post IDs ...")
    placeholders = ",".join("?" for _ in PART_LIDS)
    raw_articles = conn.execute(
        f"SELECT lid, parent_lid, heading, ord FROM nodes "
        f"WHERE depth=3 AND kind='section' AND parent_lid IN ({placeholders}) ORDER BY ord",
        PART_LIDS,
    ).fetchall()

    lid_to_post_id: dict[str, str] = {}
    post_id_to_meta: dict[str, dict] = {}

    for row in raw_articles:
        alid = row["lid"]
        heading = row["heading"] or ""
        leaves = conn.execute(
            "SELECT text FROM nodes WHERE (lid LIKE ? OR parent_lid=?) AND is_leaf=1 ORDER BY ord LIMIT 8",
            (alid + ".%", alid),
        ).fetchall()
        joined = "\n".join((r["text"] or "") for r in leaves)
        m = re.search(r"spaces\.ac\.cn/archives/(\d+)", joined)
        pid = None
        if m and m.group(1) in by_id:
            pid = m.group(1)
        elif norm_title(heading) in by_title:
            pid = by_title[norm_title(heading)]["id"]
        if not pid:
            raise RuntimeError(f"Unmatched article: {alid} {heading}")

        si_post = by_id[pid]
        lid_to_post_id[alid] = pid
        post_id_to_meta[pid] = {
            "post_id": pid,
            "title": si_post["title"],
            "ubk_heading": heading,
            "date": si_post.get("date"),
            "topics": si_post.get("topics") or [],
            "series": si_post.get("series"),
            "series_index": si_post.get("seriesIndex"),
            "source_tags": si_post.get("sourceTags") or [],
            "source_summary": si_post.get("sourceSummary"),
            "part_lid": row["parent_lid"],
            "part_heading": part_headings.get(row["parent_lid"], ""),
            "ubk_lid": alid,
            "spaces_url": f"https://spaces.ac.cn/archives/{pid}",
            "spaces_index_read_url": f"{SPACES_INDEX_BASE}/article/{pid}/",
            "spaces_index_markdown_url": f"{SPACES_INDEX_BASE}/mirror/{pid}/article.md",
            "lens_url": f"{HUB_PAGES_BASE}/spaces-lens/articles/{pid}.json",
        }

    print(f"   Aligned {len(lid_to_post_id)} articles -> {len(post_id_to_meta)} unique post IDs.")

    # 3. Group key_stops, formulas + formula_parameters, discourse by article root LID
    print("3. Indexing formulas (11,615), parameters, key stops, and discourse moves ...")
    stops_by_alid: dict[str, list[dict]] = defaultdict(list)
    for r in conn.execute("SELECT id, lid, stop_type, title, reason FROM structure_key_stops"):
        alid = article_root_lid(r["lid"])
        if alid in lid_to_post_id:
            stops_by_alid[alid].append(
                {
                    "id": r["id"],
                    "lid": r["lid"],
                    "stop_type": r["stop_type"],
                    "title": r["title"],
                    "reason": r["reason"],
                }
            )

    params_by_flid: dict[str, list[dict]] = defaultdict(list)
    for r in conn.execute(
        "SELECT formula_lid, symbol, label, meaning, unit, domain FROM formula_parameters ORDER BY ord"
    ):
        item = {"symbol": r["symbol"], "meaning": r["meaning"]}
        if r["label"]:
            item["label"] = r["label"]
        if r["unit"]:
            item["unit"] = r["unit"]
        if r["domain"]:
            item["domain"] = r["domain"]
        params_by_flid[r["formula_lid"]].append(item)

    formulas_by_alid: dict[str, list[dict]] = defaultdict(list)
    total_formulas_exported = 0
    for r in conn.execute("SELECT formula_lid, latex, overall_meaning FROM formulas"):
        alid = article_root_lid(r["formula_lid"])
        if alid in lid_to_post_id:
            total_formulas_exported += 1
            formulas_by_alid[alid].append(
                {
                    "formula_lid": r["formula_lid"],
                    "latex": (r["latex"] or "").strip(),
                    "overall_meaning": r["overall_meaning"],
                    "parameters": params_by_flid.get(r["formula_lid"], []),
                }
            )

    discourse_by_alid: dict[str, list[dict]] = defaultdict(list)
    for r in conn.execute(
        "SELECT lid, mode, local_function, rhetorical_move, local_summary FROM discourse"
    ):
        alid = article_root_lid(r["lid"])
        if alid in lid_to_post_id:
            discourse_by_alid[alid].append(
                {
                    "lid": r["lid"],
                    "local_function": r["local_function"],
                    "rhetorical_move": r["rhetorical_move"],
                    "summary": r["local_summary"],
                }
            )

    # 4. Build concept router & cross-article concept graph
    print("4. Building cross-article concept router and dependency edges ...")
    concept_info: dict[str, dict] = {}
    concept_to_pids: dict[str, list[str]] = {}
    pid_to_concepts: dict[str, list[dict]] = defaultdict(list)

    for r in conn.execute("SELECT id, node_type, name, source_lid, occurrences_json FROM concepts"):
        cid = r["id"]
        ctype = r["node_type"]
        cname = (r["name"] or "").strip()
        if not cname or len(cname) > 64:
            continue
        occs = json.loads(r["occurrences_json"] or "[]")
        if r["source_lid"]:
            occs = [r["source_lid"], *occs]
        pids_ordered: list[str] = []
        seen_p: set[str] = set()
        for olid in occs:
            alid = article_root_lid(olid)
            if alid and alid in lid_to_post_id:
                pid = lid_to_post_id[alid]
                if pid not in seen_p:
                    seen_p.add(pid)
                    pids_ordered.append(pid)
        if not pids_ordered:
            continue
        concept_info[cid] = {"id": cid, "type": ctype, "name": cname, "pids": pids_ordered}
        concept_to_pids[cid] = pids_ordered
        if ctype != "claim":
            for pid in pids_ordered[:12]:
                pid_to_concepts[pid].append({"name": cname, "type": ctype, "span_articles": len(pids_ordered)})

    # Cross-article links via concept_edges + shared rare concepts + throughlines + series
    related_scores: dict[str, dict[str, dict]] = defaultdict(dict)

    def add_relation(p1: str, p2: str, rel: str, via: str, weight: float = 1.0) -> None:
        if p1 == p2 or p1 not in post_id_to_meta or p2 not in post_id_to_meta:
            return
        cur = related_scores[p1].get(p2)
        if cur is None:
            related_scores[p1][p2] = {"relation": rel, "via": [via], "score": weight}
        else:
            cur["score"] += weight
            if via not in cur["via"] and len(cur["via"]) < 4:
                cur["via"].append(via)

    # Series neighbors
    by_series: dict[str, list[dict]] = defaultdict(list)
    for meta in post_id_to_meta.values():
        if meta["series"]:
            by_series[meta["series"]].append(meta)
    for sname, items in by_series.items():
        items.sort(key=lambda x: (x["series_index"] is None, x["series_index"] or 0, x["date"] or ""))
        for idx, item in enumerate(items):
            if idx > 0:
                add_relation(item["post_id"], items[idx - 1]["post_id"], "series_prev", f"同系列前篇：{sname}", 5.0)
            if idx + 1 < len(items):
                add_relation(item["post_id"], items[idx + 1]["post_id"], "series_next", f"同系列后篇：{sname}", 5.0)

    # Throughlines resolved to articles
    throughlines_out = []
    for r in conn.execute("SELECT * FROM structure_throughlines ORDER BY id"):
        ev_lids = json.loads(r["evidence_lids_json"] or "[]") + json.loads(r["lids_json"] or "[]")
        tl_articles = []
        seen_tl: set[str] = set()
        for elid in ev_lids:
            alid = article_root_lid(elid)
            if alid and alid in lid_to_post_id:
                pid = lid_to_post_id[alid]
                if pid not in seen_tl:
                    seen_tl.add(pid)
                    m = post_id_to_meta[pid]
                    tl_articles.append(
                        {
                            "post_id": pid,
                            "title": m["title"],
                            "ubk_lid": alid,
                            "spaces_url": m["spaces_url"],
                            "spaces_index_read_url": m["spaces_index_read_url"],
                        }
                    )
        for i in range(len(tl_articles)):
            for j in range(len(tl_articles)):
                if i != j:
                    add_relation(
                        tl_articles[i]["post_id"],
                        tl_articles[j]["post_id"],
                        "throughline",
                        f"主线脉络：{r['name']}",
                        3.5,
                    )
        throughlines_out.append(
            {
                "id": r["id"],
                "name": r["name"],
                "summary": r["summary"],
                "articles": tl_articles,
            }
        )

    # Concept edges across distinct articles
    for r in conn.execute("SELECT source, target, edge_type, weight FROM concept_edges"):
        c1 = concept_info.get(r["source"])
        c2 = concept_info.get(r["target"])
        if not c1 or not c2:
            continue
        if len(c1["pids"]) <= 6 and len(c2["pids"]) <= 6:
            via_label = f"{c1['name']} -> {c2['name']}"
            for p1 in c1["pids"][:3]:
                for p2 in c2["pids"][:3]:
                    if p1 != p2:
                        add_relation(p1, p2, r["edge_type"], via_label, float(r["weight"] or 1.0))

    # Shared specific concepts (occurring in 2..=8 articles)
    for cid, cinfo in concept_info.items():
        pids = cinfo["pids"]
        if cinfo["type"] != "claim" and 2 <= len(pids) <= 8:
            for p1 in pids:
                for p2 in pids:
                    if p1 != p2:
                        add_relation(p1, p2, "shared_concept", cinfo["name"], 1.5)

    # 5. Write per-article `spaces-lens/articles/<post_id>.json`
    print("5. Writing 495 per-article lens JSON files ...")
    articles_summary = []
    for alid, pid in lid_to_post_id.items():
        meta = post_id_to_meta[pid]
        formulas = formulas_by_alid.get(alid, [])
        stops = stops_by_alid.get(alid, [])
        disc = discourse_by_alid.get(alid, [])

        # Deduplicate & rank top concepts for this article
        seen_cnames: set[str] = set()
        top_concepts = []
        for c in sorted(pid_to_concepts.get(pid, []), key=lambda x: (x["span_articles"] == 1, -x["span_articles"])):
            if c["name"] not in seen_cnames:
                seen_cnames.add(c["name"])
                top_concepts.append(c["name"])
            if len(top_concepts) >= 18:
                break

        # Top 8 related articles
        rel_items = sorted(
            related_scores.get(pid, {}).items(),
            key=lambda kv: -kv[1]["score"],
        )[:8]
        related_out = [
            {
                "post_id": rpid,
                "title": post_id_to_meta[rpid]["title"],
                "relation": rinfo["relation"],
                "via": rinfo["via"],
                "spaces_index_read_url": post_id_to_meta[rpid]["spaces_index_read_url"],
                "lens_url": post_id_to_meta[rpid]["lens_url"],
            }
            for rpid, rinfo in rel_items
        ]

        article_lens = {
            "schema_version": "ubk-cloud-lens.v1",
            "post_id": pid,
            "title": meta["title"],
            "date": meta["date"],
            "topics": meta["topics"],
            "series": meta["series"],
            "series_index": meta["series_index"],
            "part_lid": meta["part_lid"],
            "part_heading": meta["part_heading"],
            "ubk_lid": alid,
            "attribution": {
                "original_author": "苏剑林",
                "original_site": "科学空间 (Scientific Spaces)",
                "original_url": meta["spaces_url"],
                "original_license": "CC BY-NC-ND 2.5 CN (https://spaces.ac.cn/archives/6508)",
                "upstream_mirror_project": "caojiaolong/spaces-index",
                "spaces_index_read_url": meta["spaces_index_read_url"],
                "spaces_index_markdown_url": meta["spaces_index_markdown_url"],
                "interpretation_layer_notice": (
                    "本文件中的公式符号拆解（formulas/parameters）、关键停靠点（key_stops）、"
                    "论证职能（discourse）与跨篇关联（related_articles）均由 Understand Book 预构建系统自动生成，"
                    "属于外部系统导读层，非苏剑林老师本人撰写，亦不替代原文。需核对完整推导原文，请拉取 spaces_index_markdown_url 或访问 original_url。"
                ),
            },
            "source_summary": meta["source_summary"],
            "stats": {
                "formula_count": len(formulas),
                "parameter_count": sum(len(f["parameters"]) for f in formulas),
                "key_stop_count": len(stops),
                "discourse_count": len(disc),
            },
            "top_concepts": top_concepts,
            "key_stops": stops,
            "formulas": formulas,
            "discourse": disc,
            "related_articles": related_out,
        }
        (articles_dir / f"{pid}.json").write_text(
            json.dumps(article_lens, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )

        articles_summary.append(
            {
                "post_id": pid,
                "title": meta["title"],
                "date": meta["date"],
                "topics": meta["topics"],
                "series": meta["series"],
                "part_lid": meta["part_lid"],
                "part_heading": meta["part_heading"],
                "ubk_lid": alid,
                "formula_count": len(formulas),
                "key_stop_count": len(stops),
                "top_concepts": top_concepts[:8],
                "spaces_url": meta["spaces_url"],
                "spaces_index_read_url": meta["spaces_index_read_url"],
                "spaces_index_markdown_url": meta["spaces_index_markdown_url"],
                "lens_url": meta["lens_url"],
            }
        )

    # 6. Write compact `concepts-index.json` router (< 1.5 MB)
    print("6. Writing concepts-index.json & spine.json & manifest.json ...")
    merged_terms: dict[str, dict] = {}
    for cid, cinfo in concept_info.items():
        if cinfo["type"] == "claim":
            continue
        name = cinfo["name"]
        if len(name) < 2 or len(cinfo["pids"]) > 80:
            continue
        key = name.casefold()
        if key not in merged_terms:
            merged_terms[key] = {"term": name, "type": cinfo["type"], "pids": list(cinfo["pids"])}
        else:
            for p in cinfo["pids"]:
                if p not in merged_terms[key]["pids"]:
                    merged_terms[key]["pids"].append(p)

    # Keep top 4,500 most informative technical concepts (spanning 1..60 articles)
    ranked_terms = sorted(
        merged_terms.values(),
        key=lambda x: (-(2 <= len(x["pids"]) <= 25), -len(x["pids"]), len(x["term"])),
    )[:4500]
    for item in ranked_terms:
        item["pids"] = item["pids"][:25]

    (out_dir / "concepts-index.json").write_text(
        json.dumps(
            {
                "schema_version": "ubk-concepts-router.v1",
                "term_count": len(ranked_terms),
                "terms": ranked_terms,
            },
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )

    spine_clean = [
        {
            "ord": r["ord"],
            "lid": r["lid"],
            "role": r["role"],
            "heading": r["heading"],
            "summary": r["summary"],
        }
        for r in spine_rows
    ]

    (out_dir / "spine.json").write_text(
        json.dumps(
            {
                "schema_version": "ubk-cloud-spine.v1",
                "book_id": "spaces-llm-20261208",
                "title": "科学空间：大模型与生成模型精构合集（495 篇 · 对齐 spaces-index）",
                "article_count": len(articles_summary),
                "spine": spine_clean,
                "throughlines": throughlines_out,
                "articles": articles_summary,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    manifest = {
        "schema_version": "ubk-cloud-lens-manifest.v1",
        "book_id": "spaces-llm-20261208",
        "title": "科学空间：大模型文章合集（495 篇 · .ubk 在线流式导读透镜）",
        "aligned_with": {
            "upstream_project": "https://github.com/caojiaolong/spaces-index",
            "upstream_site": SPACES_INDEX_BASE,
            "matched_articles": len(articles_summary),
            "unmatched_articles": 0,
        },
        "attribution_and_license": {
            "original_author": "苏剑林 (https://spaces.ac.cn/)",
            "original_license": "CC BY-NC-ND 2.5 CN (https://spaces.ac.cn/archives/6508)",
            "upstream_markdown_mirror": f"{SPACES_INDEX_BASE}/mirror/{{post_id}}/article.md",
            "separation_statement": (
                "严格区分原文与系统解读：苏剑林老师原文不在此静态目录重写或篡改，Coding Agent 与前端按 post_id 直接从 "
                "spaces-index 拉取逐字节校验的原文 Markdown；本目录仅提供 Understand Book 预构建的公式符号参数表、"
                "跨篇演进主线与段落论证职能索引（MIT 许可的系统元数据层）。"
            ),
            "offline_ubk_packages": {
                "lens_ubk_54mb": "https://github.com/adaelon/understand-book-hub/releases/download/books-v2026.12.10/spaces-llm-20261208-lens.ubk",
                "full_ubk_239mb": "https://github.com/adaelon/understand-book-hub/releases/download/books-v2026.12.10/spaces-llm-20261208.ubk",
            },
        },
        "stats": {
            "articles": len(articles_summary),
            "formulas_with_semantics": total_formulas_exported,
            "key_stops": sum(len(v) for v in stops_by_alid.values()),
            "throughlines": len(throughlines_out),
            "indexed_concepts": len(ranked_terms),
        },
        "endpoints": {
            "spine_and_catalog": f"{HUB_PAGES_BASE}/spaces-lens/spine.json",
            "concepts_router": f"{HUB_PAGES_BASE}/spaces-lens/concepts-index.json",
            "article_lens_template": f"{HUB_PAGES_BASE}/spaces-lens/articles/{{post_id}}.json",
            "upstream_article_markdown_template": f"{SPACES_INDEX_BASE}/mirror/{{post_id}}/article.md",
        },
    }
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    total_bytes = sum(p.stat().st_size for p in out_dir.rglob("*.json"))
    print(f"Done! Exported {len(articles_summary)} article lenses. Total spaces-lens/ size: {total_bytes / 1048576:.2f} MB")


if __name__ == "__main__":
    main()
