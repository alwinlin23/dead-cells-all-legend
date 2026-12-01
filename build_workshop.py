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
DESCRIPTION_MANIFEST = OUTPUT / "description-only.vdf"
PREVIEW = ROOT / "workshop-preview.png"
PUBLIC = "0"
MOD_NAME = "All Legend"
TITLE = "All Legend | 全武器传奇"
GITHUB_URL = "https://github.com/alwinlin23/dead-cells-all-legend"
GAME_UPDATE = "35.9"
WORKSHOP_DESCRIPTION_LIMIT = 8000
GEAR_GROUPS = {"DeployedTrap", "Grenade", "SideKick", "Power", "Melee", "Ranged", "Shield"}
LEGENDARY_WEIGHT = 1 << 30
DESCRIPTION_TEMPLATE = f"""[h2]简体中文[/h2]

一把平时会跳过的武器，掉落时带着传奇标记 L，我就更愿意拿它打一关。这是我做 All Legend 的初衷。

[b]欢迎反馈平衡性。[/b] 如果觉得这个 Mod 让装备太强，欢迎留言说说哪些效果可以调低。也欢迎分享你试到的有趣搭配。

[list]
[*][b]跟着掉落换打法。[/b] 捡到 L 盾牌就试试格挡反击，碰到 L 猫头鹰召唤就配一把远程武器。
[*][b]给下一局加点挑战。[/b] 用拿到的第一把 L 武器打完整个区域，看看它能不能带你过关。
[/list]

在普通模式开始新局时勾选 All Legend。普通商店、宝箱或敌人掉落中的武器、盾牌和技能（含宠物召唤），符合传奇生成条件且有普通词条槽时，都可以获得 L 品质。

[b]当前支持的游戏版本[/b]为《死亡细胞》Update {GAME_UPDATE}，已在 macOS Steam 构建 {BUILD_ID} 的装备生成器上验证。

订阅并下载后，在游戏的「选项 → 玩法」中启用 Mod 界面，然后开始一局新的普通模式，在列表中勾选 All Legend。

[h3]掉落举例（v0.3.0）[/h3]

[list]
[*][b]普通商店[/b]里，有普通词条槽的 IV 级剑可以显示 IV-L。没有普通槽的低等级装备会保留原品质。
[*][b]普通宝箱和敌人掉落[/b]也遵循这套规则。例如，随机开出的 V 级盾牌和敌人掉落的 V 级猫头鹰召唤技能符合条件时，可以显示 V-L。
[*][b]传奇祭坛[/b]沿用游戏的传奇生成规则，装备可带无色和这件物品的专属传奇词条。
[*][b]开局固定装备和护符[/b]方面，生锈铁剑等 I 级装备可能没有普通槽。护符沿用原版品质规则。
[/list]

可放入背包的武器会保留品质。

在自定义模式中勾选「所有武器和技能都是传奇」，也能让生锈铁剑、初学者弓和木盾在开局获得 L 品质。

[url={GITHUB_URL}]GitHub 源码[/url]

[h3]更新日志[/h3]

{{changelog_zh}}

[h2]English[/h2]

When a weapon I'd usually skip drops with the legendary L marker, I'm much more likely to take it through a biome. That's why I made All Legend.

[b]Balance feedback is welcome.[/b] If the mod feels overpowered, tell us in the comments which effects you'd tone down. We'd also like to hear which combinations surprised you.

[list]
[*][b]Build around the drop.[/b] Pick up an L shield and try a parry-focused run, or pair an L owl summon with a ranged weapon.
[*][b]Try a first-weapon challenge.[/b] See if the first L weapon you pick up can carry you through an entire biome.
[/list]

Select All Legend when starting a new Normal Mode run. Eligible weapons, shields, and skills, including pet summons, can roll L in shops, chests, and enemy drops when they have a basic affix slot.

[b]Currently supported game version[/b] is Dead Cells Update {GAME_UPDATE}, verified with the item generator in macOS Steam build {BUILD_ID}.

Subscribe and let Steam download the mod. Enable the mod interface in Gameplay options, start a new Normal Mode run, and select All Legend in the mod list.

[h3]Loot examples (v0.3.0)[/h3]

[list]
[*][b]Regular shop[/b]. A level IV sword with a basic affix slot can show IV-L. Low-level gear with zero basic slots keeps its regular quality.
[*][b]Regular chests and enemy drops[/b]. An eligible level V shield from a chest or Great Owl summon from an enemy can show V-L under the same rules.
[*][b]Legendary altars[/b]. The base game's legendary loot path can grant Colorless scaling and the item's unique legendary affix.
[*][b]Fixed starter gear and amulets[/b]. Level I gear such as the Rusty Sword can have zero basic slots. Amulets use the base game's quality rules.
[/list]

Weapons that fit in the Backpack keep their quality when stored.

In Custom Mode, enable All weapons and skills are legendary to get L quality on the starter sword, bow, and shield as well.

[url={GITHUB_URL}]GitHub source code[/url]

[h3]Changelog[/h3]

{{changelog_en}}

[h2]实机截图 / In-game screenshots[/h2]

[b]开局勾选 All Legend / Select All Legend when starting a run[/b]
[img]https://images.steamusercontent.com/ugc/10349812657173867449/3F771070C99C1AA708EB3BDF1A64CC8BA50AD4DD/[/img]

[b]激光月刃 IV-L / IV-L weapon tooltip[/b]
[img]https://images.steamusercontent.com/ugc/9396444641449295791/CB6680996B7DC24D63FFCDB0A626257FEB00EC34/[/img]"""


