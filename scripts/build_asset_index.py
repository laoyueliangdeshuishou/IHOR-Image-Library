#!/usr/bin/env python3
"""Build the human-readable and machine-readable IHOR image asset indexes."""

from __future__ import annotations

import hashlib
import json
import mimetypes
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote

from PIL import Image, UnidentifiedImageError

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "laoyueliangdeshuishou/IHOR-Image-Library"
BRANCH = "main"
RAW_BASE = f"https://raw.githubusercontent.com/{REPOSITORY}/{BRANCH}"
CATEGORIES = {
    "AppIcon": "应用图标",
    "Backgrounds": "背景图",
    "Covers": "封面",
    "Logos": "Logo",
    "Avatars": "头像",
    "UI": "UI 素材",
    "RP": "参考图",
}
SUPPORTED = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
IMAGE_EXTENSIONS = SUPPORTED


def slug(value: str) -> str:
    value = re.sub(r"[^a-z0-9-]+", "-", value.lower())
    return re.sub(r"-+", "-", value).strip("-")


def project_for(filename: str) -> str:
    stem = Path(filename).stem.lower()
    if stem.startswith("ihor-"):
        parts = stem.split("-")
        if len(parts) >= 2:
            return f"IHOR-{parts[1].upper()}"
    return "Shared"


def svg_dimensions(path: Path) -> tuple[int | None, int | None]:
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError):
        return None, None

    def number(value: str | None) -> int | None:
        if not value:
            return None
        match = re.match(r"^\s*(\d+(?:\.\d+)?)", value)
        return round(float(match.group(1))) if match else None

    width = number(root.attrib.get("width"))
    height = number(root.attrib.get("height"))
    if not width or not height:
        view_box = root.attrib.get("viewBox", "").replace(",", " ").split()
        if len(view_box) == 4:
            try:
                width = width or round(float(view_box[2]))
                height = height or round(float(view_box[3]))
            except ValueError:
                pass
    return width, height


def inspect_image(path: Path) -> dict:
    relative = path.relative_to(ROOT).as_posix()
    suffix = path.suffix.lower()
    raw_url = f"{RAW_BASE}/{quote(relative, safe='/')}"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    width = height = None

    if suffix == ".svg":
        width, height = svg_dimensions(path)
        image_format = "SVG"
        mime_type = "image/svg+xml"
    else:
        try:
            with Image.open(path) as image:
                width, height = image.size
                image_format = (image.format or suffix.lstrip(".")).upper()
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError(f"Cannot read image metadata: {relative}: {exc}") from exc
        mime_type = Image.MIME.get(image_format, mimetypes.guess_type(path.name)[0])

    category = path.relative_to(ROOT).parts[0]
    asset_slug = slug(path.relative_to(ROOT).as_posix().replace("/", "-"))
    return {
        "id": asset_slug,
        "filename": path.name,
        "path": relative,
        "category": category,
        "category_label": CATEGORIES[category],
        "project": project_for(path.name),
        "format": image_format,
        "mime_type": mime_type,
        "width": width,
        "height": height,
        "size_bytes": path.stat().st_size,
        "sha256": digest,
        "status": "active",
        "raw_url": raw_url,
    }


def build_assets() -> list[dict]:
    assets = []
    for category in CATEGORIES:
        folder = ROOT / category
        for path in sorted(folder.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in IMAGE_EXTENSIONS:
                continue
            if path.name.startswith("."):
                continue
            assets.append(inspect_image(path))

    ids = [asset["id"] for asset in assets]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate asset IDs detected. Give duplicate-named files unique names.")
    return assets


def write_json(assets: list[dict]) -> None:
    document = {
        "schema_version": 1,
        "repository": REPOSITORY,
        "branch": BRANCH,
        "raw_base_url": RAW_BASE,
        "asset_count": len(assets),
        "assets": assets,
    }
    (ROOT / "assets.json").write_text(
        json.dumps(document, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def write_markdown(assets: list[dict]) -> None:
    lines = [
        "# IHOR-Image-Library 素材索引",
        "",
        "此文件由 GitHub Actions 自动生成，请勿手动编辑素材清单部分。",
        "",
        f"当前登记素材：**{len(assets)}** 张。",
        "",
        "## 分类统计",
        "",
        "| 分类 | 目录 | 数量 |",
        "|---|---|---:|",
    ]
    for category, label in CATEGORIES.items():
        count = sum(asset["category"] == category for asset in assets)
        lines.append(f"| {label} | [{category}]({category}/) | {count} |")

    lines.extend([
        "",
        "## 素材清单",
        "",
        "| 素材 ID | 文件 | 项目 | 尺寸 | 格式 | 大小 | 状态 |",
        "|---|---|---|---:|---|---:|---|",
    ])
    if assets:
        for asset in assets:
            dimensions = (
                f'{asset["width"]}×{asset["height"]}'
                if asset["width"] and asset["height"]
                else "未提供"
            )
            filename = asset["filename"].replace("|", "\\|")
            lines.append(
                f'| `{asset["id"]}` | [{filename}]({asset["raw_url"]}) '
                f'| {asset["project"]} | {dimensions} | {asset["format"]} '
                f'| {asset["size_bytes"]:,} B | {asset["status"]} |'
            )
    else:
        lines.append("| 暂无 | 尚未上传正式图片 | — | — | — | — | — |")

    lines.extend([
        "",
        "## 上传与维护",
        "",
        "1. 将图片上传到六个分类目录之一；支持 PNG、JPG/JPEG、WebP、GIF、SVG。",
        "2. 文件名使用英文小写、数字和连字符；同类素材请使用不同文件名。",
        "3. 推送到 `main` 后，GitHub Actions 会自动扫描图片并更新本文件及 `assets.json`。",
        "4. 图片尺寸、格式、文件大小和 SHA-256 由脚本读取；SVG 尺寸优先读取 width/height，其次读取 viewBox。",
        "5. 删除图片后重新运行工作流，索引会同步移除对应条目。",
        "6. 请确认素材具有公开和使用授权；本仓库为 Public。",
        "",
        "## Raw URL 规则",
        "",
        f"`{RAW_BASE}/目录/文件名`",
        "",
        "程序化读取请使用根目录 [assets.json](assets.json)。",
        "",
    ])
    (ROOT / "ASSET_INDEX.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    try:
        assets = build_assets()
        write_json(assets)
        write_markdown(assets)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"Indexed {len(assets)} image asset(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
