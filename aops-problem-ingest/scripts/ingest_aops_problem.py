#!/usr/bin/env python3
import argparse
import os
import re
import urllib.parse
import urllib.request
import zipfile


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        return resp.read().decode("utf-8", errors="replace")


def fetch_with_fallback(source_url: str) -> tuple[str, str]:
    # Prefer raw wiki source first (more structured), then fallback to normal page mirror.
    raw_mirror = "https://r.jina.ai/http://" + source_url.replace("https://", "").replace("http://", "") + "&action=raw"
    normal_mirror = "https://r.jina.ai/http://" + source_url.replace("https://", "").replace("http://", "")

    try:
        raw = fetch_text(raw_mirror)
        if raw and "Markdown Content:" in raw:
            return raw_mirror, raw
    except Exception:
        pass

    return normal_mirror, fetch_text(normal_mirror)


def extract_main_markdown(raw: str) -> str:
    m = re.search(r"Markdown Content:\n", raw)
    if m:
        return raw[m.end():]
    return raw


def convert_formula_images_to_latex(md: str):
    formula_urls = set()

    def repl(match):
        alt = match.group(1).strip()
        url = match.group(2).strip()
        if "latex.artofproblemsolving.com" in url:
            formula_urls.add(url)
        m = re.match(r"Image\s*\d+\s*:\s*(.+)$", alt)
        if m:
            return m.group(1).strip()
        return match.group(0)

    md = re.sub(r"!\[([^\]]*)\]\((https?://[^)]+)\)", repl, md)

    # 强制兜底：仍残留的 AoPS 公式图一律转 alt 文本
    md = re.sub(
        r"!\[(.*?)\]\((https?://latex\.artofproblemsolving\.com[^)]+)\)",
        lambda m: re.sub(r"^Image\s*\d+\s*:\s*", "", m.group(1)).strip(),
        md,
        flags=re.S,
    )

    return md, sorted(formula_urls)


def cleanup(md: str) -> str:
    # 去掉外层元信息块（如果存在）
    md = re.sub(r"^Title: .*?\n\nURL Source: .*?\n\n(?:Published Time:.*?\n\n)?", "", md, flags=re.S)

    # 去掉作者署名噪声
    lines = []
    for line in md.splitlines():
        if line.strip().startswith("~"):
            continue
        lines.append(line)
    md = "\n".join(lines)

    # 去掉导航尾部
    cut = md.find("\nSee Also\n")
    if cut != -1:
        md = md[:cut]

    md = md.replace("== This page has some problems with rendering; thanks to everyone trying to fix it:) ==\n\n", "")

    # 把连在一起的 inline 公式分开
    md = re.sub(r"(\$[^$]+\$)(\$[^$]+\$)", r"\1 \2", md)

    md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"
    return md


def patch_solution3_table(md: str) -> str:
    needle = "You can visualize this using a table:"
    if needle in md and "| Time | Andy distance (miles) | Betsy distance (miles) |" not in md:
        table = (
            "You can visualize this using a table:\n\n"
            "| Time | Andy distance (miles) | Betsy distance (miles) |\n"
            "|---|---:|---:|\n"
            "| $3{:}30$ | $16$ | $12$ |\n"
            "| $3{:}45$ | $18$ | $15$ |\n"
            "| $4{:}00$ | $20$ | $18$ |\n"
            "| $4{:}15$ | $22$ | $21$ |\n"
            "| $4{:}30$ | $24$ | $24$ |"
        )
        md = md.replace(needle, table)

    return md


def patch_solution6_array(md: str) -> str:
    return re.sub(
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


def patch_solution8(md: str, mode: str) -> str:
    if "Solution 8" not in md:
        return md
    if mode == "strict":
        return md

    replacement = (
        "Solution 8 (Reconstructed)\n"
        "--------------------------\n\n"
        "> 注：该解法在原页面抓取中公式缺失较多。以下是基于原思路重建的可读版本（非逐字抄录）。\n\n"
        "令 $t$ 表示从 $1{:}30$ 开始计时的小时数，则在 $t\\ge 1$ 时两人都已出发。\n\n"
        "- Andy 的路程：\n"
        "  \\[D_A(t)=8t.\\]\n\n"
        "- Betsy 的路程（她晚 1 小时出发）：\n"
        "  \\[D_B(t)=12(t-1).\\]\n\n"
        "要求两人到起点距离相同，即\n"
        "\\[8t = 12(t-1).\\]\n"
        "解得\n"
        "\\[8t = 12t-12 \\Rightarrow 4t=12 \\Rightarrow t=3.\\]\n\n"
        "因此对应时刻为\n"
        "\\[1{:}30 + 3\\text{ 小时} = 4{:}30,\\]\n"
        "答案是\n"
        "\\[\\boxed{\\textbf{(E) }4{:}30}.\\]\n"
    )

    pattern = r"Solution 8.*?(?=\n[A-Z][^\n]*\n[-]{3,}|\Z)"
    return re.sub(pattern, lambda _: replacement, md, flags=re.S)


def download_formula_png(urls, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    ok = 0
    for u in urls:
        fn = os.path.basename(urllib.parse.urlparse(u).path)
        if not fn:
            continue
        dst = os.path.join(out_dir, fn)
        try:
            urllib.request.urlretrieve(u, dst)
            ok += 1
        except Exception:
            pass
    return ok


def make_zip(project_dir: str) -> str:
    out = project_dir.rstrip("/") + ".zip"
    if os.path.exists(out):
        os.remove(out)
    base = os.path.dirname(project_dir.rstrip("/"))
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(project_dir):
            for f in files:
                p = os.path.join(root, f)
                arc = os.path.relpath(p, base)
                zf.write(p, arc)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--project", required=True)
    ap.add_argument("--mode", choices=["strict", "reconstruct"], default="reconstruct")
    ap.add_argument("--zip", action="store_true")
    ap.add_argument("--download-formula-png", action="store_true")
    args = ap.parse_args()

    os.makedirs(args.project, exist_ok=True)
    os.makedirs(os.path.join(args.project, "assets"), exist_ok=True)

    mirror, raw = fetch_with_fallback(args.url)

    with open(os.path.join(args.project, "source_rjina.md"), "w", encoding="utf-8") as f:
        f.write(raw)

    md = extract_main_markdown(raw)
    md, formula_urls = convert_formula_images_to_latex(md)
    md = cleanup(md)
    md = patch_solution3_table(md)
    md = patch_solution6_array(md)
    md = patch_solution8(md, args.mode)

    front = (
        "# AoPS Problem Export\n\n"
        f"- Source: {args.url}\n"
        f"- Mirror: {mirror}\n"
        f"- Mode: {args.mode}\n"
        "- Math format: LaTeX (`$...$` / `\\[...\\]`)\n\n"
    )

    out_md = os.path.join(args.project, "problem.md")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(front + md)

    if args.download_formula_png and formula_urls:
        cnt = download_formula_png(formula_urls, os.path.join(args.project, "assets", "formula_png"))
        print(f"downloaded_formula_png={cnt}")

    if args.zip:
        z = make_zip(args.project)
        print(f"zip={z}")

    print(f"saved={out_md}")


if __name__ == "__main__":
    main()
