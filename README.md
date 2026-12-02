# All Legend · 全武器传奇

[简体中文](#简体中文) · [English](#english)

## 简体中文

**同一套装备玩腻了？** 下把开 All Legend，挑把平时见了就回收的武器，试试带 L 是什么手感。指虎老差半步？开两倍攻击范围。重剑第三下还没砸出来就得滚？试试两倍攻击范围加三倍攻速。

1. [攻击范围 ×2](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3#melee-range-x2)。先从这档试，拿把短手武器，站开点打。
2. [攻击范围 ×2 + 三倍攻速](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3#melee-range-x2-attack-speed-x3)。距离够了，就换把平常嫌慢的重武器试试。
3. [攻击范围 ×3](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3#attack-range-x3)。想再站远点就换这档，看看电鞭能隔多远连到下一只怪。
4. [攻击范围 ×3 + 三倍攻速](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3#attack-range-x3-attack-speed-x3)。站在怪堆外起手，试试一口气砸完一整套。
5. [All Legend · 全武器传奇](https://github.com/alwinlin23/dead-cells-all-legend)。选好一档范围后可以加上它，也能单开。刷到有意思的 L 装备，就围着它配一局。

商店里那把平时不买的剑，这回刷了个 IV-L，我就想买来砍两下。宝箱里开出 V-L 的盾，正好练一关盾反。打怪掉了只带 L 的猫头鹰，正好配把弓。

觉得太强了，就在留言区说说哪儿该调低。试出了什么好玩的搭配，也欢迎贴出来。

### 怎么开

1. 在 Steam 工坊订阅 All Legend。
2. 进游戏，在「选项 → 玩法」里打开 Mod 界面。
3. 开一局新的普通模式，在 Mod 列表里勾选 All Legend。

[去 Steam 工坊订阅](https://steamcommunity.com/sharedfiles/filedetails/?id=3848574574)

[攻击范围 ×2](https://steamcommunity.com/sharedfiles/filedetails/?id=3849121971) · [攻击范围 ×2 + 三倍攻速](https://steamcommunity.com/sharedfiles/filedetails/?id=3849154719) · [攻击范围 ×3](https://steamcommunity.com/sharedfiles/filedetails/?id=3849425478) · [攻击范围 ×3 + 三倍攻速](https://steamcommunity.com/sharedfiles/filedetails/?id=3849425535)

支持《死亡细胞》Update 35.9，已在 macOS Steam 构建 `23762174` 验证掉落。

### 哪些装备会出 L？

名字后面的 `L` 就是传奇品质。武器、盾牌和技能都能出，猫头鹰这类召唤也算。装备本身得能出传奇，这次掉落也得分到普通词条槽。普通掉落有几条词条，还是看装备等级。

传奇祭坛照原版来，装备可以带无色和自己的专属传奇词条。固定的 I 级开局装备可能还是普通品质，护符也照原版。武器放进背包后会保留品质。

想让生锈铁剑、初学者弓和木盾开局就带 `L`，在「自定义模式 → 高级选项 → 杂项」勾上「所有武器和技能都是传奇」，开新局时再选 All Legend。这个自定义选项会停用当局成就。

### 工坊 Mod 原理

`build_workshop.py` 从游戏的 `res.pak` 读 CastleDB，把改过的行放进工坊包的 `data.cdb_/<表>/<ID>.json`。勾选 Mod 后，游戏会读入这些行，照常生成装备。

```mermaid
flowchart TD
    Stock["Steam 安装的 res.pak"] --> Build["构建脚本读取 CastleDB"]
    Build --> Pack["工坊 res.pak"]
    Pack --> Loader["游戏加载数据覆盖"]
    Loader --> Affixes["词条权重和冲突规则"]
    Loader --> Items["特定技能的词条标签"]
```

普通掉落按等级分配词条槽。Mod 把 `Legendary` 放在普通池第一位，权重给到 `2³⁰`。符合条件的装备有普通槽时，会先抽到这条，名字于是带上 `L`。会挡住传奇的 `Leech` 从这类装备的抽选中移除。传奇祭坛还是读原版的传奇词条表。

```mermaid
flowchart TD
    Loot["生成装备"] --> Source{"物品来源"}
    Source -->|普通掉落| Slot{"符合传奇规则且有普通槽？"}
    Slot -->|是| Roll["先抽到 Legendary"]
    Slot -->|否| Base["按原有槽位生成"]
    Source -->|传奇祭坛| Legend["应用原版传奇词条列表"]
    Roll --> Quality["显示 L 品质"]
    Legend --> Quality
```

### 本地独立存档启动器

登录 Steam 后，在包含脚本的目录运行以下命令。独立启动器需要 Python 3.9 或更新版本和 macOS Steam 构建 `23762174`，适用于新生成的近战、远程武器和盾牌。

```bash
python3 all_legend.py
```

普通下载的 Mod 进度保存在脚本同目录的 `.all-legend-runtime/save`。创意工坊下载的 Mod 进度保存在 `~/Library/Application Support/Dead Cells All Legend/save`。Steam 成就在 Mod 中停用。

可以用 `python3 all_legend.py --check` 检查游戏构建。Steam 库位于其他目录时，用 `--game-dir` 指定游戏目录。

### 构建创意工坊上传目录

```bash
python3 build_workshop.py
```

脚本从本机游戏读取数据，把调整后的词条和装备规则打包到 `dist/workshop/content/res.pak`。SteamCMD 的上传描述文件是 `dist/workshop/workshop.vdf`。更新原工坊条目时，保留 SteamCMD 写回该文件的项目 ID。

每次发布前，更新中英文日志和适用的游戏版本。构建脚本会把两份日志写入工坊说明，并把最新版本的变更写入 Steam 的更新说明。

### 更新日志

#### v0.3.0 · 2026-12-01

加入普通模式支持。有普通词条槽的近战武器、远程武器、盾牌、技能和宠物召唤可生成 L 品质。

#### v0.2.0 · 2026-12-01

加入游戏内可选的工坊 Mod。开启自定义模式的传奇装备选项后，起始铁剑、弓和木盾也可获得 L 品质。

#### v0.1.0 · 2026-11-30

发布 macOS 独立启动器。新生成的近战武器、远程武器和盾牌可获得 L 品质，包含起始装备。使用独立存档。

## English

**Tired of the same loadout?** Turn on All Legend. Pick a weapon you usually recycle and give its L version a biome. Keep whiffing with the gauntlets? Try double reach. If you're always rolling before the third Broadsword swing, try double reach with triple attack speed.

1. [Attack Range ×2](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3#melee-range-x2). Start here. Grab a short weapon and give yourself a little room to swing.
2. [Attack Range ×2 + Triple Attack Speed](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3#melee-range-x2-attack-speed-x3). Once you have the reach, try a heavy weapon you normally pass up for being slow.
3. [Attack Range ×3](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3#attack-range-x3). Want to stand farther back? See how far the Electric Whip can chain to the next mob.
4. [Attack Range ×3 + Triple Attack Speed](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3#attack-range-x3-attack-speed-x3). Start outside the pack and see if you can get the whole combo off in one go.
5. [All Legend](https://github.com/alwinlin23/dead-cells-all-legend). Add it to any one range mod or play it on its own. Find an L drop you like and build the run around it.

That sword I always leave in the shop? If it rolls IV-L, I'm buying it for a few swings. A V-L shield from a chest is a good excuse to parry your way through a biome. An L owl drop off a mob? That's going in a bow build.

If it feels too strong, tell me what you'd tone down in the comments. If you find a fun combo, drop that in too.

### How to turn it on

1. Subscribe to All Legend on Steam Workshop.
2. Open the game and turn on the mod interface in Gameplay options.
3. Start a new Normal Mode run and select All Legend in the mod list.

[Subscribe on Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3848574574)

[Attack Range ×2](https://steamcommunity.com/sharedfiles/filedetails/?id=3849121971) · [Attack Range ×2 + Triple Attack Speed](https://steamcommunity.com/sharedfiles/filedetails/?id=3849154719) · [Attack Range ×3](https://steamcommunity.com/sharedfiles/filedetails/?id=3849425478) · [Attack Range ×3 + Triple Attack Speed](https://steamcommunity.com/sharedfiles/filedetails/?id=3849425535)

Supports Dead Cells Update 35.9. Loot generation tested on macOS Steam build `23762174`.

### What can drop as L?

The `L` means legendary. Weapons, shields, and skills can get it, including pet summons. The item has to support legendary quality and get a basic affix slot. Regular loot still gets its number of affixes from the item's level.

Legendary altars work as usual, with Colorless scaling and each item's own legendary affix. Fixed level I starter gear can still be regular, and amulets follow the base game's rules. Weapons keep their quality in the Backpack.

To get `L` on the Rusty Sword, Beginner's Bow, and Wooden Shield at the start, turn on **All weapons and skills are legendary** under **Custom Mode → Advanced Options → Miscellaneous**. Start a new run and select All Legend. That Custom Mode option disables achievements for the run.

### How the Workshop mod works

`build_workshop.py` reads CastleDB from the game's `res.pak` and puts the changed rows under `data.cdb_/<table>/<ID>.json` in the Workshop pack. Dead Cells loads those rows when you enable the mod, then generates gear as usual.

```mermaid
flowchart TD
    Stock["Steam installation res.pak"] --> Build["Builder reads CastleDB"]
    Build --> Pack["Workshop res.pak"]
    Pack --> Loader["Game loads data overrides"]
    Loader --> Affixes["Affix weights and conflicts"]
    Loader --> Items["Affix tags on specific skills"]
```

Ordinary loot gets its affix slots from the item level. The mod puts `Legendary` first in the basic pool with a weight of `2³⁰`. Eligible gear with a slot gets that roll first and shows an `L`. The mod takes `Leech` out of the pool for this gear because it can block `Legendary`. Altars still read the original legendary affix list.

```mermaid
flowchart TD
    Loot["Generate gear"] --> Source{"Loot source"}
    Source -->|Ordinary| Slot{"Eligible with a basic slot?"}
    Slot -->|Yes| Roll["Pick Legendary first"]
    Slot -->|No| Base["Use the existing slots"]
    Source -->|Legendary altar| Legend["Apply the original legendary affix list"]
    Roll --> Quality["Display L quality"]
    Legend --> Quality
```

### Standalone launcher with separate saves

With Steam open and signed in, run the following command from the script directory. The launcher requires Python 3.9 or later and macOS Steam build `23762174`. Newly generated melee weapons, ranged weapons, and shields become legendary.

```bash
python3 all_legend.py
```

Direct downloads save to `.all-legend-runtime/save` next to the script. Workshop downloads save to `~/Library/Application Support/Dead Cells All Legend/save`. Steam achievements are disabled in the standalone launcher.

Run `python3 all_legend.py --check` to check the game build. Use `--game-dir` to point to a different Steam library.

### Build the Workshop package

```bash
python3 build_workshop.py
```

The builder reads the installed game data and packages modified affix and item rules into `dist/workshop/content/res.pak`. SteamCMD reads `dist/workshop/workshop.vdf` on upload. Keep the published item ID in that file when updating the existing listing.

Before each release, update both changelogs and the supported game version as needed. The builder includes both changelogs in the Workshop description and uses the newest entries for Steam's change note.

### Changelog

#### v0.3.0 · 2026-12-01

Added Normal Mode support. Melee weapons, ranged weapons, shields, skills, and pet summons can roll L quality when they have a basic affix slot.

#### v0.2.0 · 2026-12-01

Added a Workshop mod you can select in-game. The starter sword, bow, and shield can also get L quality with the legendary gear option in Custom Mode.

#### v0.1.0 · 2026-11-30

Released the standalone macOS launcher. Newly generated melee weapons, ranged weapons, and shields, including starter gear, can get L quality. The launcher uses separate saves.
