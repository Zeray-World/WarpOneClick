# -*- coding: utf-8 -*-
"""启用 Cloudflare WARP：连接隧道，并开启“尽可能保持连接”（always on）。

用法:
    python 启用.py

说明:
    - 需要本机已安装 Cloudflare WARP / Cloudflare One Client；
      未安装时会提示用同目录下的 .msi 安装包进行安装。
    - 连接后所有外网流量和 DNS 都会经 WARP 隧道走到 Cloudflare 节点，
      如果节点较远，延迟可能明显升高；不想用的时候运行 关闭.py 即可。
"""

import glob
import os
import shutil
import subprocess
import sys
import time

CLI_CANDIDATES = [
    os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"),
                 "Cloudflare", "Cloudflare WARP", "warp-cli.exe"),
    os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
                 "Cloudflare", "Cloudflare WARP", "warp-cli.exe"),
]


def find_cli():
    for p in CLI_CANDIDATES:
        if os.path.isfile(p):
            return p
    return shutil.which("warp-cli")


def run_cli(cli, *args):
    print("> warp-cli %s" % " ".join(args))
    r = subprocess.run(
        [cli, *args], capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    out = (r.stdout or "").strip()
    err = (r.stderr or "").strip()
    if out:
        print(out)
    if err:
        print(err)
    return r


def find_msi():
    here = os.path.dirname(os.path.abspath(__file__))
    ms = sorted(glob.glob(os.path.join(here, "*.msi")), key=os.path.getmtime, reverse=True)
    return ms[0] if ms else None


def is_registered(cli):
    r = subprocess.run(
        [cli, "registration", "show"], capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    return r.returncode == 0


def main():
    cli = find_cli()
    if not cli:
        print("没有找到 warp-cli.exe：WARP 似乎还没安装。")
        msi = find_msi()
        if not msi:
            print("同目录下也没有 .msi 安装包，请先运行 下载最新安装包.py，")
            print("或到 https://1.1.1.1/ 手动下载安装。")
            return 1
        print("发现安装包:", msi)
        print("请先双击运行同目录下的 安装.py（会请求管理员权限完成安装），")
        print("安装完成后重新运行本脚本即可。")
        return 1

    print("WARP 客户端:", cli)
    if not is_registered(cli):
        print("检测到尚未注册设备（刚装好或刚重装），先创建免费版注册 ...")
        r = run_cli(cli, "--accept-tos", "registration", "new")
        if r.returncode != 0:
            print("注册失败，无法启用。")
            return 1
        time.sleep(2)

    run_cli(cli, "connect")
    time.sleep(3)
    print("-" * 40)
    run_cli(cli, "status")
    print("-" * 40)
    print("已请求启用。提示：启用后延迟可能升高；关闭请运行 关闭.py。")
    return 0


if __name__ == "__main__":
    code = 1
    try:
        code = main()
    except Exception as e:  # noqa: BLE001
        print("出错了: %s" % e)
    try:
        if sys.stdin and sys.stdin.isatty():
            input("按回车键退出 ...")
    except (EOFError, KeyboardInterrupt):
        pass
    sys.exit(code)
