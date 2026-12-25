"""CI 归档辅助脚本：解压 zip 与打包目录为 zip（保留 Unix 权限位与符号链接）。"""

import shutil
import stat
import sys
import zipfile
from pathlib import Path


def extract_zip(archive: str, dest: str, *members: str) -> None:
    """解压 zip 中指定成员（支持目录前缀与通配符），未指定时解压全部。"""
    dest_path = Path(dest)
    dest_path.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            if members and not any(
                info.filename == m
                or info.filename.startswith(m.rstrip("/") + "/")
                or Path(info.filename).match(m)
                for m in members
            ):
                continue
            zf.extract(info, dest_path)


def make_zip(src: str, out: str) -> None:
    """把目录打包为 zip，保留 Unix 权限位与符号链接。"""
    src_path = Path(src)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path in sorted(src_path.rglob("*")):
            rel = path.relative_to(src_path).as_posix()
            if path.is_symlink():
                info = zipfile.ZipInfo(rel)
                info.create_system = 3
                info.external_attr = (stat.S_IFLNK | 0o777) << 16
                zf.writestr(info, path.readlink().as_posix())
            elif path.is_file():
                mode = stat.S_IMODE(path.stat().st_mode)
                info = zipfile.ZipInfo.from_file(path, rel)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = (stat.S_IFREG | mode) << 16
                with open(path, "rb") as src_file, zf.open(info, "w") as dst_file:
                    shutil.copyfileobj(src_file, dst_file, 1024 * 1024)


if __name__ == "__main__":
    command = sys.argv[1]
    if command == "extract":
        extract_zip(sys.argv[2], sys.argv[3], *sys.argv[4:])
    elif command == "zip":
        make_zip(sys.argv[2], sys.argv[3])
    else:
        sys.exit(f"unknown command: {command}")
