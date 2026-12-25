# -*- coding: utf-8 -*-
"""下载最新版 Cloudflare WARP（Cloudflare One Client）Windows 安装包到本脚本所在目录。

用法:
    python 下载最新安装包.py

说明:
    - 走 Cloudflare 官方地址 https://downloads.cloudflareclient.com/v1/download/windows/ga，
      该地址会 302 到当前最新版本。
    - 只依赖 Python 标准库（urllib），会自动跟随系统代理设置。
    - 下载完成后在同目录生成 Cloudflare_WARP_<版本号>.msi。
"""

import os
import re
import sys
import time
import urllib.parse
import urllib.request

URL = "https://downloads.cloudflareclient.com/v1/download/windows/ga"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHUNK = 256 * 1024
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def pick_filename(final_url, headers):
    """优先用 Content-Disposition 里的文件名，否则按版本号拼。"""
    cd = headers.get("Content-Disposition", "") or ""
    m = re.search(r"filename\*?=(?:UTF-8'')?\"?([^\";]+)\"?", cd, re.I)
    if m:
        return os.path.basename(urllib.parse.unquote(m.group(1)))
    m = re.search(r"/version/([0-9][0-9.]*)", final_url or "")
    version = m.group(1).rstrip(".") if m else "latest"
    return "Cloudflare_WARP_%s.msi" % version


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return "%.1f %s" % (n, unit)
        n /= 1024.0


def main():
    print("获取最新版本信息 ...")
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        final_url = resp.geturl()
        headers = resp.headers
        filename = pick_filename(final_url, headers)
        total = int(headers.get("Content-Length") or 0)
        print("版本地址:", final_url)
        print("保存文件名:", filename)
        print("文件大小: %s" % (human(total) if total else "未知"))

        target = os.path.join(BASE_DIR, filename)
        part = target + ".part"
        done = 0
        start = time.time()
        last = 0.0
        with open(part, "wb") as f:
            while True:
                buf = resp.read(CHUNK)
                if not buf:
                    break
                f.write(buf)
                done += len(buf)
                now = time.time()
                if now - last >= 0.3:
                    last = now
                    speed = done / max(now - start, 0.001)
                    if total:
                        msg = "\r下载中 %5.1f%%  %s / %s  %s/s" % (
                            done * 100.0 / total, human(done), human(total), human(speed))
                    else:
                        msg = "\r下载中 %s  %s/s" % (human(done), human(speed))
                    sys.stdout.write(msg)
                    sys.stdout.flush()
    sys.stdout.write("\r" + " " * 70 + "\r")

    if total and done != total:
        try:
            os.remove(part)
        except OSError:
            pass
        raise RuntimeError(
            "下载不完整：实际下载 %d 字节，与 Content-Length %d 不一致，"
            "已丢弃临时文件，未覆盖目标安装包" % (done, total)
        )
    os.replace(part, target)
    print("下载完成: %s (%s)" % (target, human(os.path.getsize(target))))
    time.sleep(0.3)


def pause():
    """双击运行时暂停一下，避免窗口一闪而过；非交互环境直接跳过。"""
    try:
        if sys.stdin and sys.stdin.isatty():
            input("按回车键退出 ...")
    except (EOFError, KeyboardInterrupt):
        pass


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        print("\n下载失败: %s" % e)
        pause()
        sys.exit(1)
    pause()
