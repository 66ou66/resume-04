#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""resume-04 builder：把 content.json 套进「04 浅灰标题条」壳，输出 1 页 A4 的 PDF + HTML（不生成预览图）。

用法：
    python scripts/build.py content.json [--out-root DIR] [--profile FILE]

契约：
- 只做壳和排版，不改写内容。
- 内容超过 1 页时【不】自动压缩/删改，而是退出码 2 并报告哪一栏溢出。
- 文字与生成的 HTML 逐字核对（非空白字符计数）；不一致退出码 3。
- 成功退出码 0：PDF 写到 <output_root>/<姓名>-<岗位>.pdf，HTML 写到 <output_root>/html/<姓名>-<岗位>.html。
- 同名旧文件不丢：先移到 <archive_root>/<岗位>/（profile 里配 archive_root；没配则 <output_root>/_旧版/<岗位>/）。
"""
from __future__ import annotations

import argparse
import base64
import datetime as _dt
import html as _html
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from html.parser import HTMLParser

try:
    import pymupdf
except Exception:  # pragma: no cover
    print("ERROR: 需要 pymupdf，请先运行: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(4)

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
CSS_PATH = SKILL_DIR / "assets" / "shell-04.css"

EDGE_CANDIDATES = [
    os.environ.get("EDGE_PATH", ""),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge Beta\Application\msedge.exe",
]

ICONS = {
    "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "mail": '<path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/>',
    "github": '<path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22"/>',
    "pin": '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
}


def esc(s) -> str:
    return _html.escape("" if s is None else str(s), quote=True)


def icon(name: str) -> str:
    return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{ICONS.get(name, "")}</svg>'


# --------------------------------------------------------------------------- 内容块渲染

def render_contact(block: dict) -> str:
    rows = []
    for it in block.get("items", []):
        rows.append(
            f'<div class="c-row">{icon(it.get("icon", ""))}'
            f'<span class="k">{esc(it.get("label", ""))}</span>'
            f'<span class="v">{esc(it.get("value", ""))}</span></div>'
        )
    return (f'<section class="blk"><h2 class="blk-h">{esc(block.get("title", "联系方式"))}</h2>'
            f'<div class="contact">{"".join(rows)}</div></section>')


def render_entries(block: dict) -> str:
    parts = []
    for it in block.get("items", []):
        inner = ""
        # 证书式：只有 text + meta 时，先 text 后 meta
        if not it.get("title") and not it.get("sub"):
            if it.get("text"):
                inner += f'<div class="l-text">{esc(it["text"])}</div>'
            if it.get("meta"):
                inner += f'<div class="l-meta">{esc(it["meta"])}</div>'
        else:
            if it.get("title"):
                inner += f'<div class="l-title">{esc(it["title"])}</div>'
            if it.get("sub"):
                inner += f'<div class="l-sub">{esc(it["sub"])}</div>'
            if it.get("meta"):
                inner += f'<div class="l-meta">{esc(it["meta"])}</div>'
            if it.get("text"):
                inner += f'<div class="l-text">{esc(it["text"])}</div>'
        parts.append(f'<div class="l-item">{inner}</div>')
    return (f'<section class="blk"><h2 class="blk-h">{esc(block.get("title", ""))}</h2>'
            f'{"".join(parts)}</section>')


def render_skills(block: dict) -> str:
    groups = []
    for g in block.get("groups", []):
        lines = "".join(f'<p>{esc(x)}</p>' for x in g.get("items", []))
        groups.append(f'<div class="skill-group"><div class="skill-cat">{esc(g.get("name", ""))}</div>{lines}</div>')
    return (f'<section class="blk"><h2 class="blk-h">{esc(block.get("title", "专业技能"))}</h2>'
            f'{"".join(groups)}</section>')


def render_text(block: dict) -> str:
    return (f'<section class="summary"><h2 class="sec-h">{esc(block.get("title", ""))}</h2>'
            f'<p>{esc(block.get("paragraph", ""))}</p></section>')


def render_strip(block: dict) -> str:
    label = block.get("label", "")
    lbl = f'<span class="lbl">{esc(label)}</span>' if label else ""
    return f'<div class="strip">{lbl}{esc(block.get("text", ""))}</div>'


def render_items(block: dict) -> str:
    arts = []
    for it in block.get("items", []):
        head = f'<div class="r-head"><h3 class="r-title">{esc(it.get("title", ""))}</h3>'
        if it.get("date"):
            head += f'<span class="r-date">{esc(it["date"])}</span>'
        head += "</div>"
        sub = f'<div class="r-sub">{esc(it["sub"])}</div>' if it.get("sub") else ""
        desc = ""
        if it.get("desc"):
            dl = it.get("desc_label", "")
            dl_html = f'<b>{esc(dl)}</b>' if dl else ""
            desc = f'<p class="r-desc">{dl_html}{esc(it["desc"])}</p>'
        duties = it.get("duties") or []
        dlbl = (f'<div class="duty-lbl">{esc(it.get("duties_label", "我的职责"))}</div>'
                if duties else "")
        dhtml = []
        for d in duties:
            if isinstance(d, dict):
                lead = esc(d.get("lead", ""))
                text = esc(d.get("text", ""))
                dhtml.append(f'<p class="duty"><b>{lead}</b>{text}</p>' if lead else f'<p class="duty">{text}</p>')
            else:
                dhtml.append(f'<p class="duty">{esc(d)}</p>')
        arts.append(f'<article class="r-item">{head}{sub}{desc}{dlbl}{"".join(dhtml)}</article>')
    return (f'<section class="r-sec"><h2 class="sec-h">{esc(block.get("title", ""))}</h2>'
            f'{"".join(arts)}</section>')


RENDERERS = {
    "contact": render_contact,
    "entries": render_entries,
    "skills": render_skills,
    "text": render_text,
    "strip": render_strip,
    "items": render_items,
}


def build_html(content: dict, photo_uri: str | None, css: str) -> str:
    cols = content.get("columns") or {}
    left_blocks = cols.get("left") or []
    right_blocks = cols.get("right") or []

    def render_col(blocks):
        out = []
        for b in blocks:
            t = b.get("type")
            if t not in RENDERERS:
                raise ValueError(f"未知板块类型 type={t!r}；支持：{', '.join(RENDERERS)}")
            out.append(RENDERERS[t](b))
        return "\n".join(out)

    photo = f'<img class="photo" src="{photo_uri}" alt="">' if photo_uri else ""
    name = esc(content.get("name", ""))
    title = esc(content.get("title", ""))
    subtitle = esc(content.get("subtitle", ""))
    title_html = f'<div class="title">{title}</div>' if title else ""
    subtitle_html = f'<div class="subtitle">{subtitle}</div>' if subtitle else ""
    doc_title = " · ".join(x for x in [content.get("name", ""), content.get("title", "") or content.get("position", "")] if x)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(doc_title)}</title>
<style>{css}</style>
</head>
<body>
<div class="page"><div class="inner">
  <aside class="col-left">
    {photo}
    <div class="name">{name}</div>
    {title_html}
    {subtitle_html}
    {render_col(left_blocks)}
  </aside>
  <main class="main">
    {render_col(right_blocks)}
  </main>
</div></div>
</body>
</html>
"""


