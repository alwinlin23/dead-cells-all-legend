#!/usr/bin/env python3
"""《死亡细胞》全武器传奇 Mod。

在 macOS 上登录 Steam 后，运行 python3 all_legend.py。
Mod 使用独立的本地存档。具体路径见 README.md。
"""

import argparse
from enum import IntEnum
import fcntl
import hashlib
import os
from pathlib import Path
import platform
import shlex
import subprocess
import sys
import tempfile


APP_ID = "588650"
BUILD_ID = "23762174"
ORIGINAL_HASH = "3d0b4b5b0b297e42e312887fe4f3e781a1f459a84a543e839850a6511ecdd84e"
DEFAULT_GAME = Path.home() / "Library/Application Support/Steam/steamapps/common/Dead Cells"


def default_runtime():
    launcher_dir = Path(__file__).resolve().parent
    workshop_parent = ("workshop", "content", APP_ID)
    for parent in launcher_dir.parents:
        if parent.parts[-3:] == workshop_parent:
            return Path.home() / "Library/Application Support/Dead Cells All Legend"
    return launcher_dir / ".all-legend-runtime"


class Op(IntEnum):
    INT = 1
    BOOL = 3
    NULL = 6
    CALL2 = 26
    FIELD = 38
    GET_THIS = 40
    JUMP_TRUE = 44
    JUMP_FALSE = 45
    JUMP_NOT_EQUAL = 57
    JUMP_ALWAYS = 58
    RETURN = 67
    NULL_CHECK = 71
    REF = 87
    ENUM_INDEX = 92


def encode_index(value):
    """Encode a nonnegative HashLink bytecode index."""
    if value < 0x80:
        return bytes([value])
    if value < 0x2000:
        return bytes([0x80 | (value >> 8), value & 0xFF])
    return (0xC0000000 | value).to_bytes(4, "big")


def instruction(op, *operands):
    return bytes([op]) + b"".join(encode_index(value) for value in operands)


def debug_positions(op_count, file_number, line):
    """Give the rewritten function a source location for each instruction."""
    full_runs, remainder = divmod(op_count - 1, 15)
    return (
        bytes([1 | ((file_number >> 8) << 1), file_number & 0xFF])
        + (line << 3).to_bytes(3, "little")
        + bytes([2 | (15 << 2)]) * full_runs
        + (bytes([2 | (remainder << 2)]) if remainder else b"")
        + b"\x00"  # variable assignments
    )


def replace_function(code, start, code_start, end, source, instructions):
    """Replace a short function while retaining its signature and registers."""
    op_count = len(instructions)
    # Each of these functions has one-byte register and instruction counts.
    count_offset = start
    for _ in range(3):  # signature, function index, register count
        first = code[count_offset]
        count_offset += 1 if first < 0x80 else 2 if first < 0xC0 else 4
    return (
        start,
        end,
        code[start:count_offset]
        + encode_index(op_count)
        + code[count_offset + 1 : code_start]
        + b"".join(instructions)
        + debug_positions(op_count, *source),
    )


def patch_item_generation(code):
    """Force the game's existing legendary roll for the Weapon enum variant."""
    # level.ItemGen.generateStats in this build.
    force_legendary = 49
    void_result = 50
    make_legendary = (
        instruction(Op.BOOL, force_legendary, 0),
        instruction(Op.GET_THIS, 20, 3),  # isScoringMode
        instruction(Op.JUMP_TRUE, 20, 8),
        instruction(Op.FIELD, 30, 1, 0),  # item.kind
        instruction(Op.NULL_CHECK, 30),
        instruction(Op.ENUM_INDEX, 19, 30),
        instruction(Op.INT, 23, 1),  # constant pool entry 1 is zero (Weapon)
        instruction(Op.JUMP_NOT_EQUAL, 19, 23, 3),
        instruction(Op.BOOL, 10, 1),  # legendary
        instruction(Op.BOOL, force_legendary, 1),
        instruction(Op.JUMP_ALWAYS, 6),  # Weapon also covers the rusty starters
    )
    add_colorless = (
        instruction(Op.JUMP_FALSE, force_legendary, 2),
        instruction(Op.JUMP_FALSE, 42, 1),
        instruction(Op.CALL2, void_result, 15595, 0, 1),  # finalizeLegendary
    )
    op_count = 259 + len(make_legendary) + len(add_colorless)
    function_start = 0xB3764B
    return (
        function_start,
        0xB37B0F,
        code[function_start:0xB37653]
        + encode_index(51)
        + encode_index(op_count)
        + code[0xB37656:0xB37691]
        + bytes([7, 0])  # HashLink types Bool and Void for the two new registers
        + code[0xB37691:0xB376F6]
        + b"".join(make_legendary)
        + code[0xB376F6:0xB37744]
        + instruction(Op.REF, 4, force_legendary)  # addAffix's force argument
        + code[0xB37746:0xB37A32]
        + b"".join(add_colorless)
        + code[0xB37A32:0xB37A34]
        + debug_positions(op_count, 1113, 40),
    )


