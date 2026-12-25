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


def wait_for_status(cli, expected, timeout=15):
    target = "Status update: %s" % expected
    deadline = time.time() + timeout
    while True:
        r = subprocess.run(
            [cli, "status"], capture_output=True, text=True,
            encoding="utf-8", errors="replace",
        )
        out = (r.stdout or "").strip()
        if r.returncode == 0 and target in out:
            return True, out
        if time.time() >= deadline:
            return False, out
        time.sleep(2)


def main():
    cli = find_cli()
    if not cli:
        print("没有找到 warp-cli.exe：WARP 未安装（或已卸载），无需关闭。")
        return 0

    print("WARP 客户端:", cli)
    r = run_cli(cli, "disconnect")
    if r.returncode != 0:
        print("断开命令执行失败（退出码 %d），WARP 可能仍处于连接状态。" % r.returncode)
        return 1

    ok, out = wait_for_status(cli, "Disconnected")
    print("-" * 40)
    if out:
        print(out)
    print("-" * 40)
    if not ok:
        print("断开未确认成功：等待 15 秒后状态仍不是 Disconnected，请重试或检查 WARP 服务。")
        return 1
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
