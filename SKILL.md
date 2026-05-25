---
name: image-to-html-reconstruct
description: 将截图、设计稿、生成 UI 图或页面图片还原为可运行的静态 HTML/CSS，并通过元素分类、素材策略、浏览器截图验证和视觉 diff 迭代来接近原图。Use when asked to restore an image to HTML, convert screenshot/design to web page, recreate landing page from image, or closely match a reference UI.
---

# 图片还原 HTML

把 UI 图片还原成可运行的静态 HTML/CSS。按阶段推进：先分类元素，再锁定布局，再选择合适的还原方式，之后抠细节，并始终保留对比证据。

## 执行流程

1. **元素分类**：创建 `element-plan.json`，覆盖布局、文字、控件、图标、背景、纹理、Logo、复杂素材。
2. **区域测量**：创建 `regions.json`，用 `[x, y, width, height]` 记录主要区域和关键元素。
3. **选择方式**：为每个元素指定 `html-css`、`inline-svg`、`css-background`、`generated-raster`、`postprocessed-raster`、`approved-raw`、`blocked-native-alpha` 或 `accepted-approximation`。
4. **锁定布局**：先用真实 HTML/CSS 做文字、控件、卡片、间距和简单图标；未完成的复杂素材用测量过的占位框。
5. **验证布局**：按源图视口截图，对整页和关键区域做对比，再进入素材调优。
6. **局部精修**：一次只替换或调整一个素材；字体、颜色、阴影也尽量局部调整，并重新验证受影响区域。
7. **交付证据**：保留源图、浏览器截图、diff、heatmap、metrics、`element-plan.json`、`asset-manifest.json` 和未解决问题说明。

## 按需读取这些参考

- 实现前读取 `references/element-classification-workflow.md`。
- 第一版 HTML/CSS 前读取 `references/layout-lock-pass.md`。
- 使用或生成素材前读取 `references/asset-medium-strategy.md`。
- 生成位图素材时读取 `references/asset-generation-prompts.md`。
- 判断质量或准备停止时读取 `references/region-quality-gates.md`。

## 脚本

- `scripts/check_environment.ps1`：在开始还原前检查本地必需环境。
- `scripts/compare_mockup.py`：对比原图和浏览器截图，输出 diff、heatmap、metrics。
- `scripts/crop_regions.py`：把命名区域裁剪到 `assets/reference/`。
- `scripts/prepare_image_asset.py`：对素材做 alpha / 绿幕清理。
- `scripts/check_asset_manifest.py`：阻止未批准的原图裁剪或不完整素材进入 HTML/CSS。
- `scripts/verify_html_mockup.ps1`：浏览器截图并执行对比。

Playwright 脚本可以使用全局安装的 Playwright 和系统 Edge/Chrome。Python 脚本需要 `requirements.txt` 中的包。

环境是硬前置，先检查：

```powershell
& .\scripts\check_environment.ps1
```

如果检查失败，停止并报告缺失依赖。不要在 Python、必需包、Node/npm、Playwright 不可用时继续还原或验证。

## 输出约定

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

## 质量优先级

优先保证：

1. 页面尺寸、左右/上下分割点、主要盒子和比例
2. 元素分类正确，并选择正确还原方式
3. 文字和控件是真实 HTML，不能重叠或裁切
4. 字体、换行、颜色、阴影、边框、圆角
5. 素材质量、位置、透明/背景处理
6. 区域指标和人工并排观察

没有用浏览器截图和原图做过对比时，不要声称像素级还原。

## 硬规则

- 严肃还原任务不能跳过 `element-plan.json`。
- 复杂 3D、玻璃、写实、霓虹 hero 图，不要强行用 SVG 手绘，除非源图本身就是扁平矢量。
- 未完成素材不能带偏整体布局。先锁布局，再局部替换素材。
- HTML/CSS 不得引用未批准的原图裁剪，除非在 `asset-manifest.json` 中标记为 `approved-raw`。
- 不要把截图裁出来的 icon 当最终图标。
- 页面文字不要烘焙进装饰素材，除非它本来就是 Logo 或 hero 符号的一部分。
- 不要掩盖未解决的还原问题。标记为 `needs-remake`、`requires-native-alpha`、`blocked-by-tooling` 或 `accepted-approximation`。
- 不要只看整页 diff。必须包含关键区域 clips。
- 环境缺失时不要继续。环境问题是硬阻塞，不是还原流程的一部分。
