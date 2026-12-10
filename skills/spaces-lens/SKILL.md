---
name: spaces-lens
description: >-
  Zero-install, zero-download Scientific Spaces (苏剑林「科学空间」) AI & Math derivation companion for Codex, Claude Code, Cursor, and Antigravity. Combines Understand Book's prebuilt `.ubk` Cloud Lens (495 LLM/diffusion/optimizer articles, 11,615 formula parameter tables, cross-article evolutionary throughlines, and monotonic LID->Markdown coordinate anchors) with `caojiaolong/spaces-index` verified verbatim LaTeX Markdown. Use whenever the user asks about RoPE, length extrapolation, attention variants, optimizers (Adam/Tiger/Lion/Muon), Scaling Laws, diffusion/generative models, tokenizers, or mathematical derivations from Scientific Spaces.
---

# 科学空间 AI 跨篇推导透镜 (`spaces-lens` · Zero-Install `.ubk` Cloud Lens)

无需安装二进制 MCP、无需下载 239 MB 离线包，直接通过纯静态 HTTPS 按需联合查询：
1. **预构建推理、公式参数与 `LID` 锚点层（Understand Book `.ubk` Cloud Lens）**：`https://adaelon.github.io/understand-book-hub/spaces-lens/`（10 大板块主线、8 条跨篇演进脉络、4,500 个概念路由、11,615 条公式每个符号的定义与 `evidence_lids`，以及把 `.ubk` `LID` 映射到原文精确偏移量的单调坐标表 `lid_anchors`）；
2. **逐字节校验原文层（`caojiaolong/spaces-index` 镜像）**：`https://caojiaolong.github.io/spaces-index/mirror/<post_id>/article.md`（苏剑林老师原始 LaTeX 公式与推导正文）。

---

## 核心纪律：渐进 `LID` 寻址 + 严格区分原文与系统解读

1. **禁止整篇硬灌上下文窗口**：永远沿 **「跨篇路由 (`spine` / `concepts`) → 单篇结构与公式透镜 (`sections` / `key_stops` / `formulas`) → 按目标 `LID` 从 `spaces-index` 原文精准切片」** 渐进下钻，不要一次性把几万字 `article.md` 全打印出来，更不要只截前 6000 字漏掉后半篇核心证明。
2. **区分原文与系统解读，绝不冒充作者**：
   - `articles/<post_id>.json` 中的 `formulas[].parameters`、`overall_meaning`、`key_stops`、`discourse` 是 **Understand Book 系统生成的导读辅助**，用于帮你快速对齐跨篇符号、定位关键推导所在的 `LID`；
   - 凡引用苏剑林老师的结论、假设或推导步骤，必须用**第 3 步按 `LID` 定位读取 `spaces-index` 的原始 LaTeX Markdown 切片**核对原话，明确区分“苏剑林原文推导”与“补充说明/跨篇串联”。
