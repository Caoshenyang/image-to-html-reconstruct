# 元素分类

实现前先创建 `element-plan.json`。这样可以避免用错介质，例如用 SVG 画渲染玻璃艺术，或把截图裁剪当 UI 图标。

## 最小结构

```json
[
  {
    "id": "hero-cube",
    "type": "complex-asset",
    "sourceRegion": [490, 86, 430, 430],
    "restoreAs": "generated-raster",
    "medium": "webp",
    "alphaPolicy": "native-alpha-preferred",
    "fidelityRisk": "high",
    "notes": "玻璃、霓虹、细发光线和柔光。"
  }
]
```

## 类型

使用：`layout`、`text`、`control`、`control-group`、`ui-icon`、`decorative-icon`、`logo`、`background`、`texture`、`complex-asset`、`hybrid`。

## 还原方式

- `html-css`：布局、文字、卡片、控件、简单背景。
- `inline-svg`：标准图标和简单扁平符号。
- `css-background`：渐变、点阵、简单网格、阴影。
- `generated-raster`：用于 3D、玻璃、发光、写实、密集纹理的 PNG/WebP。
- `postprocessed-raster`：生成位图后再做绿幕/alpha 清理。
- `approved-raw`：极少数经过明确审查后允许使用的原图裁剪。
- `blocked-native-alpha`：当前工具无法为该素材生成干净透明背景。
- `accepted-approximation`：明确接受较低还原度。

## 规则

- 文字保持 HTML，除非它是 Logo 或 hero 符号的一部分。
- UI 控件保持 HTML/CSS。
- 标准 UI 图标使用 SVG 或图标库。
- 含玻璃、霓虹、细线、柔光或透明感的复杂 hero 图，先按 `generated-raster` 处理，不要先 SVG。
- 如果绿幕清理损伤细线、光晕、玻璃、烟雾或透明感，标记为 `blocked-native-alpha` 或重新生成。除非源图本身就是分层设计，否则不要用额外 HTML 碎片去补一体化素材。
- 如果背景需要可换主题，不要把大块页面背景烘焙进 hero 素材。
- 每个未解决的 `needs-remake` 或阻塞元素都必须写进 notes。