class _VisibleText(HTMLParser):
    """提取 HTML 可见文字（跳过 head/style/script/title）。"""

    def __init__(self):
        super().__init__()
        self.skip = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script", "title", "head"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("style", "script", "title", "head") and self.skip > 0:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.parts.append(data)


def html_visible_text(html_str: str) -> str:
    p = _VisibleText()
    p.feed(html_str)
    return "\n".join(p.parts)


# --------------------------------------------------------------------------- 环境 / 配置

def find_edge() -> str:
    for c in EDGE_CANDIDATES:
        if c and pathlib.Path(c).exists():
            return c
    w = shutil.which("msedge") or shutil.which("microsoft-edge")
    if w:
        return w
    raise RuntimeError("找不到 Microsoft Edge；可设置环境变量 EDGE_PATH 指向 msedge.exe")


def default_profile_path() -> pathlib.Path:
    env = os.environ.get("RESUME04_PROFILE")
    if env:
        return pathlib.Path(env).expanduser()
    return pathlib.Path.home() / ".resume-04" / "profile.json"


def load_json(path: pathlib.Path, *, encoding="utf-8-sig"):
    return json.loads(path.read_text(encoding=encoding))


def sanitize_filename(s: str) -> str:
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", s or "").strip()
    return s or "简历"


# --------------------------------------------------------------------------- PDF 渲染与分析

def render_pdf(edge: str, html_path: pathlib.Path, pdf_path: pathlib.Path):
    profile = pathlib.Path(tempfile.mkdtemp(prefix="resume04-edge-"))
    try:
        subprocess.run(
            [edge, "--headless=new", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
             f"--user-data-dir={profile}", f"--print-to-pdf={pdf_path}", html_path.as_uri()],
            capture_output=True, text=True, timeout=180, check=True,
        )
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    if not pdf_path.exists() or pdf_path.stat().st_size < 1000:
        raise RuntimeError("Edge 渲染失败：PDF 未生成或过小")


