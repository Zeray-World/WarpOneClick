# WARP 一键脚本（Windows）

> 用一点延迟，换海外服务少抽风。

把 Cloudflare WARP（现名 Cloudflare One Client）的安装、启用、关闭、更新做成几个双击就能用的 Python 脚本。只依赖 Python 标准库：无第三方包、无硬编码路径、无内置任何账号或密钥。

## 它解决什么问题

直连一些海外站点和 API 时，常常是“能打开但不好用”：页面加载到一半卡住、请求偶发超时、DNS 偶尔解析到不理想的地址。

WARP 会在本机建一块虚拟网卡，把外网流量和 DNS 查询加密后送进 Cloudflare 的边缘节点，再由 Cloudflare 出去访问目标。出口落在 Cloudflare 自己的网络里，路由和 DNS 都更“规矩”，上面这类小毛病通常会少一些。

代价是**延迟明显上升**。实测把流量绕进隧道后，访问百度的延迟从十几毫秒涨到四百多毫秒，DNS 解析也变慢。所以它换来的不是速度，而是“原本就能访问、但直连不稳”的服务用起来更省心。

## 它不是什么

- **不是换区解锁型 VPN**：不能自选国家或地区，出口节点由 Cloudflare 就近分配；流媒体区域限制、账号锁区这类需求它解决不了。
- **不是加速器**：延迟通常更高。打游戏、视频会议、实时语音请先关掉。
- **不是绕过网络限制的工具**：本项目只讨论让已经能访问但容易抖动的服务更稳定，不承诺让打不开的服务变得可访问。
- **对国内服务不一定友好**：出口 IP 在海外，部分国内站点可能弹验证码，或触发异地登录提示；网银、政务类网站建议关闭后再用。

## 功能

- **一键安装**：通过 UAC 提权调用 `msiexec`，避开直接双击 `.msi` 时常见的 2502 / 2503 错误。
- **一键启用**：自动检测设备是否已注册，未注册时先创建免费版注册，再连接隧道。
- **一键关闭**：断开隧道，直连速度和原始 DNS 随即恢复。
- **自动获取最新安装包**：从 Cloudflare 官方下载地址拉取最新版 `.msi` 到脚本所在目录。
- **纯标准库、路径自适应**：不依赖固定盘符、用户名或已装软件版本。

## 文件清单

| 文件 | 作用 |
|---|---|
| `下载最新安装包.py` | 从 Cloudflare 官方地址下载最新版 Windows 安装包 |
| `安装.py` | 提权安装同目录下最新的 `.msi`（推荐用它安装） |
| `启用.py` | 注册（如需要）并连接 WARP |
| `关闭.py` | 断开 WARP，恢复直连 |
| `介绍.md` | WARP 是什么、底层原理、手动命令、踩坑记录 |
| `优缺点.md` | 优缺点与实测数据 |

仓库不包含安装包和安装日志：`.msi` 体积大且可随时用脚本重新下载；`install.log` 会记录本机路径和机器信息，已在 `.gitignore` 中排除。

## 环境要求

- Windows 10 / 11 x64
- Python 3.8 及以上（已在 Python 3.12 / Windows 11 上验证），安装 Python 时勾选 *Add python.exe to PATH*
- 安装需要管理员权限，会弹出 UAC 窗口
- 当前网络能访问 Cloudflare 官方下载地址

## 快速开始

1. 获取代码：`git clone https://github.com/Zeray-World/WARP-OneClick.git`，或直接下载本仓库压缩包。
2. 下载官方安装包：

   ```bat
   python 下载最新安装包.py
   ```

3. 安装客户端：

   ```bat
   python 安装.py
   ```

   也可以直接双击 `安装.py`。弹出 UAC 时点“是”，等待进度条走完。

4. 启用：

   ```bat
   python 启用.py
   ```

   看到 `Status update: Connected` 即已连上。首次使用会自动创建免费版设备注册。

5. 不用时关闭：

   ```bat
   python 关闭.py
   ```

   看到 `Status update: Disconnected` 即已断开。双击运行会在结束前暂停，方便查看输出；命令行运行则直接退出。

## 实测参考

以下是开发机在 2026-12-18、Windows 11、家用 Wi-Fi 下的一次测量，只说明“延迟会升高、部分海外服务更稳”这个趋势，不代表你的网络也一定是这些数值：

| 项目 | 直连 | 经 WARP |
|---|---|---|
| 网关 192.168.1.1 | 1.2 ms | 1.2 ms（局域网不走隧道） |
| 223.5.5.5 | 11.5 ms | 366 ms |
| www.baidu.com | 17 ms | 452 ~ 483 ms |
| DNS 解析 baidu.com | 88 ms | 1721 ms |
| DNS 解析 taobao / github | 13 ms | 329 ms |
| 测试机到 Cloudflare 节点 162.159.198.2 | 335 ms | — |

测试期间客户端上报的网络质量为 `unstable`。也就是说，当时当地到 Cloudflare 节点较远，隧道一开延迟就从十几毫秒涨到数百毫秒。更完整的分析见 [`优缺点.md`](优缺点.md)。

## 手动命令

不想用脚本时，在管理员终端里直接操作 `warp-cli`（通常位于 `C:\Program Files\Cloudflare\Cloudflare WARP\`）：

```bat
warp-cli status
warp-cli --accept-tos registration new
warp-cli connect
warp-cli disconnect
```

## 常见问题

**双击 `.msi` 报 error code 2503 / 2502？**

不是安装包坏了。双击时安装器没有提权，写不了 `C:\Windows\Installer\inprogressinstallinfo.ipi`。改用 `安装.py`，或在管理员终端里用 `msiexec /i` 安装。

**重装后 `connect` 提示 `Unable / Registration Missing`？**

卸载会一并删掉设备注册。运行 `启用.py` 会自动补上 `warp-cli --accept-tos registration new`，也可以手动执行这一条。

**开了之后延迟变高、网页首次打开卡一下？**

正常现象。隧道把流量绕到了较远的 Cloudflare 节点，DNS 解析也变慢。对延迟敏感的场景运行 `关闭.py` 即可。

**重启后自己又连上了？**

`connect` 会把 `always_on` 置为 true，重启或切换 Wi-Fi 后可能自动重连。不用时先运行 `关闭.py` 再关机。

**怎么彻底卸载？**

`设置 → 应用 → 已安装的应用 → Cloudflare One Client → 卸载`，需要管理员同意 UAC。卸载会移除程序目录、配置、服务和虚拟网卡，DNS 恢复为路由器地址。`WarpJITSvc` 是 Windows 自带的 DirectX 组件，与 Cloudflare 无关，不要当成残留。

## 说明

- 本项目是个人整理的非官方脚本，与 Cloudflare, Inc. 没有关联；Cloudflare、WARP 等名称归其各自所有者。
- 脚本按现状提供，免费版 WARP 没有带宽或可用性承诺，节点繁忙时体验会波动。
- 仓库内没有任何 token、API 密钥或账号信息。
