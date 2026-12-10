---
name: ubk-reader
description: >-
  Zero-install native reader for `.ubk` (Understand Book Package, `ubk.v1`) single-file Agent-Native books. Query a book's reasoning spine, throughlines, key stops, formula symbol definitions, discourse functions, concept graph, and trigram FTS5 leaf passages directly via standard SQLite (`sqlite3` CLI or Python stdlib `sqlite3`), or automatically delegate to Understand Book's `book` MCP when available.
---

# `.ubk` Agent-Native Book Reader (`ubk.v1`)

A `.ubk` file is a standard single-file SQLite 3 database (`application_id = 0x55424B31` `"UBK1"`). Unlike raw PDFs, EPUBs, or monolithic Markdown files that overflow context windows, a `.ubk` pre-indexes the book's **argument spine, formula parameter semantics, discourse moves, concept graph, and leaf passages**.

Never attempt to dump an entire `.ubk` or the entire `nodes` table into context. Always navigate **from spine/search/symbols down to exact LIDs**.

## 1. Dual-Channel Access Rule

1. **Direct SQLite (Zero-Install Default)**: Works anywhere with Python 3 (`import sqlite3`) or `sqlite3` CLI. Always open in **read-only URI mode** (`file:<path>?mode=ro`) so you never create lock files or mutate `mtime`.
   - If `scripts/ubk_query.py` from `understand-book-hub` is present, prefer:
     ```bash
     python scripts/ubk_query.py info <book.ubk>
     python scripts/ubk_query.py spine <book.ubk>
     python scripts/ubk_query.py search <book.ubk> "<keyword>"
     python scripts/ubk_query.py formula <book.ubk> "<symbol_or_term>"
     python scripts/ubk_query.py concept <book.ubk> "<term_or_alias>"
     python scripts/ubk_query.py read <book.ubk> <lid>
     ```
   - Otherwise use a one-line Python stdlib snippet:
     ```bash
     python -c "import sqlite3, json; c=sqlite3.connect('file:BOOK.ubk?mode=ro', uri=True); print(json.dumps(c.execute('SELECT * FROM agent_guide').fetchall(), ensure_ascii=False, indent=2))"
     ```
2. **Understand Book MCP (When Installed)**: If `understand-book` Book MCP tools (`library_list_books`, `book_structure`, `book_search_text`, `book_text`, `book_context`, `book_concept`) are active and the `.ubk` sits inside `.understand-book/`, you may query it directly through those MCP tools by `book_id`.

## 2. Progressive 5-Step Lookup Protocol

1. **Check Metadata & Mode (`book_meta`)**:
   ```sql
   SELECT key, value FROM book_meta ORDER BY key;
   ```
   - `package_mode = 'full'`: verbatim leaf text (`nodes.text`), formula `latex`, and `nodes_fts` full-text search are available.
   - `package_mode = 'lens'`: copyright-safe reasoning skeleton (`structure_*`, `formulas`/`formula_parameters`, `discourse`, `concepts`, plus node `sha256` & UTF-16 spans) without verbatim prose. Instruct the user to hydrate with their local copy via `read-tools hydrate <book.ubk> <source.txt>` if verbatim quotes are needed.
2. **Orient via Reasoning Spine (`structure_spine`, `structure_throughlines`, `structure_key_stops`)**:
   ```sql
   SELECT ord, lid, role, heading, summary, depends_on_json FROM structure_spine ORDER BY ord LIMIT 30;
   SELECT id, lid, stop_type, title, reason FROM structure_key_stops WHERE stop_type IN ('definition', 'formula', 'turning_point', 'warning') LIMIT 30;
   ```
3. **Full-Text Trigram Search (`nodes_fts`, `full` mode)**:
   - Universal CJK + English query (uses the FTS5 trigram index automatically for ≥3 characters, and safely handles 1–2 character Chinese terms like `梯度` or `熵` where FTS5 `MATCH` would emit zero trigrams):
     ```sql
     SELECT lid, kind, substr(text, 1, 220) AS hit FROM nodes_fts WHERE text LIKE '%keyword%' LIMIT 15;
     ```
   - Ranked BM25 + snippet search for ≥3-character terms or phrases:
     ```sql
     SELECT lid, kind, snippet(nodes_fts, 2, '[', ']', '…', 24) AS hit FROM nodes_fts WHERE nodes_fts MATCH '"phrase"' ORDER BY rank LIMIT 15;
     ```
4. **Cross-Chapter Formula Symbol & Discourse Lookup**:
   ```sql
   SELECT p.formula_lid, f.latex, p.symbol, p.meaning, p.domain, p.evidence_lids_json, f.overall_meaning
   FROM formula_parameters p JOIN formulas f USING(formula_lid)
   WHERE p.symbol LIKE '%\mu%' OR p.meaning LIKE '%keyword%' LIMIT 20;

   SELECT lid, local_function, rhetorical_move, local_summary, relations_json
   FROM discourse WHERE lid = '1.2.3' OR local_summary LIKE '%keyword%' LIMIT 20;

   SELECT id, node_type, name, aliases_json, occurrences_json
   FROM concepts WHERE name LIKE '%keyword%' OR aliases_json LIKE '%keyword%' LIMIT 20;
   ```
5. **Read Exact Verbatim Leaves & Siblings (`nodes`)**:
   - Container nodes (`is_leaf = 0`) store `heading` and `text IS NULL`; leaf nodes (`is_leaf = 1`) store verbatim `text`:
     ```sql
     SELECT lid, kind, is_leaf, heading, text FROM nodes WHERE lid = '1.2.3' OR parent_lid = '1.2' ORDER BY ord;
     ```
   - Always cite `book_id#lid` when quoting or grounding claims from a `.ubk` book.
