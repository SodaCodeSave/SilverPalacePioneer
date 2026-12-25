"""构建本地 MaaPiCli 运行目录并启动 MaaPiCli。"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
PICLI_BIN = ROOT / "deps" / "maapicli" / "bin"
RUNTIME_DIR = ROOT / "picli"


def sync_runtime() -> None:
    """将运行库、资源和 Agent 同步到 MaaPiCli 所在的扁平目录。"""
    if not (PICLI_BIN / "MaaPiCli.exe").exists():
        sys.exit(f"未找到 MaaPiCli：{PICLI_BIN / 'MaaPiCli.exe'}")

    try:
        shutil.copytree(PICLI_BIN, RUNTIME_DIR, dirs_exist_ok=True)
    except shutil.Error as exc:
        locked = [i for i in exc.args[0] if not Path(i[1]).exists()]
        if locked:
            raise
        print("检测到 MaaPiCli 正在运行，跳过占用中的运行库文件。")
    shutil.copy2(ASSETS_DIR / "interface.json", RUNTIME_DIR / "interface.json")
    shutil.copytree(ASSETS_DIR / "resource", RUNTIME_DIR / "resource", dirs_exist_ok=True)
    shutil.copytree(ROOT / "agent", RUNTIME_DIR / "agent", dirs_exist_ok=True)

    agent_binary = ROOT / "deps" / "share" / "MaaAgentBinary"
    if agent_binary.exists():
        shutil.copytree(
            agent_binary, RUNTIME_DIR / "MaaAgentBinary", dirs_exist_ok=True
        )


def main() -> int:
    sync_runtime()
    cmd = [str(RUNTIME_DIR / "MaaPiCli.exe"), *sys.argv[1:]]
    env = os.environ.copy()
    env["PATH"] = os.pathsep.join([str(Path(sys.executable).parent), env.get("PATH", "")])
    return subprocess.run(cmd, cwd=RUNTIME_DIR, env=env).returncode


if __name__ == "__main__":
    raise SystemExit(main())