def vdf_value(value):
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def read_changelog(readme, heading):
    section = re.search(
        rf"^### {re.escape(heading)}\n(.*?)(?=^#{{1,3}} |\Z)",
        readme,
        re.MULTILINE | re.DOTALL,
    )
    if section is None:
        raise ValueError(f"README.md is missing the {heading} section.")

    entries = re.findall(r"^#### ([^\n]+)\n(.*?)(?=^#### |\Z)", section[1], re.MULTILINE | re.DOTALL)
    releases = [(version, summary.strip()) for version, summary in entries]
    if not releases or any(not summary for _, summary in releases):
        raise ValueError(f"README.md has an incomplete {heading} section.")
    return releases


def workshop_metadata(readme):
    releases_zh = read_changelog(readme, "更新日志")
    releases_en = read_changelog(readme, "Changelog")
    if [version for version, _ in releases_zh] != [version for version, _ in releases_en]:
        raise ValueError("The two README changelogs must list the same versions and dates in order.")

    description = DESCRIPTION_TEMPLATE.format(
        changelog_zh="\n\n".join(f"[b]{version}[/b]\n{summary}" for version, summary in releases_zh),
        changelog_en="\n\n".join(f"[b]{version}[/b]\n{summary}" for version, summary in releases_en),
    )
    if len(description.encode("utf-8")) >= WORKSHOP_DESCRIPTION_LIMIT:
        raise ValueError("The Workshop description exceeds Steam's UTF-8 size limit.")
    latest_version, latest_zh = releases_zh[0]
    _, latest_en = releases_en[0]
    return description, f"{latest_version}\n\n{latest_zh}\n\n{latest_en}"


def workshop_item_id():
    if MANIFEST.exists():
        match = re.search(r'"publishedfileid"\s+"(\d+)"', MANIFEST.read_text(encoding="utf-8"))
        if match:
            return match[1]
    return "0"


def write_manifest(path, fields):
    lines = [f"\t{vdf_value(key)}\t{vdf_value(value)}" for key, value in fields.items()]
    path.write_text("\n".join(['"workshopitem"', "{", *lines, "}", ""]), encoding="utf-8")
    print(path)


def build_description_update():
    published_id = workshop_item_id()
    if published_id == "0":
        raise ValueError("Publish the full package before updating the Workshop description.")

    description, _ = workshop_metadata((ROOT / "README.md").read_text(encoding="utf-8"))
    write_manifest(DESCRIPTION_MANIFEST, {
        "appid": APP_ID,
        "publishedfileid": published_id,
        "description": description,
    })


def read_database(game_dir):
    """Read the game's CastleDB without unpacking its other assets."""
    with (game_dir / "res.pak").open("rb") as archive:
        magic, header_size, _ = struct.unpack("<4sII", archive.read(12))
        if magic not in (b"PAK\x00", b"PAK\x01"):
            raise ValueError("Unrecognized Dead Cells res.pak format.")
        directory = archive.read(header_size - 12)
        entry = b"\x08data.cdb\x00"
        if directory.count(entry) != 1 or not directory.endswith(b"DATA"):
            raise ValueError("Could not locate data.cdb in the game archive.")
        # PAK offsets are relative to the payload, after the directory and DATA marker.
        offset, length, checksum = struct.unpack_from(
            "<III", directory, directory.index(entry) + len(entry)
        )
        archive.seek(header_size + offset)
        data = archive.read(length)
        if zlib.adler32(data) != checksum:
            raise ValueError("The game database checksum did not match.")

    return {sheet["name"]: sheet for sheet in json.loads(data)["sheets"]}


