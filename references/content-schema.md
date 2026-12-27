# content.json 结构说明

`resume-04` 只认这一个输入文件。所有可见文字都放在里面；**写进 content.json 的文字会原样排进简历，不要借排版顺手改写内容。**

## 顶层字段

| 字段 | 必填 | 说明 |
|---|---|---|
| `position` | 是 | 岗位名，用于输出文件名 `姓名-岗位.pdf`。例如 `"实施顾问"` |
| `name` | 是* | 姓名。不填时用本地 `profile.json` 的 `name` |
| `title` | 否 | 姓名下方一行（如 `实施顾问（实习）`） |
| `subtitle` | 否 | 方向副标题（如 `业务流程 · 数据导入 · 文档撰写`） |
| `photo` | 否 | 默认 `"auto"`：用本地 profile 的照片；`"none"`：不显示照片；也可给图片路径（相对 content.json） |
| `output_root` | 否 | PDF 输出目录（HTML 放它的 `html\` 子文件夹）；默认取 profile 的 `output_root`，再没有就 `~/resume-04-output` |
| `archive_root` | 否 | 同名旧版归档根目录（归档到 `<archive_root>\<岗位>\`）；默认取 profile，没配就 `output_root\_旧版\<岗位>\` |
| `columns` | 是 | `{ "left": [...板块...], "right": [...板块...] }`；数组顺序就是自上而下的顺序，可增删、换序 |

## 板块（block）通用结构

每个板块都是 `{ "type": "...", ... }`。**左栏与右栏都可以放任何类型**；04 的默认分工是：

- 左栏：`contact` → `entries`（教育/实习/证书）→ `skills`
- 右栏：`strip`（实习安排）→ `text`（个人简介）→ `items`（项目/实践）

### 1. `contact` — 联系方式

```json
{
  "type": "contact",
  "title": "联系方式",
  "items": [
    { "icon": "phone", "label": "电话", "value": "138-0000-0000" },
    { "icon": "mail", "label": "邮箱", "value": "name@example.com" },
    { "icon": "github", "label": "GitHub", "value": "github.com/example" },
    { "icon": "pin", "label": "现居", "value": "示例城市" }
  ]
}
```

- `icon` 可选：`phone` / `mail` / `github` / `pin`（也支持别的 `label` 配这四个图标，如"现居城市"用 `pin`）。
- 每一行是「小图标 + 小灰标签 + 值」；不放心的联系方式可以直接删掉那一项。

### 2. `entries` — 左栏条目（教育背景 / 实习经历 / 证书 / 其他小条目）

```json
{
  "type": "entries",
  "title": "教育背景",
  "items": [
    { "title": "示例大学", "sub": "软件工程（本科）· 2028 届", "meta": "2024.09 – 2028.06", "text": "主修课程：……" }
  ]
}
```

- 每条可用字段：`title`（粗体主行）、`sub`（加粗副行）、`meta`（灰字小行，日期/状态）、`text`（正文说明）。
- 渲染顺序：`title` → `sub` → `meta` → `text`。
- **证书式**：没有 `title` 也没有 `sub` 时，按 `text` → `meta` 顺序渲染（如 `示例平台初级开发工程师认证` 下方 `已通过`）。

### 3. `skills` — 技能分组（纯文字，不是胶囊标签）

```json
{
  "type": "skills",
  "title": "专业技能",
  "groups": [
    { "name": "沟通与汇报", "items": ["项目汇报 PPT、讲稿与 Q&A 预案", "团队内部分享"] }
  ]
}
```

- `groups[].items` 里每一项渲染为一行文字；顺序即显示顺序。

### 4. `text` — 段落（个人简介 / 自我评价等）

```json
{ "type": "text", "title": "个人简介", "paragraph": "……" }
```

- 一个板块只有一段；放在左栏或右栏都可以。

### 5. `strip` — 顶部重点条（实习安排等）

```json
{ "type": "strip", "label": "实习安排", "text": "2027 年 1 月下旬起可全职实习 6 个月……" }
```

- 左边一道黑竖线 + 粗体标签 + 正文；通常放在右栏第一个。

### 6. `items` — 右栏条目（项目经历 / 实践经历 / 工作经历）

```json
{
  "type": "items",
  "title": "项目经历",
  "items": [
    {
      "title": "图书借阅管理系统",
      "date": "2026.03 – 2026.06",
      "sub": "个人项目 · 独立开发",
      "desc_label": "项目介绍：",
      "desc": "项目介绍……",
      "duties_label": "我的职责",
      "duties": [
        { "lead": "需求与设计：", "text": "……" },
        { "lead": "数据与报表：", "text": "……" }
      ]
    }
  ]
}
```

- `title` 与 `date` 同一行（日期靠右灰字）；`sub` 副行；`desc` 一段介绍，`desc_label` 是可选的粗体引导词（如 `项目介绍：`，不填就没有引导词）；`duties_label` 默认为 `我的职责`（有 `duties` 才显示）。
- `duties` 里每项：`{ "lead": "粗体引导词（含冒号）", "text": "正文" }`；也可以直接给字符串（无粗体引导词）。
- 像"实践经历"这种只有 `title` + `desc` 的条目：省略 `date`/`sub`/`duties` 即可。

## 完整示例

见 `examples/example-content.json`（可直接运行：`python scripts/build.py examples/example-content.json --out-root ./out`）。

## 写 content.json 的约定

1. 文字保持输入原样（数字、标点、空格、括号都照抄），不要扩写、不要润色。
2. 板块顺序/左右栏按内容需要调整；某一栏放不下的问题由 `build.py` 报超页（退出码 2），由用户决定删改，**不要自动压缩字号或删内容**。
3. 缺姓名、岗位名、联系方式、照片时，先问用户，不要编造。
4. 一个板块都不放也可以（该栏留白），但至少要有 `columns`。
