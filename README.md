# All Legend · 全武器传奇

## 简体中文

在《死亡细胞》的普通模式中，有普通词条槽的近战武器、远程武器、盾牌和技能（含宠物召唤）可生成 `L` 品质。

**当前支持的游戏版本**为《死亡细胞》Update 35.9，已在 macOS Steam 构建 `23762174` 的装备生成器上验证。

### 游戏内启用

1. 订阅工坊条目并等待 Steam 下载。
2. 在游戏的「选项 → 玩法」中启用 Mod 界面。
3. 开始一局新的普通模式，在 Mod 列表中勾选 **All Legend**。

[Steam 创意工坊条目](https://steamcommunity.com/sharedfiles/filedetails/?id=3848574574)

低等级装备可能还没有词条槽。护符走原版品质规则，无色缩放和专属传奇词条取决于装备的生成方式。武器放入背包后会保留其品质。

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

In Dead Cells Normal Mode, melee weapons, ranged weapons, shields, and skills, including pet summons, can roll `L` quality when they have a basic affix slot.

**Currently supported game version** is Dead Cells Update 35.9, verified with the item generator in macOS Steam build `23762174`.

### Enable the mod

1. Subscribe to the Workshop item and let Steam download it.
2. Enable the mod interface in the game's Gameplay options.
3. Start a new Normal Mode run and select **All Legend** in the mod list.

[Steam Workshop item](https://steamcommunity.com/sharedfiles/filedetails/?id=3848574574)

Low-level gear can have zero affix slots. Amulets use the base game's quality rules. Colorless scaling and unique legendary affixes depend on how the item is generated. Weapons keep their quality in the Backpack.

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
