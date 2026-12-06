"""Identify or reproduce the verified Neat Reader 9.0.11 theme archives."""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys


HASHES = {
    "original": "2623507c81a899e9222870b72f7015f32e17a31ed4ee33c2eda90aa3cce727f6",
    "body-only": "0214aafe22b9ff6707b83f3b128b9b05feeaf16e2f1c8761dc7d5a736e56f42b",
    "enhanced": "fc806807dd5f2b3e409c9478507175fbdb98e03b50cda46a27387a3363171de7",
}
STATES = tuple(HASHES)
CHUNK = "build-app/static/js/9.4d1b8e19.chunk.js"
STYLE = "build-app/static/css/9.e177081d.chunk.css"
BODY = {
    CHUNK: (
        (b'u="#f4ecd8",d="#f2e8ce",f="#5B4636"', b'u="#F5F0E6",d="#f2e8ce",f="#5B4636"'),
    ),
    "build-app/desk.bundle.js": (
        (b'u="#F4ECD8",h="#5B4636",f="#1976d2"', b'u="#F5F0E6",h="#333333",f="#1976d2"'),
        (b'u="#F4ECD8",h="#5B4636",d="#1976d2"', b'u="#F5F0E6",h="#333333",d="#1976d2"'),
    ),
    STYLE: (
        (
            b'.color-2{background:#f9f4e9;border-color:#bbb6ab}',
            b'.color-2{background:#F5F0E6;border-color:#bbb6ab}',
        ),
    ),
}
CATALOG_PANEL = '.book-catalog-panel[data-color-theme="2"]'
CATALOG_CSS = f"""
{CATALOG_PANEL} .catalog-top {{ border-bottom-color: #DDD4C5 !important; }}
{CATALOG_PANEL} .catalog-title,
{CATALOG_PANEL} .book-catalog .toc-item .text {{ color: #333333; }}
{CATALOG_PANEL} .book-catalog .toc-item .text:hover {{ background-color: #EBE3D7; opacity: 1; }}
{CATALOG_PANEL} .book-catalog .toc-item .text.active {{ color: #1767A6 !important; }}
{CATALOG_PANEL} .book-catalog .toc-item .percent,
{CATALOG_PANEL} .book-catalog .toc-item .toc-item-percent {{ color: #665E54; }}
{CATALOG_PANEL} .catalog-body::-webkit-scrollbar-thumb {{ outline-color: #F5F0E6; }}
""".encode("ascii")
CATALOG = {
    CHUNK: (
        (b'u="#F5F0E6",d="#f2e8ce",f="#5B4636",m="#dad7d7"', b'u="#F5F0E6",d="#F5F0E6",f="#333333",m="#dad7d7"'),
        (
            b'p()(".book-catalog-panel").css({backgroundColor:o,color:a}).find(".text").css({color:a})',
            b'p()(".book-catalog-panel").attr("data-color-theme",window.userSetting.colorTheme)'
            b'.css({backgroundColor:o,color:a}).find(".text").css({color:a})',
        ),
    ),
    STYLE: ((b"", CATALOG_CSS),),
}


def digest(content):
    return hashlib.sha256(content).hexdigest()


def archive_state(content_hash):
    return next((state for state, known_hash in HASHES.items() if known_hash == content_hash), "unsupported")


def packed_entries(index, parent=""):
    for name, entry in index["files"].items():
        path = parent + name
        if "files" in entry:
            yield from packed_entries(entry, path + "/")
        elif "offset" in entry:
            yield path, entry


def encode_header(index):
    encoded = json.dumps(index, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    padded_size = (len(encoded) + 3) & ~3
    prefix = struct.pack("<4I", 4, 8 + padded_size, 4 + padded_size, len(encoded))
    return prefix + encoded + b"\0" * (padded_size - len(encoded))


def edit_file(path, content, edits, forward):
    for before, after in edits:
        if not forward:
            before, after = after, before
        if not before:
            if after in content:
                raise ValueError(f"{path}: stylesheet is already present.")
            content += after
        elif content.count(before) == 1:
            content = content.replace(before, after, 1)
        else:
            raise ValueError(f"{path}: expected one matching resource section.")
    return content


def rewrite_archive(source, edits, forward):
    _, header_size, _, json_size = struct.unpack_from("<4I", source)
    payload_start = 8 + header_size
    index = json.loads(source[16:16 + json_size])
    if encode_header(index) != source[:payload_start]:
        raise ValueError("The ASAR header did not round-trip.")

    original_payload = memoryview(source)[payload_start:]
    payload = bytearray()
    entries = sorted(
        packed_entries(index),
        key=lambda item: (int(item[1]["offset"]), item[1]["size"] != 0),
    )
    cursor = 0
    modified = set()
    for path, entry in entries:
        start = int(entry["offset"])
        end = start + entry["size"]
        if not cursor <= start <= end <= len(original_payload):
            raise ValueError(f"{path}: invalid archive range.")
        payload.extend(original_payload[cursor:start])
        entry["offset"] = str(len(payload))
        content = original_payload[start:end]
        if path in edits:
            integrity = entry["integrity"]
            old_hash = digest(content)
            if integrity["algorithm"] != "SHA256" or integrity["hash"] != old_hash or integrity["blocks"] != [old_hash]:
                raise ValueError(f"{path}: unexpected integrity record.")
            content = edit_file(path, bytes(content), edits[path], forward)
            if len(content) > integrity["blockSize"]:
                raise ValueError(f"{path}: updated resource exceeds the original block size.")
            new_hash = digest(content)
            integrity["hash"] = new_hash
            integrity["blocks"] = [new_hash]
            entry["size"] = len(content)
            modified.add(path)
        payload.extend(content)
        cursor = end
    payload.extend(original_payload[cursor:])
    if modified != edits.keys():
        raise ValueError("A target resource is missing from the archive.")
    return encode_header(index) + payload


def switch_state(content, origin, target):
    if origin not in HASHES:
        raise ValueError("Unsupported app.asar. Verify the Neat Reader version and resource layout.")
    position = STATES.index(origin)
    destination = STATES.index(target)
    steps = (BODY, CATALOG)
    while position != destination:
        forward = position < destination
        next_position = position + (1 if forward else -1)
        content = rewrite_archive(content, steps[min(position, next_position)], forward)
        if digest(content) != HASHES[STATES[next_position]]:
            raise ValueError("The resulting archive did not match the verified SHA-256.")
        position = next_position
    return content


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    status = commands.add_parser("status", help="Identify an app.asar without changing it.")
    status.add_argument("source", type=Path)
    stage = commands.add_parser("stage", help="Write a verified app.asar to a new file.")
    stage.add_argument("source", type=Path)
    stage.add_argument("output", type=Path)
    stage.add_argument("--target", choices=("enhanced", "original"), default="enhanced")
    args = parser.parse_args()

    try:
        content = args.source.read_bytes()
        source_hash = digest(content)
        state = archive_state(source_hash)
        if args.command == "status":
            print(json.dumps({"state": state, "sha256": source_hash}))
            return 0
        result = switch_state(content, state, args.target)
        with args.output.open("xb") as output:
            output.write(result)
        print(json.dumps({"state": args.target, "sha256": HASHES[args.target], "source_sha256": source_hash}))
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
