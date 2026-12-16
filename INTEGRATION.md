# IHOR 项目公共图片素材接入

所有 IHOR 项目统一从 [IHOR-Image-Library](https://github.com/laoyueliangdeshuishou/IHOR-Image-Library) 获取图片。项目在 GitHub Actions 构建期间下载所需图片、校验 SHA-256，然后随 App 一起打包；运行时不依赖图片库网络连接。

## 1. 声明需要的素材

在项目根目录创建 `ihor-assets.json`：

```json
{
  "schema_version": 1,
  "assets": [
    { "id": "logos-ihor-music-logo-png", "asset_name": "IHORMusicLogo" },
    { "id": "backgrounds-ihor-music-player-v1-webp", "asset_name": "IHORMusicPlayerBackground" }
  ]
}
```

素材 ID 必须来自素材库的 `assets.json`。查看 [ASSET_INDEX.md](ASSET_INDEX.md) 或 [assets.json](assets.json)。

- `asset_name`：生成 Xcode 标准 `Name.imageset`，输出到项目已有的 `.xcassets`。
- `destination`：按相对路径下载原始文件，例如 `Resources/brand-logo.png`。每项二选一。
- `RP` 是设计参考目录，默认禁止打包。只有明确测试用途时，才在配置顶层设置 `"allow_reference_assets": true`。

## 2. 加入 GitHub Actions

在项目 workflow 的 Xcode build/archive 之前加入以下步骤。把输出目录替换成项目中已纳入 Xcode target 的资源目录：

```yaml
- name: Fetch IHOR shared image assets
  run: |
    curl -fsSL https://raw.githubusercontent.com/laoyueliangdeshuishou/IHOR-Image-Library/abb7d5b7e02a2438b061c1aefbbddba06d49d48f/scripts/fetch_ihor_assets.py -o /tmp/fetch_ihor_assets.py
    python3 /tmp/fetch_ihor_assets.py --config ihor-assets.json --output-dir YourApp/Assets.xcassets
```

脚本固定到素材库提交 SHA，保证构建可复现。更新工具时，再主动升级 SHA。若使用普通文件资源，配置条目用 `destination` 并输出到项目资源目录。

## 3. Swift 使用

若生成在工程已引用的 `.xcassets` 中，直接使用：

```swift
Image("IHORMusicLogo").resizable().scaledToFit()
```

图片已随 App 打包，不需要运行时访问 GitHub。

## 4. 安全与规则

- 索引和图片通过 HTTPS 下载；只接受 raw.githubusercontent.com 图片地址。
- 每张图片必须通过索引中的 SHA-256 校验；失败即终止构建。
- 素材 ID 不存在、已停用、路径不安全或格式不支持时，构建失败。
- 输出目录会生成 `.ihor-assets-manifest.json`，记录素材 ID、源路径、校验值和输出位置。
- 下载器不会写回素材库或自动修改项目源代码。
- 不要随意改名或移动已被项目引用的图片；新增版本优先新增文件和 ID。
- 此下载器只处理图片，不处理 MOV 视频。

## 5. iOS 工程注意事项

`asset_name` 会生成标准 Xcode `.imageset`。请确保输出目录是项目构建时实际纳入 target 的 `.xcassets`。若工程使用显式文件引用，需检查工程文件是否引用该资源目录；若使用 Xcode 文件夹同步组，确认其包含生成目录。
