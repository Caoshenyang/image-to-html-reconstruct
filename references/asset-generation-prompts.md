# 素材生成 Prompt

当裁剪区域需要变成干净的生产素材时，使用这些 prompt。裁剪图只是参考输入，不是最终素材，除非它已经足够高清且能自然融合。复杂 3D、玻璃、hero 视觉优先使用 PNG/WebP 图生图，不要手写 SVG。

## 3D Hero 物体

```text
Based on the reference crop, recreate only the central 3D hero object as a standalone web asset.
Preserve the transparent blue glass material, neon edges, cube perspective, Go and Vue symbols, glowing base, and circular orbit lines.
No surrounding page text, no login form, no feature cards, no browser UI.
Prefer transparent background. If transparency is not available, use a perfectly flat #00ff00 chroma-key background with no shadow or glow touching the background.
Keep generous padding around the object.
Do not use #00ff00 anywhere in the object.
Output as a high-resolution PNG/WebP-style raster asset, not a flat vector illustration.
```

## 科技波纹背景

```text
Recreate only the dark blue technology wave background from the reference.
Deep navy background, subtle dotted grid, blue wireframe wave arcs near the bottom, soft electric-blue glow lines.
No text, no icons, no cards, no 3D cube, no logo.
Seamless enough to sit behind HTML content.
Output as a full-width background texture.
```

## Logo 标志

```text
Based on the reference crop, recreate only the EZ logo mark as a standalone asset.
Preserve the hexagonal blue shield, white EZ letters, beveled gradient, and crisp edges.
Pure white background. Centered. Large size. No text outside the mark, no shadow box, no mockup.
Leave generous white padding for cropping.
```

## 玻璃卡片装饰

```text
Recreate only the decorative glass/light effect from the reference crop.
Transparent blue glass, soft bloom, subtle edge highlights, no readable text, no UI controls.
Use #00ff00 chroma-key background for removal.
Keep the object opaque enough for clean keying.
```

## Prompt 规则

- 每次只生成一个素材。不要把 Logo、hero、图标和背景混在一张图里。
- 不要要求生成文字，除非文字本来就是 Logo 或产品标志的一部分。
- 不要在装饰素材里生成 UI 标签、按钮、输入框、卡片标题或重复页面文案。
- 深色 Logo 和字标优先使用白底。
- 彩色插画和发光物体优先使用绿幕。
- 生成尺寸要大于最终展示尺寸，再裁剪/缩小。

## 干净卡片图标

```text
Based on the reference crop, recreate only the single icon symbol as a standalone web asset.
No card background, no text, no labels, no shadow, no border, no surrounding UI.
Use a simple centered vector-like symbol with the same theme, stroke weight, and color.
Pure white background if the icon is dark/blue; use #00ff00 chroma-key only for colorful glowing icons.
Leave generous padding.
```

普通线性图标优先用 SVG 或图标库，不要用这个 prompt。

## 装饰性 3D/卡片图标

```text
Based on the reference crop, recreate only this single decorative icon as a standalone web asset.
Preserve the color theme, dimensional/glass material, glow, and symbol silhouette.
No card background, no label text, no surrounding UI, no shadow rectangle.
Prefer transparent background; otherwise use a flat #00ff00 chroma-key background that does not appear in the icon.
Generate larger than final display size for downscaling.
```