def read_patch(game_dir):
    if platform.system() != "Darwin":
        raise ValueError("此版本适用于 macOS Steam 版。")
    if not (game_dir / "deadcells").is_file() or not (game_dir / "res.pak").is_file():
        raise ValueError(f"找不到 Steam 游戏安装文件：{game_dir}")

    original = (game_dir / "hlboot.dat").read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_HASH:
        raise ValueError(f"游戏版本不匹配。此 Mod 适用于 Steam 构建 {BUILD_ID} 的 macOS 版。")

    # Keep the mod's progress in its own local save directory. Leave Steam
    # ownership, DLC and Workshop checks to the original Steam integration.
    return_false = (instruction(Op.BOOL, 0, 0), instruction(Op.RETURN, 0))
    return_null = (instruction(Op.NULL, 0), instruction(Op.RETURN, 0))
    edits = [
        # Achievements.setAchievement
        replace_function(
            original, 0x1A93CC, 0x1A93EB, 0x1A950E, (0, 72), (instruction(Op.RETURN, 3),)
        ),
        patch_item_generation(original),
        # Cloud.isEnabled and Cloud.isEnabledForApp
        replace_function(original, 0xD554C0, 0xD554C9, 0xD554E6, (1512, 62), return_false),
        replace_function(original, 0xD554E6, 0xD554EF, 0xD554FE, (1512, 66), return_false),
        # Cloud.enable
        replace_function(
            original, 0xD554FE, 0xD55508, 0xD5551B, (1512, 74), (instruction(Op.RETURN, 1),)
        ),
        # File.getSteamCloudStatus
        replace_function(original, 0xD662C7, 0xD662D6, 0xD6633E, (1556, 132), return_null),
    ]
    output = bytearray()
    previous_end = 0
    for start, end, replacement in edits:
        output.extend(original[previous_end:start])
        output.extend(replacement)
        previous_end = end
    output.extend(original[previous_end:])
    return output


def prepare_runtime(game_dir, runtime, patched):
    """Link the installed assets and write the local patched game file."""
    for source in game_dir.iterdir():
        if source.suffix not in {".pak", ".hdll", ".dylib"} and source.name != "lang":
            continue
        link = runtime / source.name
        if link.is_symlink() and link.resolve() != source.resolve():
            link.unlink()
        if not link.is_symlink():
            link.symlink_to(source, target_is_directory=source.is_dir())

    boot_file = runtime / "hlboot.dat"
    with tempfile.NamedTemporaryFile(dir=runtime, delete=False) as staged:
        staged_path = Path(staged.name)
        try:
            staged.write(patched)
            staged.close()
            staged_path.replace(boot_file)
        finally:
            staged_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description="《死亡细胞》全武器传奇 Mod（macOS Steam）")
    parser.add_argument("--game-dir", type=Path, default=DEFAULT_GAME, help="Steam 游戏安装目录")
    parser.add_argument("--runtime-dir", type=Path, default=default_runtime(), help="Mod 的独立运行目录")
    parser.add_argument("--check", action="store_true", help="检查版本并验证补丁")
    parser.add_argument("--steam-launch-option", action="store_true", help="输出 Steam 启动选项")
    parser.add_argument("--steam", nargs=argparse.REMAINDER, help=argparse.SUPPRESS)
    options = parser.parse_args()

    if options.steam_launch_option:
        python = shlex.quote(sys.executable)
        launcher = shlex.quote(str(Path(__file__).resolve()))
        print(f"{python} {launcher} --steam %command%")
        return 0

    try:
        steam_command = options.steam
        executable = Path(steam_command[0]).resolve() if steam_command else None
        game_dir = executable.parent if executable else options.game_dir.expanduser().resolve()
        runtime = options.runtime_dir.expanduser().resolve()
        if runtime == game_dir or game_dir in runtime.parents:
            raise ValueError("请将 Mod 的运行目录放在 Steam 游戏安装目录之外。")
        patched = read_patch(game_dir)
        if options.check:
            print(f"补丁校验通过（Steam 构建 {BUILD_ID}，macOS）。")
            return 0

        runtime.mkdir(mode=0o700, parents=True, exist_ok=True)
        for name in ("save", "logs"):
            directory = runtime / name
            if directory.is_symlink():
                raise ValueError(f"Mod 的 {name} 目录必须是独立目录。")
            directory.mkdir(exist_ok=True)
        with (runtime / "session.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise ValueError("这个 Mod 的游戏实例已在运行。") from None

            prepare_runtime(game_dir, runtime, patched)
            command = [str(game_dir / "deadcells")]
            if steam_command:
                command.extend(steam_command[1:])
            env = {**os.environ, "SteamAppId": APP_ID, "SteamGameId": APP_ID}
            return subprocess.call(command, cwd=runtime, env=env)
    except (OSError, ValueError) as error:
        print(f"All Legend：{error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
