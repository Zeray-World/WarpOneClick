# -*- coding: utf-8 -*-
"""安装 Cloudflare WARP：用管理员权限（UAC）运行同目录下的 .msi 安装包。

用法:
    python 安装.py      （推荐直接双击）

为什么需要它:
    直接双击 .msi、或在普通权限进程里调用 msiexec 时，客户端进程没有权限写
    C:\\Windows\\Installer\\inprogressinstallinfo.ipi，安装会在最后一步报
    “error code 2503 / 2502”。本脚本通过 UAC 提权后再调用 msiexec，就能正常安装。

说明:
    - 运行后会弹出 UAC 窗口，点“是”即可，期间有安装进度条。
    - 安装完成后 WARP 默认是断开状态；要联网请再运行 启用.py。
"""

import ctypes
import ctypes.wintypes as wt
import glob
import os
import shutil
import sys
import time

CLI_CANDIDATES = [
    os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"),
                 "Cloudflare", "Cloudflare WARP", "warp-cli.exe"),
    os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
                 "Cloudflare", "Cloudflare WARP", "warp-cli.exe"),
]

SEE_MASK_NOCLOSEPROCESS = 0x00000040
SW_SHOWNORMAL = 1
INFINITE = 0xFFFFFFFF
ERROR_CANCELLED = 1223


class SHELLEXECUTEINFOW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wt.DWORD),
        ("fMask", ctypes.c_ulong),
        ("hwnd", wt.HWND),
        ("lpVerb", wt.LPCWSTR),
        ("lpFile", wt.LPCWSTR),
        ("lpParameters", wt.LPCWSTR),
        ("lpDirectory", wt.LPCWSTR),
        ("nShow", ctypes.c_int),
        ("hInstApp", wt.HINSTANCE),
        ("lpIDList", ctypes.c_void_p),
        ("lpClass", wt.LPCWSTR),
        ("hkeyClass", wt.HKEY),
        ("dwHotKey", wt.DWORD),
        ("hIcon", wt.HANDLE),
        ("hProcess", wt.HANDLE),
    ]


def find_cli():
    for p in CLI_CANDIDATES:
        if os.path.isfile(p):
            return p
    return shutil.which("warp-cli")


def find_msi():
    here = os.path.dirname(os.path.abspath(__file__))
    ms = sorted(glob.glob(os.path.join(here, "*.msi")), key=os.path.getmtime, reverse=True)
    return ms[0] if ms else None


def run_elevated(msi, log_path):
    """ShellExecuteExW + runas 启动提权后的 msiexec，并等待进程结束。"""
    params = '/i "%s" /passive /norestart /l*v "%s"' % (msi, log_path)
    sei = SHELLEXECUTEINFOW()
    sei.cbSize = ctypes.sizeof(SHELLEXECUTEINFOW)
    sei.fMask = SEE_MASK_NOCLOSEPROCESS
    sei.lpVerb = "runas"
    sei.lpFile = "msiexec.exe"
    sei.lpParameters = params
    sei.lpDirectory = os.path.dirname(msi)
    sei.nShow = SW_SHOWNORMAL

    ok = ctypes.windll.shell32.ShellExecuteExW(ctypes.byref(sei))
    if not ok:
        err = ctypes.GetLastError()
        if err == ERROR_CANCELLED:
            print("已取消 UAC 提权，安装未进行。")
            return None
        print("启动安装程序失败，Win32 错误码: %d" % err)
        return 1

    kernel32 = ctypes.windll.kernel32
    kernel32.WaitForSingleObject(sei.hProcess, INFINITE)
    code = wt.DWORD()
    kernel32.GetExitCodeProcess(sei.hProcess, ctypes.byref(code))
    kernel32.CloseHandle(sei.hProcess)
    return code.value


def main():
    if find_cli():
        print("WARP 已经安装过了，无需重复安装。要联网请运行 启用.py。")
        return 0

    msi = find_msi()
    if not msi:
        print("同目录下没有找到 .msi 安装包，请先运行 下载最新安装包.py。")
        return 1

    log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "install.log")
    print("安装包:", msi)
    print("即将请求管理员权限安装，请在弹出的 UAC 窗口点“是” ...")
    code = run_elevated(msi, log_path)

    if code is None:
        return 1
    print("安装程序退出码:", code)

    time.sleep(2)
    if find_cli():
        print("安装成功: " + find_cli())
        print("当前 WARP 为断开状态，运行 启用.py 即可连接。")
        return 0

    print("安装未成功。可查看日志定位原因:", log_path)
    if code not in (0, 3010):
        print("提示: 若退出码是 1603，请把 install.log 发给助手排查。")
    return 1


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
