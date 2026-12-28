"""Build local copies of both Flight 16 places from their editable Luau mirror.

Standard Python 3.10+. Preserve unmodified XML bytes, object IDs, assets and
script settings. No network, Studio plug-in or publishing credentials needed.
"""
import argparse
import csv
import hashlib
import html
import os
from pathlib import Path
import re
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
RB = OUTPUTS / "Roblox"
SUFFIX = {"LocalScript": ".client", "Script": ".server", "ModuleScript": ""}
# Matches only the inline source fields used by the two distributed XML places.
FIELDS = re.compile(rb'<ProtectedString name="Source">(.*?)</ProtectedString>', re.S)


def expect(condition, message):
    if not condition:
        raise SystemExit(message)


def read_blob(path):
    b = path.read_bytes()
    expect(not b.startswith(b"version https://git-lfs.github.com/spec/"),
           f"{path} is a Git LFS pointer. Run git lfs pull from the repository.")
    return b


def index(data):
    """Derive names from XML and cross-check field order before touching any bytes."""
    doc = ET.fromstring(data)
    fields = list(FIELDS.finditer(data))
    scripts = {}
    for item in doc.iter("Item"):
        kind = item.get("class")
        if kind not in SUFFIX:
            continue
        name = item.findtext("Properties/string[@name='Name']")
        key = name + SUFFIX[kind] + ".luau"
        expect(key not in scripts, f"Ambiguous script name {key}")
        text = item.findtext("Properties/ProtectedString[@name='Source']")
        expect(text is not None and len(fields) > len(scripts), f"Missing inline source for {key}")
        f = fields[len(scripts)]
        raw = ET.fromstring(f[0]).text or ""
        expect(raw == text, f"Unexpected element order for {key}")
        scripts[key] = (text, f.span(1))
    expect(len(scripts) == len(fields) and len(scripts) > 0, "Unexpected source count")
    return scripts


def sync(data, sources):
    scripts = index(data)
    expect(sources.keys() == scripts.keys(),
           "Source file set differs from the place. Check " + ", ".join(sorted(sources.keys() ^ scripts.keys())))
    chunks, changed, start = [], [], 0
    for key, (old, (first, last)) in scripts.items():
        if sources[key] != old:
            chunks.extend([data[start:first], html.escape(sources[key], quote=False).encode("utf-8")])
            changed.append(key)
            start = last
    chunks.append(data[start:])
    result = b"".join(chunks)
    if changed:
        expect({k: v[0] for k, v in index(result).items()} == sources, "Source round trip failed")
    return result, changed


def manifest():
    with (OUTPUTS / "File_index.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            path = (OUTPUTS / row["Relative file"]).resolve()
            expect(path.is_relative_to(OUTPUTS.resolve()), "Invalid manifest entry")
            yield path, row


def verify():
    files = list(manifest())
    declared = {path for path, _ in files}
    expect(files and len(declared) == len(files), "Empty index or duplicate paths in File_index.csv")
    local = {f.resolve() for f in OUTPUTS.rglob("*") if f.is_file()
             and f.name not in {"File_index.csv", ".DS_Store", "Thumbs.db", "desktop.ini"}
             and f.suffix != ".lock" and not re.search(r"\.blend\d+$", f.name)}
    missing = local - declared
    expect(not missing, "Unindexed release files: " + ", ".join(sorted(str(f) for f in missing)[:5]))
    for path, row in files:
        expect(path.is_file(), f"Missing {path}")
        expect(path.stat().st_size == int(row["Bytes"]), f"Wrong size for {path}. Check git lfs pull.")
        d = hashlib.sha256()
        with path.open("rb") as fp:
            for buf in iter(lambda: fp.read(2**20), b""):
                d.update(buf)
        expect(d.hexdigest() == row["SHA-256"], f"Changed file {path}")
    print(f"Verified {len(files)} release files against outputs/File_index.csv")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "build", "verify"))
    parser.add_argument("--source", default=RB / "Source", type=Path)
    parser.add_argument("--out", default=ROOT / "Build", type=Path)
    args = parser.parse_args()
    if args.action == "verify":
        verify()
        return
    src = {f.name: f.read_text(encoding="utf-8-sig") for f in args.source.glob("*.luau")}
    expect(bool(src), f"No Luau files in {args.source}")
    names = ["Flight16.rbxlx", "Flight16_Portable.rbxlx"]
    if args.action == "build":
        args.out.mkdir(exist_ok=True, parents=True)
        for name in names:
            dst = args.out / name
            if dst.exists() or Path(str(dst) + ".lock").exists():
                raise SystemExit(f"{dst} already exists or is open. Pick a fresh --out folder.")
    results = {}
    for name in names:
        original = read_blob(RB / name)
        data, changed = sync(original, src)
        print(f"{name}  {len(src)} scripts  {len(changed)} edits", *changed)
        if args.action == "check":
            expect(original == data, "Scripts differ. Use build to test edits in a new copy.")
        else:
            results[name] = data
    for name, data in results.items():
        with (args.out / name).open("xb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        expect((args.out / name).read_bytes() == data, "Write failed")
        print("Built", args.out / name)


if __name__ == "__main__":
    main()
