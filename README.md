# WarpOneClick · WARP 一键开关

> **多花几百毫秒，换海外服务别老抽风。**

![Python](https://img.shields.io/badge/Python-3.8%2B-3776ab?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-2563eb?logo=windows&logoColor=white)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)
![Not a VPN](https://img.shields.io/badge/geo--unlock-no-red)

把 Cloudflare WARP 的下载、安装、连接、断开做成四个双击就能用的脚本。纯 Python 标准库，不装第三方包、不写死路径、仓库里没有任何账号或密钥。

---

## 为什么用它

直连海外站点和 API，很多时候不是打不开，而是**能开、但不好用**：页面加载到一半停住，请求偶尔超时，DNS 时不时给个不理想的地址。

WARP 会在本机加一块虚拟网卡，把外网流量和 DNS 查询加密后送进 Cloudflare 的边缘节点，再从 Cloudflare 出去。出口在 Cloudflare 自家网络里，路由和解析都更规矩，上面这些毛病通常会少很多。

代价很直接：**延迟会涨**。测试机把流量绕进隧道后，ping 百度从 17 ms 变成 450~483 ms，解析 baidu.com 从 88 ms 变成 1721 ms。所以它卖的不是速度，是“本来就连得上、但老抖”的服务用起来更省心。

## 它不做什么

- **不换区、不解锁**：出口节点由 Cloudflare 就近分配，不能选国家。流媒体区域限制、账号锁区这类事它办不了。
- **不是加速器**：延迟只会更高。打游戏、开会、语音请先关掉。
- **不让打不开的变成能打开**：这里只聊“已经能访问但容易抖”的服务怎么稳一点。
- **对国内站点不一定友好**：出口 IP 在海外，部分站点可能弹验证码或提示异地登录，网银、政务类网站建议先关掉。

---

## 四个脚本

| 文件 | 做什么 |
|---|---|
| `下载最新安装包.py` | 从 Cloudflare 官方地址拉取最新版 `.msi` 到脚本所在目录 |
| `安装.py` | 提权安装同目录下最新的 `.msi`，**推荐用它代替双击安装包** |
| `启用.py` | 注册（需要时自动做）并连接 WARP |
| `关闭.py` | 断开 WARP，恢复直连和原始 DNS |

另外两份文档：`介绍.md` 讲原理、手动命令和踩过的坑；`优缺点.md` 是完整的优缺点和实测数据。

仓库里**不放** `.msi` 和 `install.log`：安装包太大，随时能用脚本重新下载；安装日志会记下本机路径和机器信息，已经写进 `.gitignore`。

---

## 快速开始

1. 克隆或下载本仓库：`git clone https://github.com/Zeray-World/WarpOneClick.git`
2. 下载官方安装包：

```bat
python 下载最新安装包.py
```

3. 安装（会弹 UAC，点“是”，等进度条走完）：

```bat
python 安装.py
```

4. 连接：

```bat
python 启用.py
```

看到 `Status update: Connected` 就成了。重装后第一次用会自动补一个免费版设备注册。

5. 不用了：

```bat
python 关闭.py
```

看到 `Status update: Disconnected` 即断开。双击运行时结束前会停一下方便看输出；命令行里运行完直接退出。

---

## 实测参考

2026-12-18，Windows 11，家用 Wi-Fi，只跑过一次，看趋势就好：

| 项目 | 直连 | 经 WARP |
|---|---|---|
| 网关 192.168.1.1 | 1.2 ms | 1.2 ms（局域网不走隧道） |
| 223.5.5.5 | 11.5 ms | 366 ms |
| www.baidu.com | 17 ms | 452 ~ 483 ms |
| DNS 解析 baidu.com | 88 ms | 1721 ms |
| DNS 解析 taobao / github | 13 ms | 329 ms |
| 到 Cloudflare 节点 162.159.198.2 | 335 ms | — |

测的时候客户端自己报的网络质量是 `unstable`：到 Cloudflare 节点太远，一开隧道延迟就从十几毫秒涨到几百毫秒。

---

## 手动命令

不想用脚本，就在管理员终端直接敲 `warp-cli`（默认在 `C:\Program Files\Cloudflare\Cloudflare WARP\`）：

```bat
warp-cli status
warp-cli --accept-tos registration new
warp-cli connect
warp-cli disconnect
```

---

## 常见问题

**双击 `.msi` 报 2502 / 2503？**
安装包没坏，是安装器没提权，写不了 `C:\Windows\Installer\inprogressinstallinfo.ipi`。换 `安装.py`，或者在管理员终端里 `msiexec /i` 装。

**重装后 `connect` 说 `Registration Missing`？**
卸载会把设备注册一起删掉。跑一遍 `启用.py`，它会自动执行 `warp-cli --accept-tos registration new`。

**开了以后网页首次打开要卡一下？**
正常，DNS 解析变慢了，延迟也涨了。对延迟敏感时运行 `关闭.py`。

**重启后怎么自己又连上了？**
`connect` 会把 `always_on` 置成 true，重启或切 Wi-Fi 后可能自动重连。不用时先 `关闭.py` 再关机。

**怎么卸干净？**
`设置 → 应用 → 已安装的应用 → Cloudflare One Client → 卸载`。程序目录、配置、服务、虚拟网卡都会移除，DNS 回到路由器地址。`WarpJITSvc` 是 Windows 自带的 DirectX 组件，跟 Cloudflare 无关，别当成残留。

---

## 环境

- Windows 10 / 11 x64
- Python 3.8+（在 Windows 11 + Python 3.12 上验证过），安装时勾选 *Add python.exe to PATH*
- 安装需要管理员权限；下载安装包需要能访问 Cloudflare 官方地址

---

## 说明

- 个人整理的非官方脚本，和 Cloudflare, Inc. 没有关系；Cloudflare、WARP 等名称归各自所有者。
- 免费版没有带宽和可用性承诺，节点忙的时候一样会抖。
- 仓库里没有任何 token、API 密钥或账号信息。
