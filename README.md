# All Legend · 全武器传奇

《死亡细胞》自定义模式 Mod。配合游戏的全传奇选项，开局的生锈铁剑、初学者弓和木盾也会获得 `L` 品质。

## 游戏内启用

1. 订阅 Steam 创意工坊条目，并让 Steam 下载 Mod。
2. 在游戏的「选项 → 玩法」中启用 Mod 界面。
3. 进入「自定义模式 → 高级选项 → 杂项」，勾选「所有武器和技能都是传奇」。
4. 开始新局，并在 Mod 列表中启用 **All Legend**。

全传奇选项也会让技能变为传奇，并停用当局成就。游戏运行时测试覆盖了 macOS Steam 构建 `23762174` 中的 141 种武器及其传奇词缀。

[Steam 创意工坊条目](https://steamcommunity.com/sharedfiles/filedetails/?id=3848574574)

## 本地独立存档启动器

打开并登录 Steam，在包含脚本的目录里运行以下命令。

```bash
python3 all_legend.py
```

独立启动需要 Python 3.9 或更新版本和 Steam macOS 构建 `23762174`。新生成的近战、远程和盾牌使用全传奇规则。

普通下载的 Mod 进度保存在脚本同目录的 `.all-legend-runtime/save`。创意工坊下载的 Mod 进度保存在 `~/Library/Application Support/Dead Cells All Legend/save`。Steam 成就在 Mod 中停用。

可以用 `python3 all_legend.py --check` 检查游戏构建。Steam 库位于其他目录时，用 `--game-dir` 指定游戏目录。

## 构建创意工坊上传目录

```bash
python3 build_workshop.py
```

构建产物位于 `dist/workshop`。脚本从本机游戏中读取传奇词缀的数据，并将调整后的词缀打包到原生 Mod 的 `res.pak`。SteamCMD 的上传描述文件是 `dist/workshop/workshop.vdf`。更新同一工坊条目时，保留 SteamCMD 写回该文件的项目 ID。

## English

Enable the mod interface in Gameplay options. In Custom Mode, select **All weapons and skills are legendary** under Advanced Options. Start a new run and enable **All Legend** in the mod list. The rusty sword, beginner's bow, and wooden shield can also become legendary.
