"""下载并启动本地 MXU 图形界面，同时同步运行库、资源与 Agent。"""

import argparse
import json
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UI_DIR = ROOT / "ui"
CACHE_DIR = UI_DIR / ".cache"
DEPS_BIN = ROOT / "deps" / "bin"
DEPS_AGENT_BINARY = ROOT / "deps" / "share" / "MaaAgentBinary"
ASSETS_DIR = ROOT / "assets"

MXU_REPO = "MaaXYZ/MXU"
GH_PROXY = "https://gh-proxy.com/"


def platform_info() -> tuple[str, str, str]:
    """返回当前平台对应的 os、arch 与 MXU 资产平台标记。"""
    system = platform.system().lower()
    machine = platform.machine().lower()
    os_name = {"windows": "win", "darwin": "macos", "linux": "linux"}.get(system)
    if not os_name:
        sys.exit(f"不支持的操作系统：{system}")
    arch = "aarch64" if machine in ("arm64", "aarch64") else "x86_64"
    return os_name, arch, f"{os_name}-{arch}"


def latest_mxu_tag() -> str:
    """获取 MXU 最新正式版本号。"""
    url = f"https://api.github.com/repos/{MXU_REPO}/releases?per_page=30"
    req = urllib.request.Request(url, headers={"User-Agent": "MaaSilverPalace"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        releases = json.load(resp)
    for release in releases:
        tag = release.get("tag_name", "")
        if (
            not release.get("draft")
            and not release.get("prerelease")
            and re.fullmatch(r"v\d+\.\d+\.\d+", tag)
        ):
            return tag
    sys.exit("未找到 MXU 正式版本")


def download_file(url: str, dest: Path) -> None:
    """下载文件到指定路径，已存在则跳过。"""
    if dest.exists() and dest.stat().st_size > 0:
        print(f"使用已缓存文件：{dest.name}")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"下载 {url}")
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "MaaSilverPalace"})
    with urllib.request.urlopen(req, timeout=300) as resp, open(tmp, "wb") as f:
        shutil.copyfileobj(resp, f)
    tmp.replace(dest)


def mxu_executable(os_name: str) -> Path:
    """返回 UI 运行目录中 MXU 可执行文件的路径。"""
    if os_name == "win":
        return UI_DIR / "mxu.exe"
    if os_name == "macos":
        return UI_DIR / "mxu.app" / "Contents" / "MacOS" / "mxu"
    return UI_DIR / "mxu"


def prepare_mxu(os_name: str, tag: str) -> Path:
    """下载并解压 MXU，返回可执行文件路径。"""
    marker = UI_DIR / ".mxu-version"
    exe = mxu_executable(os_name)
    if marker.exists() and marker.read_text(encoding="utf-8").strip() == tag and exe.exists():
        print(f"已存在 MXU {tag}")
        return exe

    platform_tag = platform_info()[2]
    ext = "zip" if os_name == "win" else "tar.gz"
    asset = f"MXU-{platform_tag}-{tag}.{ext}"
    url = f"{GH_PROXY}https://github.com/{MXU_REPO}/releases/download/{tag}/{asset}"
    archive = CACHE_DIR / asset
    download_file(url, archive)

    try:
        if ext == "zip":
            with zipfile.ZipFile(archive) as zf:
                for member in zf.namelist():
                    if member.lower().endswith(".pdb"):
                        continue
                    zf.extract(member, UI_DIR)
        else:
            with tarfile.open(archive) as tf:
                try:
                    tf.extractall(UI_DIR, filter="data")
                except TypeError:
                    tf.extractall(UI_DIR)
    except PermissionError:
        sys.exit("MXU 正在运行，请先关闭后再试。")

    if os_name == "linux":
        exe.chmod(exe.stat().st_mode | 0o111)
    marker.write_text(tag, encoding="utf-8")
    return exe


def sync_runtime() -> None:
    """同步运行库、资源、Agent 与配置到 UI 运行目录。"""
    if not (DEPS_BIN / "MaaFramework.dll").exists() and not list(DEPS_BIN.glob("libMaaFramework*")):
        sys.exit(f"未找到 MaaFramework 运行库：{DEPS_BIN}")

    shutil.copytree(
        DEPS_BIN,
        UI_DIR / "maafw",
        ignore=shutil.ignore_patterns("*.node", "*MaaPiCli*"),
        dirs_exist_ok=True,
    )
    if DEPS_AGENT_BINARY.exists():
        shutil.copytree(
            DEPS_AGENT_BINARY, UI_DIR / "maafw" / "MaaAgentBinary", dirs_exist_ok=True
        )
    shutil.copytree(ASSETS_DIR / "resource", UI_DIR / "resource", dirs_exist_ok=True)
    shutil.copy2(ASSETS_DIR / "interface.json", UI_DIR / "interface.json")
    shutil.copytree(ROOT / "agent", UI_DIR / "agent", dirs_exist_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="下载并启动 MXU 图形界面")
    parser.add_argument("--prepare", action="store_true", help="仅准备运行目录，不启动界面")
    parser.add_argument("--version", help="指定 MXU 版本号，默认使用最新正式版")
    args = parser.parse_args()

    os_name = platform_info()[0]
    tag = args.version or latest_mxu_tag()
    print(f"MXU 版本：{tag}")
    exe = prepare_mxu(os_name, tag)
    sync_runtime()
    if args.prepare:
        print(f"已准备到 {UI_DIR}")
        return 0

    if os_name == "macos":
        cmd = ["open", str(UI_DIR / "mxu.app")]
    else:
        cmd = [str(exe)]
    return subprocess.run(cmd, cwd=UI_DIR).returncode


if __name__ == "__main__":
    raise SystemExit(main())