def analyze_pdf(pdf_path: pathlib.Path, expected_text: str) -> dict:
    doc = pymupdf.open(pdf_path)
    pages = doc.page_count
    page0 = doc[0]
    h, w = page0.rect.height, page0.rect.width
    split = 78 / 25.4 * 72  # 78mm

    def col_of(b):
        return "left" if b[2] <= split + 2 else "right"

    fill = {"left": 0.0, "right": 0.0}
    for b in page0.get_text("blocks"):
        if b[4].strip():
            c = col_of(b)
            fill[c] = max(fill[c], b[3])
    fill_pct = {k: round(v / h * 100, 1) for k, v in fill.items()}

    full_text = "\n".join(p.get_text() for p in doc)
    exp = Counter("".join(expected_text.split()))
    act = Counter("".join(full_text.split()))
    missing = exp - act
    extra = act - exp

    overflow = []
    for i in range(1, pages):
        p = doc[i]
        info = {"page": i + 1, "left": {"chars": 0, "samples": []}, "right": {"chars": 0, "samples": []}}
        for b in p.get_text("blocks"):
            t = b[4].strip()
            if not t:
                continue
            c = col_of(b)
            flat = "".join(t.split())
            info[c]["chars"] += len(flat)
            if len(info[c]["samples"]) < 2:
                info[c]["samples"].append(" ".join(t.split())[:60])
        overflow.append(info)

    doc.close()
    return {
        "pages": pages,
        "fill": fill_pct,
        "expected_chars": sum(exp.values()),
        "actual_chars": sum(act.values()),
        "missing": dict(missing),
        "extra": dict(extra),
        "overflow": overflow,
    }


def set_metadata_and_save(src_pdf: pathlib.Path, dst_pdf: pathlib.Path, title: str, author: str):
    doc = pymupdf.open(src_pdf)
    doc.set_metadata({"title": title, "author": author, "subject": "简历", "creator": "Microsoft Edge"})
    doc.save(dst_pdf, garbage=3, deflate=True)
    doc.close()


def archive_if_exists(src: pathlib.Path, archive_dir: pathlib.Path, stamp: str):
    """同名旧文件不删：移到 archive_dir；归档目录里重名再加时间戳。返回归档后的路径或 None。"""
    if not src.exists():
        return None
    archive_dir.mkdir(parents=True, exist_ok=True)
    dst = archive_dir / src.name
    if dst.exists():
        dst = archive_dir / f"{src.stem}-{stamp}{src.suffix}"
        k = 2
        while dst.exists():
            dst = archive_dir / f"{src.stem}-{stamp}-{k}{src.suffix}"
            k += 1
    shutil.move(str(src), str(dst))
    return dst


