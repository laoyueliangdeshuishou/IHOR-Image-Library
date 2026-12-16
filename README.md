# IHOR Image Library

Shared public image asset library for IHOR projects.

仓库地址： https://github.com/laoyueliangdeshuishou/IHOR-Image-Library

## 素材索引

- [自动生成的素材总索引](ASSET_INDEX.md)
- [机器可读素材清单](assets.json)
- 自动索引脚本：`scripts/build_asset_index.py`
- GitHub Actions 工作流：`.github/workflows/asset-index.yml`

将图片上传到七个分类目录并推送到 `main` 后，工作流会自动扫描支持的图片格式，提取尺寸、格式、文件大小和 SHA-256，并更新 `ASSET_INDEX.md` 与 `assets.json`。也可在 GitHub Actions 页面手动运行 `Update image asset index`。

## 目录结构

| 目录 | 用途 |
| --- | --- |
| `AppIcon/` | iOS App 图标源文件与导出图 |
| `Backgrounds/` | 页面、卡片和播放器背景 |
| `Covers/` | 专辑封面、内容封面 |
| `Logos/` | IHOR 品牌及项目 Logo |
| `Avatars/` | 头像、人物或默认头像素材 |
| `UI/` | 按钮、装饰、空状态等界面素材 |
| `RP/` | 参考图片、视觉风格参考、设计灵感素材 |

每个目录中的 `.gitkeep` 仅用于保留空目录；有实际图片后可保留或删除。

## 命名规范

- 统一使用英文小写字母、数字和连字符 `-`；不要使用空格、中文或表情符号。
- 推荐格式：`项目-用途-主题-尺寸或比例-版本.扩展名`。
- 示例：`ihor-music-player-background-16x9-v1.webp`、`ihor-main-app-icon-1024.png`。
- 同一素材的不同尺寸应在文件名中标明尺寸；不同版本使用 `v1`、`v2`。
- 扩展名必须与真实文件格式一致；不要只改扩展名伪装格式。
- 文件名一经被 App 引用，尽量不要随意改名或移动路径，避免线上链接失效。

## 图片格式建议

- 照片、背景和封面：优先 WebP；需要广泛兼容或作为系统资源时可使用 PNG/JPEG。
- 透明 Logo、图标和 UI 元素：优先 PNG；矢量源文件可保留 SVG。
- iOS App 图标：保留高质量 PNG 源图；SVG 可作为设计源文件，但不能直接当作 iOS AppIcon 图片资源使用。
- 避免上传无必要的超大原图；按实际显示尺寸导出，并保留清晰的源文件。

## GitHub Raw 直链

本仓库为 Public，图片可通过 GitHub Raw 域名直接访问：

```text
https://raw.githubusercontent.com/laoyueliangdeshuishou/IHOR-Image-Library/main/目录/文件名
```

示例（以下为路径示范，需在对应文件实际上传后才能访问）：

```text
https://raw.githubusercontent.com/laoyueliangdeshuishou/IHOR-Image-Library/main/Backgrounds/ihor-music-player-background-16x9-v1.webp
```

注意：
- Raw 链接必须使用仓库中的真实路径，目录名和文件名区分大小写。
- 只有文件上传到 `main` 分支后，直链才可用。
- 在 Swift / SwiftUI 中可将 Raw URL 交给 `URL`、`AsyncImage` 或图片下载逻辑；生产环境建议加入缓存、占位图和失败回退。
- 不要把私密内容、密钥、用户数据或任何不应公开的文件放进此 Public 仓库。
- GitHub Raw 适合公开静态素材分发，不应视为带 SLA 的专业 CDN；高频或大流量场景应考虑 CDN 缓存。

## 在 iOS 项目中使用

SwiftUI 示例：

```swift
AsyncImage(url: URL(string: "https://raw.githubusercontent.com/laoyueliangdeshuishou/IHOR-Image-Library/main/Backgrounds/example.webp")) { image in
    image.resizable().scaledToFill()
} placeholder: {
    ProgressView()
}
```

请将示例文件名替换为仓库中真实存在的素材路径。对于关键 UI 图片，建议下载并随 App 打包，避免网络不可用时缺图。

## 维护规则

1. 上传前确认素材版权、授权和公开范围。
2. 新增素材放入最匹配的分类目录。
3. 不覆盖已有素材来发布新版本；优先新增带版本号的文件。
4. 更新本 README 中的示例或目录说明时，确保与仓库实际内容一致。
