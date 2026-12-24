#!/usr/bin/env python3
"""Offline, fail-closed repair candidate for the MASTER split archive.

No network calls; optional films must already exist locally and match manifest.
Run checker only with explicit --run-check, after reviewing trust of RUN.py.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile

CHUNK = 1024 * 1024
MAX_MEMBERS = 100_000
MAX_EXPANDED = 50 * 1024**3
HASH = re.compile(r"[0-9a-f]{64}\Z")
RESERVED = re.compile(r"(?i)^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)")

class ValidationError(Exception):
    pass

def require(condition, message):
    if not condition:
        raise ValidationError(message)

def regular_file(path):
    return path.is_file() and not path.is_symlink()

def file_hash(path):
    h = hashlib.sha256()
    count = 0
    with path.open("rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            count += len(block)
            h.update(block)
    return count, h.hexdigest()

def valid_component(name):
    require(bool(name) and name not in (".", ".."), f"unsafe component: {name!r}")
    require(not any(ord(c) < 32 or c in '\\/:<>|?*"\x7f' for c in name),
            f"unsafe component: {name!r}")
    require(not name.endswith((" ", ".")), f"unsafe trailing character: {name!r}")
    require(not RESERVED.match(name), f"Windows reserved component: {name!r}")

def validate_manifest(source):
    mpath = source / "pieces.json"
    require(regular_file(mpath), "missing/nonregular pieces.json")
    require(mpath.stat().st_size <= 4 * 1024**2, "manifest exceeds 4 MiB")
    with mpath.open(encoding="utf-8") as f:
        m = json.load(f)
    require(type(m) is dict and type(m.get("size")) is int and m["size"] > 0,
            "invalid archive size")
    require(isinstance(m.get("zip"), str) and HASH.fullmatch(m["zip"]),
            "invalid whole SHA")
    entries = m.get("pieces")
    require(type(entries) is list and 1 <= len(entries) <= 999,
            "invalid part list")
    nbytes = 0
    for i, e in enumerate(entries, 1):
        require(type(e) is list and len(e) == 3, "malformed part row")
        n, size, digest = e
        require(n == f"MASTER.zip.{i:03d}", f"unexpected part name/order: {n!r}")
        require(type(size) is int and size > 0, f"invalid part size: {n}")
        require(isinstance(digest, str) and HASH.fullmatch(digest),
                f"invalid part SHA: {n}")
        nbytes += size
    require(nbytes == m["size"], "part byte sum differs from archive size")
    films = m.get("films", [])
    require(type(films) is list and len(films) <= 1000, "invalid film list")
    names = set()
    for f in films:
        require(type(f) is dict and isinstance(f.get("name"), str) and
                isinstance(f.get("sha"), str) and HASH.fullmatch(f["sha"]),
                "invalid film row")
        name = f["name"]
        valid_component(name)
        require(name.casefold() not in names, f"duplicate film name: {name!r}")
        names.add(name.casefold())
    return m

def join_parts(source, dest, m):
    total_hash = hashlib.sha256()
    total_bytes = 0
    # No archive produced outside the new temporary stage before verification.
    with dest.open("xb") as out:
        for name, expected_bytes, expected_sha in m["pieces"]:
            p = source / name
            require(regular_file(p), f"missing/nonregular part: {name}")
            require(p.stat().st_size == expected_bytes, f"part size mismatch: {name}")
            part_hash = hashlib.sha256()
            count = 0
            with p.open("rb") as src:
                for block in iter(lambda: src.read(CHUNK), b""):
                    count += len(block)
                    require(count <= expected_bytes, f"part grew while reading: {name}")
                    part_hash.update(block)
                    total_hash.update(block)
                    out.write(block)
            require(count == expected_bytes, f"part size mismatch after read: {name}")
            require(part_hash.hexdigest() == expected_sha, f"part SHA mismatch: {name}")
            total_bytes += count
    require(total_bytes == m["size"], "joined archive size mismatch")
    require(total_hash.hexdigest() == m["zip"], "joined archive SHA mismatch")
    print(f"PARTS VERIFIED: {len(m['pieces'])}/{len(m['pieces'])}; whole {total_bytes}B SHA256 {m['zip']}")

def inspect_archive(z):
    infos = z.infolist()
    require(0 < len(infos) <= MAX_MEMBERS, "archive member count outside limit")
    require(sum(i.file_size for i in infos) <= MAX_EXPANDED,
            "archive declared expansion outside 50 GiB cap")
    prefixes = {}
    kinds = {}
    seen = set()
    for i in infos:
        raw = i.filename
        require(not raw.startswith("/") and "\\" not in raw,
                f"unsafe ZIP path: {raw!r}")
        components = raw.rstrip("/").split("/")
        require(components[0] == "MASTER", f"ZIP path outside MASTER: {raw!r}")
        for component in components:
            valid_component(component)
        typ = stat.S_IFMT(i.external_attr >> 16)
        require(typ in (0, stat.S_IFREG, stat.S_IFDIR),
                f"ZIP symlink or special member: {raw!r}")
        require(not (i.flag_bits & 1), f"encrypted ZIP member: {raw!r}")
        require(not (typ == stat.S_IFDIR and not i.is_dir()),
                f"mismatched directory metadata: {raw!r}")
        path = "/".join(components)
        key = path.casefold()
        require(key not in seen, f"duplicate/case-alias ZIP path: {raw!r}")
        seen.add(key)
        for n in range(1, len(components)+1):
            prefix = "/".join(components[:n])
            k = prefix.casefold()
            require(prefixes.get(k, prefix) == prefix,
                    f"case-colliding ZIP prefix: {raw!r}")
            prefixes[k] = prefix
            kind = "dir" if n < len(components) or i.is_dir() else "file"
            require(kinds.get(k, kind) == kind, f"file/directory collision: {raw!r}")
            kinds[k] = kind
    return infos

def extract_verified(archive, stage):
    with zipfile.ZipFile(archive) as z:
        infos = inspect_archive(z)
        for i in infos:
            target = stage.joinpath(*i.filename.rstrip("/").split("/"))
            if i.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            count = 0
            with z.open(i) as src, target.open("xb") as dst:
                for block in iter(lambda: src.read(CHUNK), b""):
                    count += len(block)
                    require(count <= i.file_size, f"member length overflow: {i.filename}")
                    dst.write(block)
            require(count == i.file_size, f"member length mismatch: {i.filename}")
            # zipfile verified the CRC as the member reached EOF.
        print(f"ARCHIVE VERIFIED: {len(infos)} members; path and CRC checks passed")

def verify_local_films(stage, manifest, films_dir):
    directory = stage / "MASTER" / "Films"
    for entry in manifest.get("films", []):
        name, expected = entry["name"], entry["sha"]
        p = directory / name
        if regular_file(p):
            _, digest = file_hash(p)
            require(digest == expected, f"existing extracted film SHA mismatch: {name}")
            continue
        require(films_dir is not None, f"required local film missing: {name}; no network fetch")
        src = films_dir / name
        require(regular_file(src), f"required local film missing/nonregular: {name}")
        _, digest = file_hash(src)
        require(digest == expected, f"local film SHA mismatch: {name}")
        directory.mkdir(parents=True, exist_ok=True)
        with src.open("rb") as r, p.open("xb") as w:
            shutil.copyfileobj(r, w, CHUNK)
        require(file_hash(p)[1] == expected, f"local film copy SHA mismatch: {name}")
    print(f"LOCAL FILMS VERIFIED: {len(manifest.get('films', []))}; external downloads 0")

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--films-dir", type=Path)
    ap.add_argument("--run-check", action="store_true",
                    help="explicitly authorize running reviewed extracted RUN.py check")
    args = ap.parse_args(argv)
    try:
        source = args.source.resolve(strict=True)
        # Preserve final path identity: resolve parent, not destination symlink.
        output = args.output.parent.resolve(strict=True) / args.output.name
        require(source.is_dir(), "source is not a directory")
        require(not output.exists() and not output.is_symlink(),
                f"output already exists; refusing overwrite: {output}")
        require(args.run_check, "checker not authorized; no output created (use --run-check after review)")
        manifest = validate_manifest(source)
        films_dir = args.films_dir.resolve(strict=True) if args.films_dir else None
        with tempfile.TemporaryDirectory(prefix="master-stage-", dir=output.parent) as stage_name:
            stage = Path(stage_name)
            archive = stage / "MASTER.zip"
            join_parts(source, archive, manifest)
            extract_verified(archive, stage)
            verify_local_films(stage, manifest, films_dir)
            checker = stage / "MASTER" / "RUN.py"
            require(regular_file(checker), "RUN.py checker missing/nonregular")
            # No shell, no substituted checker; launch only from explicit opt-in.
            result = subprocess.run([sys.executable, "RUN.py", "check"],
                                    cwd=checker.parent, check=False)
            if result.returncode != 0:
                print(f"NOT DONE: RUN.py check failed, rc={result.returncode}", file=sys.stderr)
                return result.returncode if 0 < result.returncode < 256 else 1
            print("CHECKER VERIFIED: rc=0")
            # Atomic creation refuses races and never overwrites older destinations.
            output.mkdir(exist_ok=False)
            os.rename(archive, output / "MASTER.zip")
            os.rename(stage / "MASTER", output / "MASTER")
            receipt = {
                "archive_bytes": manifest["size"], "archive_sha256": manifest["zip"],
                "parts_verified": len(manifest["pieces"]), "films_verified": len(manifest.get("films", [])),
                "checker_rc": result.returncode, "network_downloads": 0,
            }
            with (output / "assembly_receipt.json").open("x", encoding="utf-8") as f:
                json.dump(receipt, f, indent=2)
                f.write("\n")
        print("ASSEMBLY VERIFIED:", output)
        return 0
    except (ValidationError, OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as e:
        print("NOT DONE:", str(e), file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
