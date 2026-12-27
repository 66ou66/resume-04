---
name: resume-04
description: 做/优化实习简历（以及其他岗位简历）时使用：把现成内容套进「04 浅灰标题条」双栏壳，导出正好 1 页 A4 的 HTML + PDF。用户说「做实习简历」「优化实习简历」「做份简历」「改简历」「简历排版」「套 04 壳」「换壳」或直接说 /resume-04 时触发。只管壳和排版，不改写内容；输入可以是贴的文字/文档，或旧简历 HTML/Word/PDF。
---

# resume-04 · 04 浅灰标题条简历壳

## 这个 skill 做什么

把用户给的内容原样整理成 `content.json`，套进固定的 **04 壳**（双栏 78mm + 132mm、浅灰标题条 `#f2f3f5`、联系方式小图标、无深蓝/无胶囊标签/无 ●◆■ 符号），用 Edge 无头打印成 **正好 1 页 A4**，输出 HTML + PDF + 预览图到新的日期文件夹。

- 输入两种都收：**① 用户贴的文字 / Word / Markdown / txt；② 旧简历文件（HTML 优先，Word 次之，PDF 兜底）**。
- 输出：`<output_root>\优化版-YYYYMMDD\`（重名自动 `-2`、`-3`），`姓名-岗位.html` + `.pdf` + `-预览.png`。绝不覆盖旧文件夹。
- 全流程**不用停下来确认**，整理好直接排、直接出文件。

## 不做什么

- **不改写、不润色、不扩写用户的内容**；数字、标点、措辞照抄（只做排版）。
- 不做 JD 诊断、不做内容审校、不跑红线词/数字/半角标点扫描。
- 内容超过 1 页时**不自动压缩字号/行距、不删内容**——报超，让用户决定。

## 文件（相对本 skill 目录）

- `assets/shell-04.css` —— 04 壳唯一视觉来源（以后优化壳只改这一份）
- `scripts/build.py` —— content.json → HTML → PDF → 校验 → 输出
- `scripts/extract.py` —— 从 HTML / PDF / DOCX / TXT / MD 提文字
- `references/content-schema.md` —— content.json 的完整字段与板块类型说明（写 content.json 前先读）
- `examples/example-content.json` —— 脱敏示例
- `scripts/profile.example.json` —— 本地 profile 示例

## 本地配置（每台机器一次）

`%USERPROFILE%\.resume-04\profile.json`（可用环境变量 `RESUME04_PROFILE` 改路径）：

```json
{
  "name": "你的姓名",
  "photo": "photo.jpg",
  "output_root": "D:\\你的简历目录"
}
```

- `photo` 相对 profile.json 所在目录；`content.json` 里 `"photo": "auto"` 时用它。
- `output_root` 是输出根目录；不设就输出到 `~/resume-04-output/`。
- 没有 profile 也能跑：姓名从 content.json 取，照片不显示，输出到 `~/resume-04-output/`。

## 工作流程

1. **拿内容**
   - 用户直接贴了文字 / 给了 Word、Markdown、txt → 直接读。
   - 给了旧简历文件 → 先跑 `python "<skill目录>/scripts/extract.py" "<文件>"` 拿文字；**有 HTML 源文件时优先用 HTML**。提取结果只用来整理内容，不要凭空改写。
   - 什么都没给 → 问用户要简历内容（文字或旧简历文件）。
2. **写 content.json**
   - 先读 `references/content-schema.md`，按其结构生成 JSON（放系统临时目录或用户 workspace，不要写进 skill 目录）。
   - 固定 `position`（岗位名，用于文件名）；`name`、`title`、`subtitle`、`photo`（默认 `"auto"`）。
   - 板块顺序/左右栏按内容组织：默认 左 = 联系方式 / 教育背景 / 实习经历 / 证书 / 专业技能，右 = 实习安排 / 个人简介 / 项目经历 / 实践经历；**可增删、换序、换栏**。
   - 文字逐字照抄；缺姓名、岗位名、联系方式、照片时先问用户，不要编造（用户说不要照片 → `"photo": "none"`）。
3. **构建**
   ```
   python "<skill目录>/scripts/build.py" "<content.json路径>"
   ```
4. **看结果，按退出码处理**
   - `RESULT: OK`（退出码 0）→ 把 `OUTPUT_DIR`、`PDF`、`HTML`、`PNG` 路径告诉用户。
   - `RESULT: OVERFLOW`（退出码 2）→ 报告哪一栏溢出、溢出多少字（看 `page 2 ...` 行），**不要自己缩字号或删内容**；请用户决定删/改。
   - `RESULT: TEXT_MISMATCH`（退出码 3）→ 报告 `MISSING_CHARS` / `EXTRA_CHARS`，检查 content.json 是否有异常字符。
   - 其他错误（找不到 Edge / 缺 pymupdf / JSON 格式）→ 按 stderr 提示处理；缺依赖可运行 `python -m pip install -r "<skill目录>/requirements.txt"`。

## 硬规矩

- 只新建 `优化版-YYYYMMDD` 文件夹，**绝不修改或覆盖用户已有的简历文件**。
- 04 壳参数已固化在 `assets/shell-04.css`：不要临时改配色/加胶囊标签/加装饰符号；用户要改壳，改 CSS 那份文件（所有 agent 共用同一份）。
- 保持正好 1 页 A4。超页就报给用户，不擅自压缩。
- 不改内容：输入里怎么写就怎么排。

## 兼容性

纯 Python（`pymupdf`）+ Microsoft Edge 无头打印，不依赖任何 agent 私有工具；ZCode / WorkBuddy / Trae CN / Qoder / MiniMax 等只要加载了本 skill 并有 shell 就能用。Windows 环境。