def pack_rows(database, changes):
    """Pack CastleDB row overrides under data.cdb_/<sheet>/<id>.json."""
    data = bytearray()
    directory = b"\x00\x01" + struct.pack("<I", 1)
    directory += b"\x09data.cdb_\x01" + struct.pack("<I", len(changes))
    for table, rows in changes.items():
        sheet = database[table]
        positions = {row["id"]: index for index, row in enumerate(sheet["lines"])}
        group_names = sheet["props"]["separatorTitles"]
        name = table.encode("utf-8")
        directory += bytes([len(name)]) + name + b"\x01" + struct.pack("<I", len(rows))
        for row in rows:
            group = row["group"]
            # The game uses these fields to merge edits into its indexed sheets.
            entry = {
                **row,
                "__separator_group_ID": group,
                "__separator_group_Name": group_names[group],
                "__original_Index": row.get("index", positions[row["id"]]),
            }
            payload = json.dumps(entry, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            filename = (row["id"] + ".json").encode("utf-8")
            directory += bytes([len(filename)]) + filename + b"\x00"
            directory += struct.pack("<III", len(data), len(payload), zlib.adler32(payload))
            data.extend(payload)
    header = b"PAK\x00" + struct.pack("<II", 16 + len(directory), len(data))
    return header + directory + b"DATA" + data


def make_native_pak(game_dir):
    """Make Legendary eligible for the first basic affix roll."""
    database = read_database(game_dir)
    affix_sheet = database["affix"]
    affixes = {row["id"]: row for row in affix_sheet["lines"]}
    basic_group = affix_sheet["props"]["separatorTitles"].index("Basic")
    legendary = {**affixes["Legendary"], "group": basic_group, "chance": LEGENDARY_WEIGHT}
    legendary["forbiddenTags"] = [
        tag for tag in legendary["forbiddenTags"] if tag.get("tag") != "RustyItem"
    ]

    # The draw uses a 30-bit random number and a signed 32-bit sum of weights.
    # Put Legendary first so an eligible roll selects it and later rolls use the regular pool.
    other_basic = [
        row for row in affixes.values()
        if row["id"] != "Legendary" and row["group"] == basic_group and row["chance"] > 0
    ]
    if any(row["index"] < legendary["index"] for row in other_basic):
        raise ValueError("This game database does not place Legendary first in the basic affix pool.")
    if LEGENDARY_WEIGHT + sum(row["chance"] for row in other_basic) >= 1 << 31:
        raise ValueError("This game database exceeds the basic affix weight limit.")

    item_sheet = database["item"]
    item_groups = item_sheet["props"]["separatorTitles"]
    gear = [row for row in item_sheet["lines"] if item_groups[row["group"]] in GEAR_GROUPS]

    # An advanced affix can roll first. Leech would then block Legendary.
    leech = affixes["Leech"].copy()
    excluded = {entry["item"] for entry in leech["forbiddenItem"]}
    leech["forbiddenItem"] = leech["forbiddenItem"] + [
        {"item": row["id"]} for row in gear if row["id"] not in excluded
    ]

    special_items = []
    for row in gear:
        if row["id"] in {"Pokebomb", "Map"}:
            tags = [tag for tag in row["tags"] if tag.get("tag") != "NoAffix"]
            special_items.append({**row, "tags": tags})

    return pack_rows(database, {"affix": [legendary, leech], "item": special_items})


def build(game_dir=DEFAULT_GAME):
    if not PREVIEW.is_file():
        raise FileNotFoundError(PREVIEW)

    published_id = workshop_item_id()
    description, change_note = workshop_metadata((ROOT / "README.md").read_text(encoding="utf-8"))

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
        "description": description,
        "changenote": change_note,
    }
    write_manifest(MANIFEST, fields)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build the Steam Workshop package.")
    parser.add_argument("--game-dir", type=Path, default=DEFAULT_GAME)
    parser.add_argument("--description-only", action="store_true", help="Prepare a description-only update.")
    args = parser.parse_args()
    if args.description_only:
        build_description_update()
    else:
        build(args.game_dir.expanduser())
