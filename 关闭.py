# -*- coding: utf-8 -*-
"""关闭 Cloudflare WARP：断开隧道，并取消“尽可能保持连接”。

用法:
    python 关闭.py

说明:
    - 执行 warp-cli disconnect 后，隧道断开，DNS 恢复为路由器/原始设置，
      同时 always_on 会被置为 false，重启后不会自动重连。
    - 服务仍在后台运行（但不转发流量），需要彻底移除请到
      “设置 -> 应用 -> 已安装的应用”里卸载 Cloudflare One Client。
"""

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


def main():
    cli = find_cli()
    if not cli:
        print("没有找到 warp-cli.exe：WARP 未安装（或已卸载），无需关闭。")
        return 0

    print("WARP 客户端:", cli)
    run_cli(cli, "disconnect")
    time.sleep(2)
    print("-" * 40)
    run_cli(cli, "status")
    print("-" * 40)
    print("已断开。当前 DNS 不再走 127.0.2.2，直连速度恢复正常。")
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
