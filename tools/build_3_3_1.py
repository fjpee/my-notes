#!/usr/bin/env python3
"""Build the 3.3.1 resources.neu release with the Top bar desktop-controls fix."""
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "resources.neu"
MANIFEST = ROOT / "update.json"
VERSION = "3.3.1"

OLD_RULE = (
    b".app.struct-stacked .side .nav,.app.struct-stacked .side .sec,"
    b".app.struct-stacked .side .foot{display:none}"
)
NEW_RULES = (
    b"/* Keep desktop utilities reachable in the Top bar layout. The updater and App Hub "
    b"live in .foot; hiding the whole footer made both controls disappear. */\n"
    b".app.struct-stacked .side .nav,.app.struct-stacked .side .sec{display:none}\n"
    b".app.struct-stacked .side .foot{display:flex;flex-direction:row;flex-wrap:wrap;"
    b"align-items:center;gap:6px;margin:0 0 0 auto}"
)

def unpack_archive(data: bytes):
    if len(data) < 16 or struct.unpack_from("<I", data, 0)[0] != 4:
        raise ValueError("resources.neu is not the expected Neutralino ASAR archive")
    outer_len, header_len, json_len = struct.unpack_from("<III", data, 4)
    if outer_len != header_len + 4 or header_len != json_len + 4:
        raise ValueError("Invalid resources.neu header lengths")
    header_end = 16 + json_len
    if header_end > len(data):
        raise ValueError("Truncated resources.neu header")
    metadata = json.loads(data[16:header_end].decode("utf-8"))
    files = []
    def walk(entries, prefix=""):
        for name, entry in entries.items():
            path = f"{prefix}/{name}" if prefix else name
            if "files" in entry:
                walk(entry["files"], path)
            else:
                offset, size = int(entry["offset"]), int(entry["size"])
                content = data[header_end + offset:header_end + offset + size]
                if len(content) != size:
                    raise ValueError(f"Truncated archive entry: {path}")
                files.append((path, entry, content))
    walk(metadata["files"])
    return metadata, files

def rebuild(metadata, files, replacements):
    payload = bytearray()
    for path, entry, original in files:
        content = replacements.get(path, original)
        entry["size"] = len(content)
        entry["offset"] = str(len(payload))
        block_size = int(entry.get("integrity", {}).get("blockSize", 4194304))
        digest = hashlib.sha256(content).hexdigest()
        blocks = [
            hashlib.sha256(content[i:i + block_size]).hexdigest()
            for i in range(0, len(content), block_size)
        ] or [digest]
        entry["integrity"] = {
            "algorithm": "SHA256",
            "hash": digest,
            "blockSize": block_size,
            "blocks": blocks,
        }
        payload.extend(content)
    header = json.dumps(metadata, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    header_pickle_len = 4 + len(header)
    outer_payload_len = 4 + header_pickle_len
    prefix = struct.pack("<IIII", 4, outer_payload_len, header_pickle_len, len(header))
    return prefix + header + payload

def main():
    original = ARCHIVE.read_bytes()
    metadata, files = unpack_archive(original)
    by_path = {path: content for path, _, content in files}
    required = {"neutralino.config.json", "resources/index.html"}
    if not required.issubset(by_path):
        raise ValueError("resources.neu is missing required application files")

    html = by_path["resources/index.html"]
    if OLD_RULE in html:
        patched_html = html.replace(OLD_RULE, NEW_RULES, 1)
    elif NEW_RULES in html:
        patched_html = html
    else:
        raise ValueError("Could not find the expected Top bar CSS rule; refusing to patch an unknown layout")

    config = json.loads(by_path["neutralino.config.json"].decode("utf-8"))
    current_version = str(config.get("version", ""))
    if current_version not in {"3.3.0", VERSION}:
        raise ValueError(f"Expected app version 3.3.0 or {VERSION}, found {current_version!r}")
    config["version"] = VERSION
    config_bytes = json.dumps(config, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if str(manifest.get("version", "")) not in {"3.3.0", VERSION}:
        raise ValueError(f"Expected update.json version 3.3.0 or {VERSION}, found {manifest.get('version')!r}")
    notes = str(manifest.get("notes", manifest.get("changelog", ""))).strip()
    release_note = "• Top bar: restored desktop utilities, including App Hub, update and backup controls"
    if release_note not in notes:
        notes = (notes + "\n" if notes else "") + release_note
    manifest["version"] = VERSION
    manifest["notes"] = notes
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rebuilt = rebuild(
        metadata,
        files,
        {
            "resources/index.html": patched_html,
            "neutralino.config.json": config_bytes,
        },
    )
    # Parse the result again and verify entry hashes, app version and patched CSS.
    check_meta, check_files = unpack_archive(rebuilt)
    checked = {path: content for path, _, content in check_files}
    if NEW_RULES not in checked["resources/index.html"]:
        raise ValueError("Top bar CSS fix did not survive archive rebuild")
    if json.loads(checked["neutralino.config.json"].decode("utf-8"))["version"] != VERSION:
        raise ValueError("Embedded application version did not update")
    for path, entry, content in check_files:
        if hashlib.sha256(content).hexdigest() != entry["integrity"]["hash"]:
            raise ValueError(f"Integrity verification failed for {path}")
    ARCHIVE.write_bytes(rebuilt)
    print(f"Built {ARCHIVE.name}: {len(original)} -> {len(rebuilt)} bytes")
    print(f"Embedded app version: {VERSION}")
    print(f"Update manifest version: {manifest['version']}")
    print("Verified archive entries:", ", ".join(path for path, _, _ in check_files))

if __name__ == "__main__":
    main()
