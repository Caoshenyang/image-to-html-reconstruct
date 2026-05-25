# 素材介质策略

先选择素材介质，再开始绘制或生成。

| 元素 | 优先使用 | 避免 |
| --- | --- | --- |
| 3D/玻璃 hero、写实渲染、霓虹发光物体 | PNG/WebP 图生图 | SVG/CSS 手绘 |
| 密集波纹/网格、颗粒、极光、纹理 | PNG/WebP；确实是线性图案时可用简单 CSS/SVG | 大量 HTML 微元素 |
| Logo 标志 | 几何形用 SVG；浮雕/渲染质感用 PNG/WebP | 原图裁剪 |
| 装饰图标 | 扁平图标用 SVG；玻璃/3D/发光用 PNG/WebP | 截图裁剪图标 |
| 标准 UI 图标 | 内联 SVG / 图标库 | PNG 截图 |
| 文字、标签、按钮、输入框、卡片 | HTML/CSS | 烘焙成图片的文字 |

## PNG/WebP 规则

1. 把源区域裁剪到 `assets/reference/`。
2. 只针对该素材写 prompt，不要生成整页。
3. 可用时优先原生透明。如果只能绿幕，清理后必须检查细线、光晕、玻璃和透明感。
4. 生成尺寸大于展示尺寸，再缩小。
5. 放入已锁定的边界，使用明确尺寸。
6. 对受影响区域做对比，再快速看一次整页截图。

如果绿幕清理损伤一体化的玻璃、霓虹或细线素材，不要当作最终结果。除非用户明确接受近似，否则标记为 `blocked-native-alpha` 或 `requires-native-alpha`。

## 素材清单状态

允许状态：`needs-remake`、`generated`、`cleaned`、`vectorized`、`approved-raw`、`requires-native-alpha`、`blocked-by-tooling`、`accepted-approximation`。

被 HTML/CSS 使用的素材必须有允许的最终状态，并且 `allowedInHtml: true`。`needs-remake`、`requires-native-alpha` 和 `blocked-by-tooling` 的素材不能被 HTML/CSS 引用。
