# IHOR Image Library

Shared public image asset library for IHOR projects.

仓库地址：https://github.com/laoyueliangdeshuishou/IHOR-Image-Library

## 素材索引
- [自动生成的素材总索引](ASSET_INDEX.md)
- [机器可读素材清单](assets.json)
- 自动索引脚本：`scripts/build_asset_index.py`
- GitHub Actions：`.github/workflows/asset-index.yml`
- [所有 IHOR 项目的构建时素材接入规范](INTEGRATION.md)
- 构建下载器：`scripts/fetch_ihor_assets.py`

图片上传到七个分类目录并推送到 `main` 后，工作流会自动扫描支持的图片格式，提取尺寸、格式、文件大小和 SHA-256，并更新索引。

## 目录结构
| 目录 | 用途 |
| --- | --- |
| `AppIcon/` | iOS App 图标源文件与导出图 |
| `Backgrounds/` | 页面、卡片和播放器背景 |
| `Covers/` | 专辑封面、内容封面 |
| `Logos/` | IHOR 品牌及项目 Logo |
| `Avatars/` | 头像、人物或默认头像 |
| `UI/` | 按钮、装饰、空状态等界面素材 |
| `RP/` | 参考图片、视觉风格参考、设计灵感素材 |

## 命名规范
- 使用英文小写字母、数字和连字符 `-`，不要使用空格、中文或表情符号。
- 推荐格式：`项目-用途-主题-尺寸或比例-版本.扩展名`。
- 文件名一经被 App 引用，尽量不要随意改名或移动，避免素材 ID 变化。

## 图片格式建议
- 照片、背景和封面：优先 WebP；需要广泛兼容或作为系统资源时可用 PNG/JPEG。
- 透明 Logo、图标和 UI 元素：优先 PNG；SVG 可保留为设计源文件。
- iOS App 图标请使用符合 Xcode 要求的 PNG 源图。

## 构建时接入
关键 UI 图片应在 GitHub Actions 构建时下载并打包，而不是运行时依赖网络。按照 [INTEGRATION.md](INTEGRATION.md) 在项目根目录创建 `ihor-assets.json`，并在原有构建 workflow 的 Xcode build/archive 之前运行下载脚本。下载器会校验 SHA-256，并生成可加入 Xcode Assets Catalog 的 `.imageset`。

## 维护规则
1. 上传前确认素材版权、授权和公开范围；本仓库为 Public。
2. 新增素材放入最匹配的分类目录。
3. 不覆盖已有素材发布新版本；优先新增带版本号的文件。
4. 新素材进入 `assets.json` 后，项目通过素材 ID 引用，不直接复制 Raw URL。
5. RP 仅用于参考，正式素材请放入对应生产分类。
