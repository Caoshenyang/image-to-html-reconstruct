# image-to-html-reconstruct

这份 README 说明当前执行流程。它是给人看的；skill 本体保持精简，只在需要时读取短 reference。

## 目标

把 UI 截图或设计图转换成可运行的 HTML/CSS，并保留可度量的视觉对比结果。流程是分阶段的，不是一口气生成完。

## 环境前置

这个 skill 假设机器已经具备必需环境。还原前先运行检查：

```powershell
cd D:\A\image-to-html-reconstruct
& .\scripts\check_environment.ps1
```

必需环境：

- Python 3.12+
- pip
- Pillow
- PyYAML
- 全局 Playwright
- Playwright Chromium 浏览器

如果检查失败，先停止。修好环境后，再重新运行检查。

常见手动安装命令：

```powershell
python -m pip install -r D:\A\image-to-html-reconstruct\requirements.txt
npm install -g playwright
playwright install chromium
```

如果在 Windows 上校验中文 skill，请使用 UTF-8 模式：

```powershell
$env:PYTHONUTF8 = "1"
python C:\Users\Administrator\.codex\skills\.system\skill-creator\scripts\quick_validate.py D:\A\image-to-html-reconstruct
```

## 核心原则

先稳定结构，再为每类元素选择正确还原方式，最后抠细节。复杂素材不能反过来破坏布局、字体和控件。

## 执行流程

### 1. 观察源图

记录源图尺寸、目标视口、主要分割点、视觉层级、字体、颜色和难点素材。

### 2. 元素分类

创建 `element-plan.json`。每个重要元素建议包含：

- `id`
- `type`
- `sourceRegion`
- `restoreAs`
- 可选 `medium`
- `fidelityRisk`
- `notes`

常用类型：`layout`、`text`、`control`、`control-group`、`ui-icon`、`decorative-icon`、`logo`、`background`、`texture`、`complex-asset`、`hybrid`。

常用还原方式：`html-css`、`inline-svg`、`css-background`、`generated-raster`、`postprocessed-raster`、`approved-raw`、`blocked-native-alpha`、`accepted-approximation`。

### 3. 测量区域

创建 `regions.json`，用 `[x, y, width, height]` 记录整页、主要面板、表单/卡片、重复组、hero/素材、页脚/底部区域和问题区域。

### 4. 锁定布局

构建第一版可运行 HTML/CSS：

- 文字是真实 HTML
- 按钮、输入框、复选框、链接是真实控件
- 布局容器是真实结构
- 普通 UI 图标使用 SVG 或图标库
- 未完成的复杂素材使用测量过的占位框

占位素材还没完成时，不要追整页 MAE。

### 5. 创建素材清单

创建 `asset-manifest.json`。截图裁剪只能放在 `assets/reference/` 作为参考。最终可用素材放在 `assets/generated/` 或内联 SVG。

常用状态：

- `needs-remake`
- `generated`
- `cleaned`
- `vectorized`
- `approved-raw`
- `requires-native-alpha`
- `blocked-by-tooling`
- `accepted-approximation`

### 6. 选择还原介质

按元素选择介质：

- HTML/CSS：文字、布局、控件、卡片、简单背景
- 内联 SVG / 图标库：标准 UI 图标
- SVG：简单扁平装饰符号或几何 Logo
- PNG/WebP 图生图：3D、玻璃、发光、写实、密集纹理
- 需要原生透明：玻璃、霓虹、细线素材，且绿幕清理会损伤关键细节时

不要把截图 icon 当最终图标。不要强行用 SVG 手绘复杂 3D / 玻璃 hero，除非源图本身就是扁平矢量。

### 7. 验证

运行 Playwright 截图和区域对比：

```powershell
& D:\A\image-to-html-reconstruct\scripts\verify_html_mockup.ps1 `
  -Html output\index.html `
  -Reference source.png `
  -OutDir output\verify `
  -Viewport "1672x941" `
  -Prefix "run" `
  -Clip @("login-card:1046,94,501,658")
```

保留浏览器截图、diff、heatmap 和 metrics JSON。

### 8. 精修

一次只处理一个主要原因：

1. 几何位置
2. 元素分类或介质选择
3. 字体
4. 颜色、阴影、边框
5. 素材生成或清理
6. 透明/背景质量

布局冻结后，除非视口、分割点或全局缩放确实错了，否则不要做全局 CSS 改动。

### 9. 交付

期望输出：

```text
output/
  index.html
  styles.css
  assets/
    reference/
    generated/
  element-plan.json
  regions.json
  asset-manifest.json
  reconstruction-notes.md
  verify/
    browser.png
    diff.png
    heatmap.png
    metrics.json
```

最终报告要说明：哪些已完成、哪些只是近似、哪些被工具能力阻塞，以及哪些验证产物能证明当前状态。

## EZ Admin Gin 测试得到的经验

目前验证出来的方向是：

1. 先锁布局；
2. 文字和控件保留为 HTML；
3. 普通 UI 图标用 SVG；
4. 复杂 hero 视觉优先用 PNG/WebP 图生图；
5. 不把弱 SVG、受损绿幕结果或原始裁剪当最终成品；
6. 保留对比产物，让下一轮清楚知道变化在哪里。

hero cube 测试说明：PNG/WebP 生成的材质还原明显好于 SVG，但绿幕清理可能损伤细霓虹线。这类问题应该记录为透明/工具能力问题，而不是通过扭曲 HTML 布局来掩盖。
