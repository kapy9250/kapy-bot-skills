---
name: aops-problem-ingest
description: 下载并整理 AoPS 题目页（尤其 AMC/AIME）为本地 Markdown，保留 LaTeX 公式、提取多种 solution、补全表格并打包。用于用户要求“下载题目页面/保存题目与解法/保留公式/打包发送”时；也用于 Cloudflare 导致浏览器抓取失败时的稳健替代流程。
---

# AoPS 题目抓取与整理（稳定版）

按以下顺序执行，目标是得到“可读、可渲染、可交付”的本地项目目录。

## 1) 创建项目目录

- 目录命名建议：`/workspace/projects/aops-<contest>-<year>-p<no>`
- 最少包含：
  - `problem.md`（交付主文件）
  - `source_rjina.md`（原始抓取文本备份）
  - `assets/`（图片/资源）

## 2) 首选流程：CDP 打开页面 + 镜像抓取正文

1. 用 CDP 打开目标 URL（用于“已访问证明”和后续截图/排障）。
2. 若页面出现 Cloudflare challenge（例如标题为 `Just a moment...`），**不要硬耗在浏览器渲染**，直接切换到：
   - `https://r.jina.ai/http://<original-url>` 抓正文。
3. 保存为 `source_rjina.md`。

## 3) 清洗并转成最终 Markdown

从 `source_rjina.md` 中提取 `Markdown Content:` 后正文，执行以下规则：

- 保留区块：Problem + Solution 1..N。
- 删除噪声：作者署名行（通常以 `~` 开头）、无关导航区（如 `See Also` 之后）。
- 公式处理：
  - 将 AoPS 公式图片语法
    - `![Image n: $...$](https://latex.artofproblemsolving.com/...png)`
    - 转成纯 LaTeX（`$...$` 或 `\[...\]`）。
- 表格处理：
  - 若某个 solution 提示 “You can visualize this using a table” 但无表格，补 Markdown 表格。
- 损坏内容处理：
  - 若某个 solution 公式缺失严重（大量空白占位符），可采用两种模式：
    1. `strict`：保留并标记“原文损坏”；
    2. `reconstruct`：基于上下文重建并显式标注“重建版”。

## 4) 图片策略

- 默认：文档中不嵌公式图片，使用纯 LaTeX。
- 可选：下载 `latex.artofproblemsolving.com/*.png` 到 `assets/formula_png/` 作为备份，不在主文档中引用。
- 若正文存在非公式插图，下载到 `assets/` 并改为相对路径引用。

## 5) 打包交付

- 生成：`/workspace/projects/<project>.zip`
- 发送给用户前，快速自检：
  - 文档里不应有 `![Image n: ...](https://latex.artofproblemsolving.com...)`
  - 应包含题干 + 多个 solution
  - 关键公式可渲染（`$...$` / `\[...\]`）

## 6) 本次实战常见问题与解法

- **问题 A：browser tool 不可用 / 无可用浏览器**
  - 解法：用 CDP 直连（172.30.0.1:9222）或跳过浏览器，直接用 `r.jina.ai` 拉取正文。

- **问题 B：AoPS Cloudflare 拦截（Just a moment...）**
  - 解法：用 `r.jina.ai/http://目标URL` 抓可读文本；CDP仅作辅助。

- **问题 C：公式显示成原始 `\\begin{array}` 字符串**
  - 解法：将复杂数组公式改写成 Markdown 表格，兼容更多渲染器。

- **问题 D：页面宣称有表格但抓取后缺失**
  - 解法：按上下文数值补表；在文档中保持与原解法一致的结论。

- **问题 E：原页面有 8 个解法但第 8 个破损**
  - 解法：提供 `strict/reconstruct` 两种交付模式，由用户选择。

## 7) 推荐执行脚本

优先运行：

```bash
python3 /workspace/skills/aops-problem-ingest/scripts/ingest_aops_problem.py \
  --url 'https://artofproblemsolving.com/wiki/index.php?title=2025_AMC_12A_Problems/Problem_1' \
  --project '/workspace/projects/aops-amc12a-2025-p1' \
  --mode reconstruct
```

可选参数：
- `--mode strict|reconstruct`（默认 `reconstruct`）
- `--zip`（生成同名 zip）
- `--download-formula-png`（下载公式图备份）
