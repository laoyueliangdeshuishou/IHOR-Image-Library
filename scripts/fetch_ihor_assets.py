#!/usr/bin/env python3
"""Download selected IHOR image assets and verify SHA-256 before building."""
import argparse, hashlib, json, os, re, sys, tempfile, urllib.parse, urllib.request
from pathlib import Path, PurePosixPath

INDEX_URL = "https://raw.githubusercontent.com/laoyueliangdeshuishou/IHOR-Image-Library/main/assets.json"

def fail(message):
    raise ValueError(message)

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "IHOR-Asset-Fetcher/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def download(asset, destination):
    url = asset.get("raw_url", "")
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != "raw.githubusercontent.com":
        fail("Untrusted image URL for " + str(asset.get("id")))
    expected = asset.get("sha256", "")
    if not re.fullmatch(r"[0-9a-f]{64}", expected):
        fail("Invalid SHA-256 for " + str(asset.get("id")))
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".ihor-", dir=destination.parent)
    digest = hashlib.sha256()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "IHOR-Asset-Fetcher/1.0"})
        with os.fdopen(fd, "wb") as out, urllib.request.urlopen(req, timeout=60) as response:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk: break
                digest.update(chunk)
                out.write(chunk)
        if digest.hexdigest() != expected:
            fail("SHA-256 mismatch for " + str(asset.get("id")))
        os.replace(temp, destination)
    except Exception:
        try: os.unlink(temp)
        except FileNotFoundError: pass
        raise

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output-dir", default="IHORAssets")
    parser.add_argument("--index-url", default=INDEX_URL)
    args = parser.parse_args()
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    if config.get("schema_version") != 1: fail("Project config schema_version must be 1")
    selections = config.get("assets")
    if not isinstance(selections, list) or not selections: fail("Config assets must be a non-empty array")
    index = fetch_json(args.index_url)
    if index.get("schema_version") != 1: fail("Unsupported IHOR asset index schema")
    available = {a["id"]: a for a in index.get("assets", []) if a.get("status") == "active"}
    root = Path(args.output_dir).resolve()
    seen, manifest = set(), []
    for item in selections:
        asset_id = item.get("id")
        asset = available.get(asset_id)
        if not asset: fail("Unknown or inactive IHOR asset ID: " + str(asset_id))
        if asset.get("format", "").upper() not in {"PNG","JPG","JPEG","WEBP","GIF","SVG"}:
            fail("Unsupported image format: " + str(asset_id))
        if asset.get("category") == "RP" and not config.get("allow_reference_assets", False):
            fail("RP is reference-only; set allow_reference_assets=true only for explicit test use")
        if "asset_name" in item:
            name = item["asset_name"]
            if not re.fullmatch(r"[A-Za-z0-9_-]+", name): fail("Invalid asset_name: " + name)
            ext = Path(asset["filename"]).suffix.lower()
            folder = root / (name + ".imageset")
            filename = name + ext
            dest = folder / filename
            rel = name + ".imageset/" + filename
        elif "destination" in item:
            p = PurePosixPath(item["destination"])
            if p.is_absolute() or any(x in ("", ".", "..") for x in p.parts):
                fail("Unsafe destination: " + str(p))
            dest = root.joinpath(*p.parts)
            if root not in dest.resolve().parents: fail("Destination escapes output directory")
            rel = p.as_posix()
        else:
            fail(str(asset_id) + " needs asset_name or destination")
        if rel in seen: fail("Duplicate destination: " + rel)
        seen.add(rel)
        download(asset, dest)
        if "asset_name" in item:
            contents = {"images":[{"filename":filename,"idiom":"universal"}],"info":{"author":"xcode","version":1}}
            (dest.parent / "Contents.json").write_text(json.dumps(contents,indent=2)+"\n",encoding="utf-8")
        manifest.append({"id":asset_id,"source":asset["path"],"sha256":asset["sha256"],"output":rel})
        print("Downloaded and verified " + str(asset_id) + " -> " + rel)
    root.mkdir(parents=True, exist_ok=True)
    (root / ".ihor-assets-manifest.json").write_text(json.dumps({"schema_version":1,"library":index.get("repository"),"assets":manifest},indent=2)+"\n",encoding="utf-8")
    print("Prepared " + str(len(manifest)) + " IHOR image asset(s).")

if __name__ == "__main__":
    try: main()
    except Exception as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        raise SystemExit(1)
