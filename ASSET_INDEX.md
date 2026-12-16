# IHOR-Image-Library 素材索引

本文件是素材库的人工可读总目录。当前仓库已建立分类目录，**尚未登记实际图片素材**；新增图片后按本规范补充条目。

## 分类入口

| 分类 | 目录 | 适用内容 |
|---|---|---|
| 应用图标 | [AppIcon](AppIcon/) | App 图标、图标源文件及导出版本 |
| 背景图 | [Backgrounds](Backgrounds/) | 页面、卡片、播放器背景 |
| 封面 | [Covers](Covers/) | 专辑、文章及内容封面 |
| Logo | [Logos](Logos/) | IHOR 品牌和各项目标识 |
| 头像 | [Avatars](Avatars/) | 用户头像、默认头像 |
| UI 素材 | [UI](UI/) | 按钮、装饰、空状态、界面插图 |

## 素材登记模板

每张正式发布的图片建议记录以下信息：

| 字段 | 说明 | 示例 |
|---|---|---|
| ID | 稳定且唯一的素材编号 | `ihor-music-player-bg-001` |
| 文件名 | 仓库中的真实文件名 | `ihor-music-player-background-v1.webp` |
| 分类 | 对应目录 | `Backgrounds` |
| 项目 | 适用项目；通用素材写 `Shared` | `IHOR-MUSIC` |
| 尺寸 | 图片像素宽 × 高 | `1920x1080` |
| 格式 | 实际文件格式 | `WebP` |
| 用途 | 简短描述 | 播放器主背景 |
| Raw URL | 可直接访问的完整地址 | 见下方格式 |
| 版本 | 素材版本 | `v1` |
| 状态 | `active`、`deprecated` 或 `draft` | `active` |

## Raw URL 生成规则

```text
https://raw.githubusercontent.com/laoyueliangdeshuishou/IHOR-Image-Library/main/目录/文件名
```

例如，文件实际存放在 `Backgrounds/example.webp` 时，地址为：

```text
https://raw.githubusercontent.com/laoyueliangdeshuishou/IHOR-Image-Library/main/Backgrounds/example.webp
```

示例仅说明拼接规则，不代表该示例图片已经存在。上传文件后再把真实 URL 登记进索引。

## 更新流程

1. 将图片上传到正确分类目录。
2. 按 README 命名规范命名，确认扩展名与真实格式一致。
3. 检查图片能否通过 Raw URL 公开访问。
4. 在本文件新增一条素材记录。
5. 在根目录 `assets.json` 中新增对应对象，供未来脚本或 App 工具读取。
6. 如替换素材，优先发布新版本并更新引用；不要直接覆盖正在被 App 使用的旧文件。
7. 删除或停止使用的素材，将状态改为 `deprecated`，不要悄悄移除仍被项目引用的文件。

## 当前素材清单

目前尚未上传正式图片，因此此处暂时没有素材条目。六个分类目录均已建立。
