# image-to-html-reconstruct

一个用于把 UI 截图、设计稿或生成图还原成静态 HTML/CSS 的 Codex skill。

它不是“一次性把图片丢给模型生成网页”的提示词，而是一套分阶段的还原流程：先锁布局，再分类元素，再为每类元素选择合适的还原方式，最后用浏览器截图和视觉对比持续修正。

## 适用场景

- 把 UI 截图还原成可运行的 HTML/CSS。
- 把登录页、后台页、落地页、仪表盘等设计图复刻成静态页面。
- 对生成图或设计稿做结构化还原，并保留可验证的对比结果。
- 需要区分“布局问题、字体问题、素材问题、透明背景问题、工具能力问题”的高还原度任务。

## 当前核心思路

这个 skill 的重点是把还原过程拆开，避免所有问题混在一起：

1. **环境先行**：Python、Pillow、PyYAML、Node、Playwright 缺失时直接停止，不继续兜底。
2. **先锁布局**：先把视口、分割点、盒子、卡片、表单、文字和控件位置做稳。
3. **再分素材**：每个元素明确是 HTML/CSS、SVG、生成位图、后处理位图，还是工具能力阻塞。
4. **禁止伪成品**：截图裁剪只能做参考，不能直接冒充最终 icon 或复杂素材。
5. **复杂素材用合适介质**：3D、玻璃、霓虹、写实 hero 图优先走 PNG/WebP 图生图，不强行手写 SVG。
6. **持续验证**：必须保留浏览器截图、diff、heatmap、metrics 和区域 clips。

## 仓库结构

```text
.
├── SKILL.md
├── README.md
├── requirements.txt
├── agents/
│   └── openai.yaml
├── assets/
│   └── static-html-template/
├── references/
│   ├── asset-generation-prompts.md
│   ├── asset-medium-strategy.md
│   ├── element-classification-workflow.md
│   ├── layout-lock-pass.md
│   └── region-quality-gates.md
└── scripts/
    ├── check_asset_manifest.py
    ├── check_environment.ps1
    ├── compare_mockup.py
    ├── crop_regions.py
    ├── prepare_image_asset.py
    └── verify_html_mockup.ps1
```

根目录就是 skill 本体，没有再包一层同名目录。

## 环境要求

环境是硬前置。缺环境时不要继续执行还原任务。

必需环境：

- Python 3.12+
- pip
- Pillow
- PyYAML
- Node.js / npm
- 全局 Playwright
- Playwright Chromium 浏览器，或系统 Edge/Chrome

安装 Python 依赖：

```powershell
python -m pip install -r requirements.txt
```

安装 Playwright：

```powershell
npm install -g playwright
playwright install chromium
```

检查环境：

```powershell
.\scripts\check_environment.ps1
```

如果检查失败，先修环境，再重新运行检查。

## 如何安装为 Codex skill

把本仓库放到 Codex skills 目录中，例如：

```text
C:\Users\Administrator\.agents\skills\image-to-html-reconstruct
```

或者放到你的 `$CODEX_HOME/skills` 下。目录中必须能直接看到 `SKILL.md`，不要再多套一层同名文件夹。

## 基本使用方式

在 Codex 中提出类似请求：

```text
使用 image-to-html-reconstruct，把这张设计图完整还原为 HTML，并跑完整验证。
```

skill 会要求按阶段输出：

- `element-plan.json`
- `regions.json`
- `asset-manifest.json`
- `index.html`
- `styles.css`
- `reconstruction-notes.md`
- `verify/` 对比结果

## 标准执行流程

### 1. 检查环境

运行：

```powershell
.\scripts\check_environment.ps1
```

环境失败就停止。不要让环境问题混进还原质量问题里。

### 2. 元素分类

先创建 `element-plan.json`，为主要元素指定类型和还原方式。

常见类型：

```text
layout
text
control
control-group
ui-icon
decorative-icon
logo
background
texture
complex-asset
hybrid
```

常见还原方式：

```text
html-css
inline-svg
css-background
generated-raster
postprocessed-raster
approved-raw
blocked-native-alpha
accepted-approximation
```

### 3. 测量区域

创建 `regions.json`，记录整页、左右面板、登录卡片、hero 区域、功能卡片、底部流程条等关键区域。

区域格式：

```json
{
  "login-card": [1046, 94, 501, 658]
}
```

### 4. 锁定布局

先做真实 HTML/CSS：

- 文字是真实 HTML。
- 输入框、按钮、复选框是真实控件。
- 卡片、面板、间距、圆角、阴影先对齐。
- 复杂 hero 或写实素材先用占位框，不要让它影响整体布局。

布局未稳定前，不追求整页 MAE。

### 5. 选择素材介质

按元素选择最合适的介质：

| 元素 | 推荐方式 |
| --- | --- |
| 普通文字、按钮、输入框、卡片 | HTML/CSS |
| 标准 UI icon | SVG 或图标库 |
| 简单几何 Logo | SVG |
| 玻璃、3D、霓虹、写实 hero | PNG/WebP 图生图 |
| 密集纹理、科技波纹、复杂背景 | PNG/WebP 或简单 CSS/SVG |

截图裁剪默认只能放在 `assets/reference/`，不能直接进入最终 HTML/CSS。除非明确标记为 `approved-raw`。

### 6. 浏览器验证

使用脚本截图并对比：

```powershell
.\scripts\verify_html_mockup.ps1 `
  -Html output\index.html `
  -Reference source.png `
  -OutDir output\verify `
  -Viewport "1672x941" `
  -Prefix "run" `
  -Clip @("login-card:1046,94,501,658")
```

输出包括：

- `browser.png`
- `diff.png`
- `heatmap.png`
- `metrics.json`
- 各区域 diff / heatmap

### 7. 局部精修

一次只解决一个主要问题：

1. 几何位置
2. 元素分类
3. 字体和换行
4. 颜色、阴影、边框
5. 素材生成质量
6. 透明背景或绿幕清理

布局冻结后，除非全局比例确实错了，否则不要为了一个局部素材去大改全局 CSS。

## 输出目录约定

建议每次还原任务输出到独立目录：

```text
output/
  index.html
  styles.css
  element-plan.json
  regions.json
  asset-manifest.json
  reconstruction-notes.md
  assets/
    reference/
    generated/
  verify/
    browser.png
    diff.png
    heatmap.png
    metrics.json
```

## 质量判断

不要只看整页 diff。必须结合区域对比和人工观察。

优先级：

1. 视口尺寸和页面分割点
2. 主要盒子、表单、卡片位置
3. 真实文字和控件，不重叠不裁切
4. 字体、颜色、阴影、圆角
5. 素材质量和透明处理
6. 整页视觉一致性

复杂素材没有最终解决时，要明确记录为：

```text
needs-remake
requires-native-alpha
blocked-by-tooling
accepted-approximation
```

## 从前几轮验证中得到的经验

目前验证下来，方向是有效的：

- 先锁布局能显著减少反复。
- 普通 UI 元素必须回到 HTML/CSS 或 SVG。
- 复杂 hero 图不要强行 SVG 手绘，PNG/WebP 图生图更接近材质和光影。
- 绿幕抠图会误伤细霓虹线、玻璃边缘和柔光，这类问题应标记为透明能力问题，而不是用 HTML 碎片硬补。
- 每轮都保留验证产物，才能判断变化来自布局、素材还是样式。

## 不提交的内容

本地验证目录不属于仓库内容：

```text
validation/
pw-global-test/
```

它们已写入 `.gitignore`。这个仓库只维护 skill 本体、脚本、参考文档和模板。
