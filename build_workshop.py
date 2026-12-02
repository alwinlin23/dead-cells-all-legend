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
MELEE_RANGE_URL = "https://steamcommunity.com/sharedfiles/filedetails/?id=3849121971"
COMBINED_URL = "https://steamcommunity.com/sharedfiles/filedetails/?id=3849154719"
TRIPLE_RANGE_URL = "https://steamcommunity.com/sharedfiles/filedetails/?id=3849425478"
TRIPLE_COMBINED_URL = "https://steamcommunity.com/sharedfiles/filedetails/?id=3849425535"
ALL_LEGEND_URL = "https://steamcommunity.com/sharedfiles/filedetails/?id=3848574574"
GAME_UPDATE = "35.9"
WORKSHOP_DESCRIPTION_LIMIT = 8000
GEAR_GROUPS = {"DeployedTrap", "Grenade", "SideKick", "Power", "Melee", "Ranged", "Shield"}
LEGENDARY_WEIGHT = 1 << 30
DESCRIPTION_TEMPLATE = f"""[h2]简体中文[/h2]

[b]同一套装备玩腻了？[/b] 下把开 All Legend，挑把平时见了就回收的武器，试试带 L 是什么手感。指虎老差半步？开两倍攻击范围。重剑第三下还没砸出来就得滚？试试两倍攻击范围加三倍攻速。

[olist]
[*][url={MELEE_RANGE_URL}]攻击范围 ×2[/url]。先从这档试，拿把短手武器，站开点打。
[*][url={COMBINED_URL}]攻击范围 ×2 + 三倍攻速[/url]。距离够了，就换把平常嫌慢的重武器试试。
[*][url={TRIPLE_RANGE_URL}]攻击范围 ×3[/url]。想再站远点就换这档，看看电鞭能隔多远连到下一只怪。
[*][url={TRIPLE_COMBINED_URL}]攻击范围 ×3 + 三倍攻速[/url]。站在怪堆外起手，试试一口气砸完一整套。
[*][url={ALL_LEGEND_URL}]All Legend · 全武器传奇[/url]。选好一档范围后可以加上它，也能单开。刷到有意思的 L 装备，就围着它配一局。
[/olist]

商店里那把平时不买的剑，这回刷了个 IV-L，我就想买来砍两下。宝箱里开出 V-L 的盾，正好练一关盾反。打怪掉了只带 L 的猫头鹰，正好配把弓。

觉得太强了，就在留言区说说哪儿该调低。试出了什么好玩的搭配，也欢迎贴出来。

[h3]怎么开[/h3]

在 Steam 工坊订阅后进游戏，在「选项 → 玩法」里打开 Mod 界面。开一局普通模式，在 Mod 列表里勾选 All Legend。

支持《死亡细胞》Update {GAME_UPDATE}，已在 macOS Steam 构建 {BUILD_ID} 验证掉落。

[h3]哪些装备会出 L？[/h3]

名字后面的 L 就是传奇品质。武器、盾牌和技能都能出，猫头鹰这类召唤也算。装备本身得能出传奇，这次掉落也得分到普通词条槽。普通掉落有几条词条，还是看装备等级。

传奇祭坛照原版来，装备可以带无色和自己的专属传奇词条。固定的 I 级开局装备可能还是普通品质，护符也照原版。武器放进背包后会保留品质。

想让生锈铁剑、初学者弓和木盾开局就带 L，在「自定义模式 → 高级选项 → 杂项」勾上「所有武器和技能都是传奇」，开新局时再选 All Legend。这个自定义选项会停用当局成就。

[url={GITHUB_URL}]GitHub 源码[/url]

[h3]更新日志[/h3]

{{changelog_zh}}

[h2]English[/h2]

[b]Tired of the same loadout?[/b] Turn on All Legend. Pick a weapon you usually recycle and give its L version a biome. Keep whiffing with the gauntlets? Try double reach. If you're always rolling before the third Broadsword swing, try double reach with triple attack speed.

[olist]
[*][url={MELEE_RANGE_URL}]Attack Range ×2[/url]. Start here. Grab a short weapon and give yourself a little room to swing.
[*][url={COMBINED_URL}]Attack Range ×2 + Triple Attack Speed[/url]. Once you have the reach, try a heavy weapon you normally pass up for being slow.
[*][url={TRIPLE_RANGE_URL}]Attack Range ×3[/url]. Want to stand farther back? See how far the Electric Whip can chain to the next mob.
[*][url={TRIPLE_COMBINED_URL}]Attack Range ×3 + Triple Attack Speed[/url]. Start outside the pack and see if you can get the whole combo off in one go.
[*][url={ALL_LEGEND_URL}]All Legend[/url]. Add it to any one range mod or play it on its own. Find an L drop you like and build the run around it.
[/olist]

That sword I always leave in the shop? If it rolls IV-L, I'm buying it for a few swings. A V-L shield from a chest is a good excuse to parry your way through a biome. An L owl drop off a mob? That's going in a bow build.

If it feels too strong, tell me what you'd tone down in the comments. If you find a fun combo, drop that in too.

[h3]How to turn it on[/h3]

Subscribe on Steam Workshop, then turn on the mod interface in the game's Gameplay options. Start a Normal Mode run and select All Legend from the mod list.

Supports Dead Cells Update {GAME_UPDATE}. Loot generation tested on macOS Steam build {BUILD_ID}.

[h3]What can drop as L?[/h3]

The L means legendary. Weapons, shields, and skills can get it, including pet summons. The item has to support legendary quality and get a basic affix slot. Regular loot still gets its number of affixes from the item's level.

Legendary altars work as usual, with Colorless scaling and each item's own legendary affix. Fixed level I starter gear can still be regular, and amulets follow the base game's rules. Weapons keep their quality in the Backpack.

To get L on the Rusty Sword, Beginner's Bow, and Wooden Shield at the start, turn on [b]All weapons and skills are legendary[/b] under [b]Custom Mode → Advanced Options → Miscellaneous[/b]. Start a new run and select All Legend. That Custom Mode option disables achievements for the run.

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
