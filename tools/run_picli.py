"""构建本地 MaaPiCli 运行目录并启动 MaaPiCli。"""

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

    shutil.copytree(PICLI_BIN, RUNTIME_DIR, dirs_exist_ok=True)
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
    return subprocess.run(cmd, cwd=RUNTIME_DIR).returncode


if __name__ == "__main__":
    raise SystemExit(main())