3. **双链接署名出处**：引用任何文章时同时给出原站与 `spaces-index` 阅读链接：
   - 苏剑林《标题》（[科学空间 #ID](https://spaces.ac.cn/archives/ID) · [spaces-index 阅读](https://caojiaolong.github.io/spaces-index/article/ID/)）

---

## 零依赖三步查询协议（仅用本机 Python 3 标准库，自动本地缓存）

### 第 1 步：按关键词 / 概念跨 495 篇检索文章 `post_id` 与演进主线

```bash
python3 - "Muon" <<'PY'
import json, sys, tempfile, urllib.request
from pathlib import Path

q = sys.argv[1].casefold()
base = "https://adaelon.github.io/understand-book-hub/spaces-lens"
cache = Path(tempfile.gettempdir()) / "ubk-spaces-lens"
cache.mkdir(exist_ok=True)

def get_json(name):
    p = cache / name
    if not p.exists():
        req = urllib.request.Request(f"{base}/{name}", headers={"User-Agent": "ubk-spaces-lens/1.1"})
        p.write_bytes(urllib.request.urlopen(req, timeout=15).read())
    return json.loads(p.read_text(encoding="utf-8"))

spine = get_json("spine.json")
concepts = get_json("concepts-index.json")

matched_pids = set()
concept_hits = []
for t in concepts["terms"]:
    if q in t["term"].casefold():
        concept_hits.append({"term": t["term"], "post_ids": t["pids"][:8]})
        matched_pids.update(t["pids"][:8])

article_hits = [
    a for a in spine["articles"]
    if q in a["title"].casefold()
    or any(q in c.casefold() for c in a.get("top_concepts", []))
    or a["post_id"] in matched_pids
]
throughline_hits = [
    tl for tl in spine["throughlines"]
    if q in tl["name"].casefold() or q in tl["summary"].casefold()
]

print(json.dumps({
    "query": sys.argv[1],
    "throughlines": throughline_hits[:3],
    "concept_routes": concept_hits[:8],
    "articles": [
        {
            "post_id": a["post_id"],
            "ubk_lid": a["ubk_lid"],
            "title": a["title"],
            "date": a["date"],
            "part": a["part_heading"],
            "formulas": a["formula_count"],
            "top_concepts": a["top_concepts"][:5],
        }
        for a in article_hits[:15]
    ],
}, ensure_ascii=False, indent=2))
PY
```

### 第 2 步：读取单篇 `.ubk` 大纲（`sections`）、关键停靠点（`key_stops`）、公式参数字典与跨篇关联

传入 `post_id`（可选第二个参数按符号或关键词过滤公式，如 `"msign"`）：

```bash
python3 - "10592" "" <<'PY'
import json, sys, tempfile, urllib.request
from pathlib import Path

pid, f_filter = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "").casefold()
cache = Path(tempfile.gettempdir()) / "ubk-spaces-lens"
cache.mkdir(exist_ok=True)
lp = cache / f"lens-{pid}.json"
if not lp.exists():
    url = f"https://adaelon.github.io/understand-book-hub/spaces-lens/articles/{pid}.json"
    lp.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ubk-spaces-lens/1.1"}), timeout=15).read())
lens = json.loads(lp.read_text(encoding="utf-8"))

formulas = lens["formulas"]
if f_filter:
    formulas = [
        f for f in formulas
        if f_filter in f["latex"].casefold()
        or f_filter in (f["overall_meaning"] or "").casefold()
        or any(f_filter in (p.get("symbol","") + p.get("meaning","")).casefold() for p in f.get("parameters", []))
    ]

print(json.dumps({
    "post_id": lens["post_id"],
    "ubk_lid": lens["ubk_lid"],
    "title": lens["title"],
    "sections": lens.get("sections", []),
    "key_stops": lens["key_stops"][:10],
    "formulas_matched": len(formulas),
    "formulas": formulas[:12],
    "related_articles": lens["related_articles"][:6],
}, ensure_ascii=False, indent=2))
PY
```

### 第 3 步：按任意目标 `LID`（如 `key_stop.lid`、`formula_lid`、`evidence_lids` 或小节 `section.lid`）精准切片 `spaces-index` 校验原文

利用 `articles/<post_id>.json` 内置的单调 `lid_anchors`，把 `.ubk` 的任意 `LID`（如 `1.12.86.14.54` 或相对后缀 `.14.54`）直接映射到 `spaces-index/mirror/<post_id>/article.md` 的精确字符偏移，切出目标节点前后的苏剑林原始 LaTeX 推导上下文：

```bash
python3 - "10592" "1.12.86.14.54" <<'PY'
import json, re, sys, tempfile, urllib.request
from pathlib import Path

pid, target_lid = sys.argv[1], sys.argv[2]
cache = Path(tempfile.gettempdir()) / "ubk-spaces-lens"
cache.mkdir(exist_ok=True)

lp = cache / f"lens-{pid}.json"
if not lp.exists():
    u1 = f"https://adaelon.github.io/understand-book-hub/spaces-lens/articles/{pid}.json"
    lp.write_bytes(urllib.request.urlopen(urllib.request.Request(u1, headers={"User-Agent": "ubk-spaces-lens/1.1"}), timeout=15).read())
lens = json.loads(lp.read_text(encoding="utf-8"))

mp = cache / f"md-{pid}.md"
if not mp.exists():
    u2 = f"https://caojiaolong.github.io/spaces-index/mirror/{pid}/article.md"
    mp.write_bytes(urllib.request.urlopen(urllib.request.Request(u2, headers={"User-Agent": "ubk-spaces-lens/1.1"}), timeout=15).read())
md = mp.read_text(encoding="utf-8")
hr = md.find("\n---\n")
body = md[hr + 5:] if hr != -1 else md

# Normalize link targets & whitespace while preserving index mapping back to raw body
plain_body = re.sub(r"\[([^\]]+)\]\([^)]+\)", lambda m: m.group(1) + (" " * (len(m.group(0)) - len(m.group(1)))), body)
norm_chars, norm_to_raw, in_ws = [], [], False
for idx, ch in enumerate(plain_body):
    if ch.isspace():
        if not in_ws:
            norm_chars.append(" ")
            norm_to_raw.append(idx)
            in_ws = True
    else:
        norm_chars.append(ch)
        norm_to_raw.append(idx)
        in_ws = False
norm_str = "".join(norm_chars)

root_lid = lens["ubk_lid"]
rel_target = target_lid[len(root_lid):] if target_lid.startswith(root_lid) else (target_lid if target_lid.startswith(".") else "." + target_lid)

cursor, last_raw, lid_pos = 0, 0, {}
for rel_lid, kind, probe in lens.get("lid_anchors", []):
    pos = norm_str.find(probe, cursor)
    if pos == -1 and len(probe) >= 10:
        pos = norm_str.find(probe[:10], cursor)
    if pos != -1 and pos - cursor < 5000:
        last_raw = norm_to_raw[pos]
        cursor = pos
    lid_pos[rel_lid] = last_raw

# Exact match or prefix match (e.g. reading an entire section `.14`)
center = lid_pos.get(rel_target)
if center is None:
    prefix_hits = [pos for k, pos in lid_pos.items() if k.startswith(rel_target + ".")]
    center = prefix_hits[0] if prefix_hits else 0

start = max(0, center - 450)
end = min(len(body), center + 1100)
print(f"=== Post #{pid} 《{lens['title']}》 | Target LID: {root_lid}{rel_target} -> Raw Offset {center}/{len(body)} ===")
print(f"Source: https://spaces.ac.cn/archives/{pid} | Mirror: https://caojiaolong.github.io/spaces-index/article/{pid}/\n")
print(body[start:end])
PY
```

---

## 离线完全体升级（可选：本地 `.ubk` 单文件 SQLite）

如果本地已下载 [`spaces-llm-20261208.ubk`](https://github.com/adaelon/understand-book-hub/releases)（239 MB 单文件 SQLite，内置全部 495 篇叶子原文、`nodes_fts` 毫秒级全文检索与 11,615 条公式跨表 SQL JOIN），直接用只读 SQLite（`SELECT lid, text FROM nodes WHERE lid = '...' OR parent_lid = '...'`）查询即可；Windows 双击 `.ubk` 还可用 Understand Book 桌面版生成秒级交互数学演示页。
