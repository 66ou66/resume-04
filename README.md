# resume-04

一个给 AI coding agent 用的「简历壳」技能：把现成文字套进固定的 **04 浅灰标题条** 双栏模板，导出正好 1 页 A4 的 HTML + PDF。

> 只管壳和排版，不改写内容。适合「内容已定稿，只差一份干净精致的排版」的场景。

![example](examples/example-preview.png)

## 它长什么样

- A4 正好 1 页；双栏 78mm + 132mm
- 白底 + 浅灰标题条 `#f2f3f5` + `#e5e7eb` 细线
- 联系方式小图标（☎ ✉ GitHub ⌂）+ 小灰标签
- 无深蓝、无胶囊标签、无 ●◆■ 装饰符号
- 字体：Segoe UI + 微软雅黑；日期灰字右对齐、等宽数字

## 安装（Windows）

要求：Python 3.10+（建议 3.11）、Microsoft Edge（系统自带）、`pymupdf`。

```powershell
git clone https://github.com/66ou66/resume-04.git "$env:USERPROFILE\.agents\skills\resume-04"
cd "$env:USERPROFILE\.agents\skills\resume-04"
python -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File scripts\install.ps1
```

`install.ps1` 会把 `resume-04` 软链（junction）到本机各 agent 的 skills 目录：ZCode、Claude Code、Qwen Code、Trae CN、Qoder、WorkBuddy、MiniMax、Continue、Codex（只处理已安装的 agent）。

也可以不用脚本：把 `resume-04` 文件夹直接复制进任一 agent 的 `skills\` 目录即可。下载 ZIP 解压同理。

## 配置本地资料（一次）

创建 `%USERPROFILE%\.resume-04\profile.json`（示例见 `scripts/profile.example.json`）：

```json
{
  "name": "你的姓名",
  "photo": "photo.jpg",
  "output_root": "D:\\你的简历目录",
  "archive_root": "D:\\你的简历目录\\现阶段不用的简历"
}
```

- `photo`：证件照路径，相对 `profile.json` 所在目录（也可以写绝对路径）。
- `output_root`：PDF 输出目录，HTML 进它的 `html\` 子文件夹；不设则输出到 `~/resume-04-output/`。
- `archive_root`：旧版归档根目录；同名旧 PDF/HTML 覆盖前会先移到 `archive_root\<岗位>\`（不设则 `output_root\_旧版\<岗位>\`）。
- `content.json` 里 `"photo": "auto"` 会用这里的照片。

## 使用

安装后，在任意 agent 里说：

- 「做实习简历」
- 「优化实习简历」
- 「简历排版」
- 「套 04 壳」/「换壳」

或者直接 `/resume-04`。

Agent 会：读内容（贴的文字 / Word / Markdown / 旧简历 HTML、Word、PDF）→ 整理成 `content.json` → 调 `scripts/build.py` → 输出到 `<output_root>`：

```
<output_root>/
├── 姓名-岗位.pdf
└── html/
    └── 姓名-岗位.html
```

同名旧版会先归档到 `archive_root\<岗位>\` 再写新文件。不生成预览图，也不建说明文件。

**内容超 1 页时不会自动压缩**：脚本退出码 2 并报告哪一栏溢出多少，由你决定删/改。

### 直接跑脚本

```powershell
python scripts\build.py examples\example-content.json --out-root .\out
```

## 内容格式（content.json）

完整字段与 6 种板块（`contact` / `entries` / `skills` / `text` / `strip` / `items`）见
[`references/content-schema.md`](references/content-schema.md)；可运行示例见 [`examples/example-content.json`](examples/example-content.json)。

板块可增删、换顺序、换左右栏；文字原样排进简历。

## 改壳

只改一个文件：`assets/shell-04.css`（所有 agent 共享同一份，改完立即全部生效）。

## 目录

```
resume-04/
├── SKILL.md                     # agent 入口
├── README.md
├── LICENSE
├── requirements.txt
├── assets/shell-04.css          # 04 壳唯一视觉来源
├── scripts/
│   ├── build.py                 # content.json → HTML → PDF → 校验
│   ├── extract.py               # 旧简历提文字
│   ├── install.ps1              # 链接到各 agent 的 skills 目录
│   └── profile.example.json
├── references/content-schema.md
└── examples/
    ├── example-content.json
    └── example-preview.png
```

## License

MIT。联系方式图标路径来自 [Feather Icons](https://feathericons.com/)（MIT）。
