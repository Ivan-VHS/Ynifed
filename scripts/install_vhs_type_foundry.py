#!/usr/bin/env python3
"""Install the centrally published VHS Type Foundry 150 package."""
from __future__ import annotations
import argparse, io, json, sys, urllib.error, urllib.request, zipfile
from pathlib import Path, PurePosixPath
URL="https://raw.githubusercontent.com/Ivan-VHS/DAK/main/assets/type-foundry/VHS-Type-Foundry-150.zip"
def safe_path(root: Path, name: str) -> Path:
    item=PurePosixPath(name)
    if item.is_absolute() or ".." in item.parts: raise ValueError(f"Unsafe path: {name}")
    target=(root/Path(*item.parts)).resolve()
    if root.resolve() not in target.parents and target!=root.resolve(): raise ValueError(f"Path escapes destination: {name}")
    return target
def main() -> int:
    parser=argparse.ArgumentParser(description="Install VHS Type Foundry 150")
    parser.add_argument("--destination",type=Path,default=Path("assets/type-foundry"))
    args=parser.parse_args()
    try:
        req=urllib.request.Request(URL,headers={"User-Agent":"VHS-Type-Foundry-Installer/1.0"})
        with urllib.request.urlopen(req,timeout=90) as response: payload=response.read()
    except (urllib.error.URLError,TimeoutError) as exc:
        print(f"DAK font package not available: {exc}. Merge DAK PR #563 and rerun after the workflow succeeds.",file=sys.stderr); return 2
    try:
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            names=archive.namelist()
            manifest=next((n for n in names if PurePosixPath(n).name=="catalog.json"),None)
            if not manifest: raise ValueError("catalog.json is missing")
            catalog=json.loads(archive.read(manifest).decode("utf-8"))
            ttf=sum(n.lower().endswith(".ttf") for n in names)
            woff=sum(n.lower().endswith(".woff2") for n in names)
            if len(catalog)!=150 or ttf!=150 or woff!=150: raise ValueError(f"Expected 150/150/150; got {len(catalog)}/{ttf}/{woff}")
            root=args.destination; root.mkdir(parents=True,exist_ok=True)
            for name in names:
                output=safe_path(root,name)
                if name.endswith("/"): output.mkdir(parents=True,exist_ok=True)
                else: output.parent.mkdir(parents=True,exist_ok=True); output.write_bytes(archive.read(name))
    except (zipfile.BadZipFile,UnicodeDecodeError,json.JSONDecodeError,ValueError) as exc:
        print(f"Archive validation failed: {exc}",file=sys.stderr); return 3
    print(f"Installed 150 families to {args.destination}"); return 0
if __name__=="__main__": raise SystemExit(main())