# --------------------------------------------------------------------------- 主流程

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="resume-04 builder：套 04 壳，导出 1 页 A4 简历")
    ap.add_argument("content", help="content.json 路径")
    ap.add_argument("--out-root", default=None, help="输出根目录（默认取 profile.output_root）")
    ap.add_argument("--profile", default=None, help="本地 profile.json 路径（默认 ~/.resume-04/profile.json）")
    args = ap.parse_args(argv)

    content_path = pathlib.Path(args.content).expanduser().resolve()
    if not content_path.exists():
        print(f"ERROR: 找不到 content.json: {content_path}", file=sys.stderr)
        return 4
    try:
        content = load_json(content_path)
    except Exception as e:
        print(f"ERROR: content.json 解析失败: {e}", file=sys.stderr)
        return 4

    profile_path = pathlib.Path(args.profile).expanduser() if args.profile else default_profile_path()
    profile = {}
    if profile_path.exists():
        try:
            profile = load_json(profile_path)
        except Exception as e:
            print(f"WARN: profile 解析失败，忽略: {e}", file=sys.stderr)

    # 必填：岗位名、姓名
    position = (content.get("position") or "").strip()
    name = (content.get("name") or profile.get("name") or "").strip()
    if not position:
        print("ERROR: 缺少岗位名 position（content.json 里加 \"position\": \"实施顾问\"）", file=sys.stderr)
        return 4
    if not name:
        print("ERROR: 缺少姓名 name（在 content.json 或本地 profile.json 里给出）", file=sys.stderr)
        return 4

    # 照片
    spec = content.get("photo", "auto")
    photo_uri = None
    if not (isinstance(spec, str) and spec.strip().lower() in ("", "none", "null", "no")):
        if spec is None or (isinstance(spec, str) and spec.strip().lower() == "auto"):
            p = profile.get("photo")
            if p:
                photo_path = pathlib.Path(p).expanduser()
                if not photo_path.is_absolute():
                    photo_path = profile_path.parent / photo_path
            else:
                photo_path = None
        else:
            photo_path = pathlib.Path(str(spec)).expanduser()
            if not photo_path.is_absolute():
                photo_path = content_path.parent / photo_path
        if photo_path and photo_path.exists():
            mime = "image/png" if photo_path.suffix.lower() == ".png" else "image/jpeg"
            photo_uri = f"data:{mime};base64," + base64.b64encode(photo_path.read_bytes()).decode("ascii")
        elif photo_path:
            print(f"WARN: 找不到照片 {photo_path}，本版不显示照片", file=sys.stderr)

    if not CSS_PATH.exists():
        print(f"ERROR: 缺少壳样式 {CSS_PATH}", file=sys.stderr)
        return 4
    css = CSS_PATH.read_text(encoding="utf-8")
    try:
        html_str = build_html(content, photo_uri, css)
    except Exception as e:
        print(f"ERROR: 生成 HTML 失败: {e}", file=sys.stderr)
        return 4

    expected_text = html_visible_text(html_str)

    # 渲染到临时目录
    tmpdir = pathlib.Path(tempfile.mkdtemp(prefix="resume04-build-"))
    try:
        tmp_html = tmpdir / "resume.html"
        tmp_pdf = tmpdir / "resume.pdf"
        tmp_html.write_text(html_str, encoding="utf-8")
        try:
            edge = find_edge()
            render_pdf(edge, tmp_html, tmp_pdf)
        except Exception as e:
            print(f"ERROR: 渲染失败: {e}", file=sys.stderr)
            return 4

        an = analyze_pdf(tmp_pdf, expected_text)
        fill = an["fill"]
        print(f"PAGES: {an['pages']}")
        print(f"FILL: left {fill['left']}% right {fill['right']}%")
        print(f"CHARS: expected {an['expected_chars']} / actual {an['actual_chars']}")

        text_ok = not an["missing"] and not an["extra"]
        if not text_ok:
            print("RESULT: TEXT_MISMATCH")
            if an["missing"]:
                print("MISSING_CHARS:", "".join(list(an["missing"].keys())[:40]))
            if an["extra"]:
                print("EXTRA_CHARS:", "".join(list(an["extra"].keys())[:40]))
            print("HINT: 渲染结果与内容的可见文字不一致，请检查 content.json 是否含异常字符。")
            return 3

        if an["pages"] > 1:
            print("RESULT: OVERFLOW")
            for o in an["overflow"]:
                for col, label in (("left", "左栏"), ("right", "右栏")):
                    if o[col]["chars"]:
                        print(f"  page {o['page']} {label}: {o[col]['chars']} 字；开头：{o[col]['samples'][0] if o[col]['samples'] else ''}")
            print("HINT: 内容超过 1 页 A4，已按约定不自动压缩/删改；请决定删减或调整内容后重跑。")
            return 2

        # 成功：PDF 平铺在 output_root 下，HTML 放 output_root/html/；同名旧版先归档
        out_root = pathlib.Path(args.out_root or content.get("output_root") or profile.get("output_root")
                                or (pathlib.Path.home() / "resume-04-output")).expanduser()
        html_dir = out_root / "html"
        out_root.mkdir(parents=True, exist_ok=True)
        html_dir.mkdir(parents=True, exist_ok=True)
        base = sanitize_filename(f"{name}-{position}")
        pdf_path = out_root / f"{base}.pdf"
        html_path = html_dir / f"{base}.html"

        archive_root = content.get("archive_root") or profile.get("archive_root")
        if archive_root:
            archive_dir = pathlib.Path(archive_root).expanduser() / sanitize_filename(position)
        else:
            archive_dir = out_root / "_旧版" / sanitize_filename(position)
        stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        archived = []
        for old in (pdf_path, html_path):
            moved_to = archive_if_exists(old, archive_dir, stamp)
            if moved_to:
                archived.append(moved_to)

        html_path.write_text(html_str, encoding="utf-8")
        meta_title = " · ".join(x for x in [name, content.get("title") or position, "04"] if x)
        set_metadata_and_save(tmp_pdf, pdf_path, meta_title, name)

        print("RESULT: OK")
        for m in archived:
            print(f"ARCHIVED: {m}")
        print(f"HTML: {html_path}")
        print(f"PDF: {pdf_path}")
        return 0
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
