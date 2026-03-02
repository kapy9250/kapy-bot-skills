#!/usr/bin/env python3
import argparse
import re
from pathlib import Path


def parse_source_url(raw: str) -> str:
    m = re.search(r"URL Source:\s*(.+)", raw)
    return m.group(1).strip() if m else ""


def extract_markdown_content(raw: str) -> str:
    m = re.search(r"Markdown Content:\n", raw)
    return raw[m.end():] if m else raw


def convert_formula_images(md: str) -> str:
    def repl(match):
        alt = match.group(1).strip()
        m = re.match(r"Image\s*\d+\s*:\s*(.+)$", alt)
        return m.group(1).strip() if m else match.group(0)

    md = re.sub(r"!\[([^\]]*)\]\((https?://[^)]+)\)", repl, md)
    # fallback for escaped / multiline alt
    md = re.sub(
        r"!\[(.*?)\]\((https?://latex\.artofproblemsolving\.com[^)]+)\)",
        lambda m: re.sub(r"^Image\s*\d+\s*:\s*", "", m.group(1)).strip(),
        md,
        flags=re.S,
    )
    return md


def remove_noise(md: str) -> str:
    # remove contributors
    lines = []
    for line in md.splitlines():
        if line.strip().startswith("~"):
            continue
        lines.append(line)
    md = "\n".join(lines)

    md = md.replace("== This page has some problems with rendering; thanks to everyone trying to fix it:) ==\n\n", "")

    # cut videos and navigation
    for token in ["\nVideo Solution", "\nSee Also\n"]:
        i = md.find(token)
        if i != -1:
            md = md[:i]
            break

    md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"
    return md


def patch_problem1_tables_and_solution8(md: str) -> str:
    # Solution 3 missing table patch
    if "You can visualize this using a table:" in md and "| Time | Andy distance (miles) | Betsy distance (miles) |" not in md:
        md = md.replace(
            "You can visualize this using a table:",
            "You can visualize this using a table:\n\n"
            "| Time | Andy distance (miles) | Betsy distance (miles) |\n"
            "|---|---:|---:|\n"
            "| $3{:}30$ | $16$ | $12$ |\n"
            "| $3{:}45$ | $18$ | $15$ |\n"
            "| $4{:}00$ | $20$ | $18$ |\n"
            "| $4{:}15$ | $22$ | $21$ |\n"
            "| $4{:}30$ | $24$ | $24$ |",
        )

    # Solution 6 array -> markdown table
    md = re.sub(
        r"\\\[\\begin\{array\}\{c\|c\|c\}.*?\\end\{array\}\\\]",
        "| Time | Andy (8 mph) | Betsy (12 mph) |\n"
        "|---|---:|---:|\n"
        "| $1{:}30$ (starting) | $0$ miles | $0$ miles |\n"
        "| $2{:}30$ | $8$ miles | $0$ miles |\n"
        "| $3{:}30$ | $16$ miles | $12$ miles |\n"
        "| $4{:}30$ | $24$ miles | $24$ miles |",
        md,
        flags=re.S,
    )

    # Replace broken solution 8 with reconstructed one
    if "Solution 8" in md:
        replacement = (
            "Solution 8 (Reconstructed)\n"
            "--------------------------\n\n"
            "> 注：该解法在原页面抓取中公式缺失较多。以下是基于原思路重建的可读版本（非逐字抄录）。\n\n"
            "令 $t$ 表示从 $1{:}30$ 开始计时的小时数，则在 $t\\ge 1$ 时两人都已出发。\n\n"
            "- Andy 的路程：\n"
            "  \\[\n"
            "  D_A(t)=8t.\n"
            "  \\]\n\n"
            "- Betsy 的路程（她晚 1 小时出发）：\n"
            "  \\[\n"
            "  D_B(t)=12(t-1).\n"
            "  \\]\n\n"
            "要求两人到起点距离相同，即\n"
            "\\[\n8t = 12(t-1).\n\\]\n"
            "解得\n"
            "\\[\n8t = 12t-12 \\Rightarrow 4t=12 \\Rightarrow t=3.\n\\]\n\n"
            "因此对应时刻为\n"
            "\\[\n1{:}30 + 3\\text{ 小时} = 4{:}30,\n\\]\n"
            "答案是\n"
            "\\[\n\\boxed{\\textbf{(E) }4{:}30}.\n\\]\n\n"
            "### Notes\n\n"
            "- 已移除原页面中损坏的 `Solution 8`（原文公式缺失严重，存在大量空白占位符）。\n"
            "- 当前文档保留了可读性和数学表达完整度较高的解法（Solution 1–7），全部使用 Markdown + LaTeX 表达。\n"
        )
        md = re.sub(r"Solution 8.*?\Z", lambda _: replacement, md, flags=re.S)

    return md


def normalize_inline_math_spacing(md: str) -> str:
    md = re.sub(r"(\$[^$]+\$)(\$[^$]+\$)", r"\1 \2", md)
    return md


def build_header(source_url: str) -> str:
    return (
        "# 2025 AMC 12A Problem 1\n\n"
        f"- Source: {source_url}\n"
        "- Collected via raw mirror extraction + formatting converter.\n"
        "- Math is preserved as LaTeX (`$...$` / `\\[...\\]`) for Markdown renderers that support MathJax/KaTeX.\n\n"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="raw input text file (r.jina mirror output)")
    ap.add_argument("--output", required=True, help="output markdown path")
    args = ap.parse_args()

    raw = Path(args.input).read_text(encoding="utf-8", errors="replace")
    source_url = parse_source_url(raw) or "https://artofproblemsolving.com/wiki/index.php?title=2025_AMC_12A_Problems/Problem_1"
    md = extract_markdown_content(raw)
    md = convert_formula_images(md)
    md = remove_noise(md)
    md = patch_problem1_tables_and_solution8(md)
    md = normalize_inline_math_spacing(md)

    out = build_header(source_url) + md
    Path(args.output).write_text(out, encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()
