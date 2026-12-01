#!/usr/bin/env python3
"""Prepare an All Legend upload directory for Steam Workshop."""

import argparse
import json
from pathlib import Path
import re
import shutil
import struct
import zlib

from all_legend import APP_ID, BUILD_ID, DEFAULT_GAME


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "dist" / "workshop"
CONTENT = OUTPUT / "content"
MANIFEST = OUTPUT / "workshop.vdf"
PREVIEW = ROOT / "workshop-preview.png"
PUBLIC = "0"
MOD_NAME = "All Legend"
TITLE = "All Legend | 全武器传奇"
DESCRIPTION = (
    "订阅后，在游戏的玩法选项中启用 Mod 界面。进入自定义模式，在高级选项中勾选"
    "「所有武器和技能都是传奇」，开始新局时启用 All Legend。起始铁剑、弓和木盾也会获得 L 品质。 "
    "Enable the mod interface in Gameplay options. In Custom Mode, enable "
    "All weapons and skills are legendary under Advanced Options, then select All Legend when starting a new run. "
    f"Verified with macOS Steam build {BUILD_ID}."
)


def vdf_value(value):
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def read_affix_sheet(game_dir):
    """Read the game's CastleDB without unpacking its other assets."""
    with (game_dir / "res.pak").open("rb") as archive:
        magic, header_size, _ = struct.unpack("<4sII", archive.read(12))
        if magic not in (b"PAK\x00", b"PAK\x01"):
            raise ValueError("Unrecognized Dead Cells res.pak format.")
        directory = archive.read(header_size - 12)
        entry = b"\x08data.cdb\x00"
        if directory.count(entry) != 1 or not directory.endswith(b"DATA"):
            raise ValueError("Could not locate data.cdb in the game archive.")
        offset, length, checksum = struct.unpack_from(
            "<III", directory, directory.index(entry) + len(entry)
        )
        archive.seek(header_size + offset)
        data = archive.read(length)
        if zlib.adler32(data) != checksum:
            raise ValueError("The game database checksum did not match.")

    return next(sheet for sheet in json.loads(data)["sheets"] if sheet["name"] == "affix")


def make_native_pak(game_dir):
    """Allow the three basic starter weapons to use the built-in legendary rule."""
    sheet = read_affix_sheet(game_dir)
    legendary = next(row for row in sheet["lines"] if row["id"] == "Legendary").copy()
    legendary["forbiddenTags"] = [
        tag for tag in legendary["forbiddenTags"] if tag.get("tag") != "RustyItem"
    ]
    group = legendary["group"]
    legendary["__separator_group_ID"] = group
    legendary["__separator_group_Name"] = sheet["props"]["separatorTitles"][group]
    legendary["__original_Index"] = legendary["index"]
    row = json.dumps(legendary, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    # The native mod archive has one CastleDB row under data.cdb_/affix.
    directory = b"\x00\x01" + struct.pack("<I", 1)
    for name in (b"data.cdb_", b"affix"):
        directory += bytes([len(name)]) + name + b"\x01" + struct.pack("<I", 1)
    filename = b"Legendary.json"
    directory += bytes([len(filename)]) + filename + b"\x00"
    directory += struct.pack("<III", 0, len(row), zlib.adler32(row))
    header = b"PAK\x00" + struct.pack("<II", 16 + len(directory), len(row))
    return header + directory + b"DATA" + row


def build(game_dir=DEFAULT_GAME):
    if not PREVIEW.is_file():
        raise FileNotFoundError(PREVIEW)

    published_id = "0"
    if MANIFEST.exists():
        match = re.search(r'"publishedfileid"\s+"(\d+)"', MANIFEST.read_text(encoding="utf-8"))
        if match:
            published_id = match.group(1)

    pak = make_native_pak(game_dir)
    CONTENT.mkdir(parents=True, exist_ok=True)
    included = {"all_legend.py", "README.md", "res.pak", "settings.json"}
    unexpected = {entry.name for entry in CONTENT.iterdir()} - included
    if unexpected:
        raise ValueError(f"Move these extra files out of the upload directory: {', '.join(sorted(unexpected))}")
    for name in ("all_legend.py", "README.md"):
        shutil.copyfile(ROOT / name, CONTENT / name)
    (CONTENT / "res.pak").write_bytes(pak)
    settings = {"category": "Gameplay", "name": MOD_NAME, "visibility": "Public"}
    (CONTENT / "settings.json").write_text(json.dumps(settings) + "\n", encoding="utf-8")

    fields = {
        "appid": APP_ID,
        "publishedfileid": published_id,
        "contentfolder": str(CONTENT),
        "previewfile": str(PREVIEW),
        "visibility": PUBLIC,
        "title": TITLE,
        "description": DESCRIPTION,
    }
    lines = [f"\t{vdf_value(key)}\t{vdf_value(value)}" for key, value in fields.items()]
    MANIFEST.write_text('\n'.join(['"workshopitem"', "{", *lines, "}", ""]), encoding="utf-8")
    print(MANIFEST)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build the Steam Workshop package.")
    parser.add_argument("--game-dir", type=Path, default=DEFAULT_GAME)
    build(parser.parse_args().game_dir.expanduser())
