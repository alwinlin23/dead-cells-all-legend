# All Legend · 全武器传奇

## 简体中文

一把平时会跳过的武器，掉落时带着传奇标记 `L`，我就更愿意拿它打一关。这是我做 All Legend 的初衷。

- **跟着掉落换打法。** 捡到 `L` 盾牌就试试格挡反击，碰到 `L` 猫头鹰召唤就配一把远程武器。
- **给下一局加点挑战。** 用拿到的第一把 `L` 武器打完整个区域，看看它能不能带你过关。

在普通模式开始新局时勾选 All Legend。普通商店、宝箱或敌人掉落中的武器、盾牌和技能（含宠物召唤），符合传奇生成条件且有普通词条槽时，都可以获得 `L` 品质。

**欢迎反馈平衡性。** 如果觉得这个 Mod 让装备太强，欢迎在工坊留言区说说哪些效果可以调低。也欢迎分享你试到的有趣搭配。

**当前支持的游戏版本**为《死亡细胞》Update 35.9，已在 macOS Steam 构建 `23762174` 的装备生成器上验证。

### 游戏内启用

1. 订阅工坊条目并等待 Steam 下载。
2. 在游戏的「选项 → 玩法」中启用 Mod 界面。
3. 开始一局新的普通模式，在 Mod 列表中勾选 **All Legend**。

[Steam 创意工坊条目](https://steamcommunity.com/sharedfiles/filedetails/?id=3848574574)

### 掉落举例

以下示例适用于工坊 **v0.3.0**。

| 物品从哪来 | 你会看到什么 |
| --- | --- |
| 普通商店 | 一把有普通词条槽的 IV 级剑可以显示 `IV-L`。没有普通槽的低等级装备会保留原品质。 |
| 普通宝箱 | 随机开出的 V 级盾牌符合传奇生成条件且有普通槽时，可以显示 `V-L`。 |
| 敌人掉落 | 随机掉落的猫头鹰召唤技能也按这套规则，可以显示 `V-L`。 |
| 传奇祭坛 | 祭坛装备沿用原版传奇生成流程，可带无色和该物品的专属传奇词条。 |
| 开局固定装备与护符 | 生锈铁剑等固定的 I 级装备可能没有普通槽。护符沿用原版品质规则。 |

可放入背包的武器会保留品质。

### 工坊 Mod 原理

`build_workshop.py` 从 Steam 安装目录的 `res.pak` 读取 CastleDB。工坊 `res.pak` 含有 `data.cdb_/<表>/<ID>.json` 格式的数据覆盖。新局勾选 Mod 后，游戏加载这些数据行，由原版装备生成器计算等级、品质和词条。

```mermaid
flowchart TD
    Stock["Steam 安装的 res.pak"] --> Build["构建脚本读取 CastleDB"]
    Build --> Pack["工坊 res.pak"]
    Pack --> Loader["游戏加载数据覆盖"]
    Loader --> Affixes["词条权重和冲突规则"]
    Loader --> Items["特定技能的词条标签"]
```

普通掉落先按等级分配词条槽。Mod 把 `Legendary` 移到普通词条池的首位，权重设为 `2³⁰`。符合传奇规则的装备获得一个普通词条槽后，就会先抽到 `Legendary`，装备名称也会显示 `L`。Mod 还会避免这类装备抽到与 `Legendary` 冲突的 `Leech`。传奇祭坛等来源则沿用各件装备的原版传奇词条列表。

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

想让开局的生锈铁剑、初学者弓和木盾也获得 `L`，可进入「自定义模式 → 高级选项 → 杂项」，勾选「所有武器和技能都是传奇」，然后开始新局并启用 **All Legend**。该自定义选项会停用当局成就。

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

When a weapon I'd usually skip drops with the legendary `L` marker, I'm much more likely to take it through a biome. That's why I made All Legend.

- **Build around the drop.** Pick up an `L` shield and try a parry-focused run, or pair an `L` owl summon with a ranged weapon.
- **Try a first-weapon challenge.** See if the first `L` weapon you pick up can carry you through an entire biome.

Select All Legend when starting a new Normal Mode run. Eligible weapons, shields, and skills, including pet summons, can roll `L` in shops, chests, and enemy drops when they have a basic affix slot.

**Balance feedback is welcome.** If the mod feels overpowered, tell us in the Workshop comments which effects you'd tone down. We'd also like to hear which combinations surprised you.

**Currently supported game version** is Dead Cells Update 35.9, verified with the item generator in macOS Steam build `23762174`.

### Enable the mod

1. Subscribe to the Workshop item and let Steam download it.
2. Enable the mod interface in the game's Gameplay options.
3. Start a new Normal Mode run and select **All Legend** in the mod list.

[Steam Workshop item](https://steamcommunity.com/sharedfiles/filedetails/?id=3848574574)

### Loot examples

These examples apply to Workshop **v0.3.0**.

| Where the item comes from | What you see |
| --- | --- |
| Regular shop | A level IV sword with a basic affix slot can show `IV-L`. Low-level gear with zero basic slots keeps its regular quality. |
| Regular chest | A random level V shield can show `V-L` if it supports legendary quality and has a basic affix slot. |
| Enemy drop | A random Great Owl summon can show `V-L` under the same rules. |
| Legendary altar | The base game’s legendary loot path can grant Colorless scaling and the item’s unique legendary affix. |
| Fixed starter gear and amulets | Fixed level I gear such as the Rusty Sword can have zero basic slots. Amulets use the base game’s quality rules. |

Weapons that fit in the Backpack keep their quality when stored.

### How the Workshop mod works

`build_workshop.py` reads CastleDB from the Steam installation’s `res.pak`. The Workshop `res.pak` carries overrides under `data.cdb_/<table>/<ID>.json`. When you select the mod for a new run, Dead Cells loads those rows and uses its own item generator for level, quality, and affixes.

```mermaid
flowchart TD
    Stock["Steam installation res.pak"] --> Build["Builder reads CastleDB"]
    Build --> Pack["Workshop res.pak"]
    Pack --> Loader["Game loads data overrides"]
    Loader --> Affixes["Affix weights and conflicts"]
    Loader --> Items["Affix tags on specific skills"]
```

Ordinary loot gets affix slots based on item level. The mod moves `Legendary` to the front of the basic affix pool and gives it a weight of `2³⁰`. Eligible gear that gets a basic slot picks `Legendary` first and displays `L`. The mod also stops `Leech` from rolling on this gear because it can block `Legendary`. Legendary altars still use each item’s original legendary affix list.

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

To get `L` quality on the rusty sword, beginner's bow, and wooden shield, enable **All weapons and skills are legendary** under **Custom Mode → Advanced Options → Miscellaneous**. Start a new run and select **All Legend**. The Custom Mode option disables achievements for that run.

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
