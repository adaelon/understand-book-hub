---
name: spaces-lens
description: >-
  Zero-install, zero-download Scientific Spaces (苏剑林「科学空间」) AI & Math derivation companion for Codex, Claude Code, Cursor, and Antigravity. Combines Understand Book's prebuilt `.ubk` Cloud Lens (495 LLM/diffusion/optimizer articles, 11,615 formula parameter tables, cross-article evolutionary throughlines) with `caojiaolong/spaces-index` verified verbatim LaTeX Markdown. Use whenever the user asks about RoPE, length extrapolation, attention variants, optimizers (Adam/Tiger/Lion/Muon), Scaling Laws, diffusion/generative models, tokenizers, or mathematical derivations from Scientific Spaces.
---

# 科学空间 AI 跨篇推导透镜 (`spaces-lens` · Zero-Install `.ubk` Cloud Lens)

无需安装二进制 MCP、无需下载 239 MB 离线包，直接通过纯静态 HTTPS 按需联合查询：
1. **预构建推理与公式参数层（Understand Book `.ubk` Cloud Lens）**：`https://adaelon.github.io/understand-book-hub/spaces-lens/`（10 大板块主线、8 条跨篇演进脉络、4,500 个概念路由、11,615 条公式每个符号的定义与定义域、跨篇前后置依赖）；
2. **逐字节校验原文层（`caojiaolong/spaces-index` 镜像）**：`https://caojiaolong.github.io/spaces-index/mirror/<post_id>/article.md`（苏剑林老师原始 LaTeX 公式与推导正文）。

---

## 核心纪律：严格区分原文与系统解读 + 精确给出来源

回答任何推导或概念问题时必须遵守：
1. **先跨篇定位，再读单篇细节**：苏剑林的推导常跨多篇连续演进（如 `RoPE -> NTK/ReRoPE -> 底数选择`，或 `Adam -> Tiger/Lion -> Muon`）。先查 `spine.json` / `concepts-index.json` 与 `related_articles` 串起前后文记号约定，不要孤立只看单篇。
2. **区分原文与系统解读，绝不冒充作者**：
   - `articles/<post_id>.json` 中的 `formulas[].parameters`、`overall_meaning`、`key_stops`、`discourse` 是 **Understand Book 系统生成的导读辅助**，用于帮你快速对齐跨篇符号与论证结构；
   - 凡引用苏剑林老师的定论、假设或公式推导原话，必须拉取并核对 `mirror/<post_id>/article.md` 原文，明确区分**“苏剑林原文推导”**与**“补充说明/跨篇串联”**。
3. **双链接署名出处**：每次引用文章时同时给出原站与 `spaces-index` 阅读链接，格式示例：
   - 苏剑林《标题》（[科学空间 #ID](https://spaces.ac.cn/archives/ID) · [spaces-index 阅读](https://caojiaolong.github.io/spaces-index/article/ID/)）

---

## 零依赖三步查询协议（仅用本机 Python 3 标准库，自动本地缓存）

直接运行以下 Python 标准库片段（自动缓存在系统临时目录 `ubk-spaces-lens/`，首次耗时 < 1 秒，后续毫秒级）：

### 第 1 步：按关键词 / 概念 / 公式主题跨 495 篇检索文章 ID 与演进主线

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
        req = urllib.request.Request(f"{base}/{name}", headers={"User-Agent": "ubk-spaces-lens/1.0"})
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

### 第 2 步：拉取目标文章的 `.ubk` 公式符号字典、关键停靠点与跨篇关联（约 25 KB）

```bash
python3 - "10592" <<'PY'
import json, sys, urllib.request
pid = sys.argv[1]
url = f"https://adaelon.github.io/understand-book-hub/spaces-lens/articles/{pid}.json"
req = urllib.request.Request(url, headers={"User-Agent": "ubk-spaces-lens/1.0"})
lens = json.loads(urllib.request.urlopen(req, timeout=15).read().decode("utf-8"))
print(json.dumps({
    "post_id": lens["post_id"],
    "title": lens["title"],
    "part": lens["part_heading"],
    "attribution": lens["attribution"],
    "key_stops": lens["key_stops"][:8],
    "formulas": lens["formulas"][:12],
    "related_articles": lens["related_articles"][:6],
}, ensure_ascii=False, indent=2))
PY
```
*(注：若某篇公式超过 12 条，可按符号或关键字过滤 `lens["formulas"]` 查看全部参数定义。)*

### 第 3 步：从 `spaces-index` 拉取逐字节校验的原始 LaTeX Markdown 核对推导细节

```bash
python3 - "10592" <<'PY'
import sys, urllib.request
pid = sys.argv[1]
url = f"https://caojiaolong.github.io/spaces-index/mirror/{pid}/article.md"
req = urllib.request.Request(url, headers={"User-Agent": "ubk-spaces-lens/1.0"})
md = urllib.request.urlopen(req, timeout=15).read().decode("utf-8")
print(f"=== Verbatim Markdown ({len(md)} chars) from spaces-index == and spaces.ac.cn/archives/{pid} ===")
print(md[:6000])
PY
```

---

## 离线完全体升级（可选：本地 `.ubk` 单文件 SQLite）

如果本地已下载 [`spaces-llm-20261208.ubk`](https://github.com/adaelon/understand-book-hub/releases)（239 MB 单文件 SQLite，内置全部 495 篇原文、`nodes_fts` 毫秒级全文检索与 11,615 条公式跨表 SQL JOIN），直接改用只读 SQLite（`file:spaces-llm-20261208.ubk?mode=ro`）查询，无需联网；在 Windows 上双击 `.ubk` 还可用 Understand Book 本地客户端打开秒级交互数学演示页。
