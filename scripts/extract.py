#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从旧简历/文档提取文字，供 resume-04 整理成 content.json。

用法：
    python scripts/extract.py <文件>

支持：.html/.htm（标准库）、.pdf（pymupdf）、.docx（python-docx，缺失时用 zipfile 兜底）、.txt/.md
输出：纯文本到 stdout；两栏 PDF 会先输出左栏再输出右栏，中间用分隔线隔开。
"""
from __future__ import annotations

import pathlib
import re
import sys
import zipfile
from html.parser import HTMLParser
from xml.etree import ElementTree as ET

BLOCK_TAGS = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "section", "article", "br"}


class _HtmlText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.out: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script", "title"):
            self.skip += 1
        elif tag in BLOCK_TAGS:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in ("style", "script", "title") and self.skip:
            self.skip -= 1
        elif tag in BLOCK_TAGS:
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def extract_html(path: pathlib.Path) -> str:
    p = _HtmlText()
    p.feed(path.read_text(encoding="utf-8", errors="replace"))
    text = "".join(p.out)
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def extract_pdf(path: pathlib.Path) -> str:
    import pymupdf
    doc = pymupdf.open(path)
    out: list[str] = []
    for page in doc:
        blocks = [b for b in page.get_text("blocks") if b[4].strip()]
        w = page.rect.width
        split = w * 0.42
        left = [b for b in blocks if b[2] <= split + 10]
        right = [b for b in blocks if b[2] > split + 10]
        two_col = len(left) >= 3 and len(right) >= 3
        if two_col:
            left.sort(key=lambda b: (b[1], b[0]))
            right.sort(key=lambda b: (b[1], b[0]))
            for b in left:
                out.append(" ".join(b[4].split()))
            out.append("\n—— 右栏 ——\n")
            for b in right:
                out.append(" ".join(b[4].split()))
        else:
            blocks.sort(key=lambda b: (round(b[1], 1), b[0]))
            for b in blocks:
                for ln in b[4].splitlines():
                    ln = " ".join(ln.split())
                    if ln:
                        out.append(ln)
    doc.close()
    return "\n".join(out)


def extract_docx(path: pathlib.Path) -> str:
    try:
        import docx  # type: ignore
        d = docx.Document(str(path))
        out = [p.text for p in d.paragraphs if p.text.strip()]
        for t in d.tables:
            for row in t.rows:
                cells = [c.text.strip() for c in row.cells]
                if any(cells):
                    out.append(" | ".join(cells))
        return "\n".join(out)
    except Exception:
        pass
    # 兜底：docx 是 zip，读 word/document.xml 里的 w:t
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml")
    root = ET.fromstring(xml)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    lines = []
    for p in root.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"):
        texts = [t.text or "" for t in p.findall(".//w:t", ns)]
        line = "".join(texts).strip()
        if line:
            lines.append(line)
    return "\n".join(lines)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("用法: python scripts/extract.py <文件>", file=sys.stderr)
        return 1
    path = pathlib.Path(argv[0]).expanduser().resolve()
    if not path.exists():
        print(f"ERROR: 找不到文件 {path}", file=sys.stderr)
        return 1
    suf = path.suffix.lower()
    try:
        if suf in (".html", ".htm"):
            text = extract_html(path)
        elif suf == ".pdf":
            text = extract_pdf(path)
        elif suf == ".docx":
            text = extract_docx(path)
        elif suf in (".txt", ".md", ".markdown"):
            text = path.read_text(encoding="utf-8", errors="replace")
        else:
            print(f"ERROR: 不支持的文件类型 {suf}（支持 html/pdf/docx/txt/md）", file=sys.stderr)
            return 1
    except Exception as e:
        print(f"ERROR: 提取失败: {e}", file=sys.stderr)
        return 1
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
