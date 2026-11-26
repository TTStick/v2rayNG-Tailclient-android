<p align="center">
  <img src="docs/images/app-icon.png" width="104" alt="v2rayNG × Tailscale" />
</p>

<h1 align="center">v2rayNG × Tailscale</h1>

<p align="center">
  <b>一个 VPN，同时做代理和 Tailscale 组网</b><br/>
  在 v2rayNG 的软件架子上嵌入用户态 Tailscale，登录、设备列表、Exit Node 全部收进侧边栏。
</p>

<p align="center">
  <img alt="Android 7.0+" src="docs/images/badges/android.svg" />
  <img alt="arm64-v8a" src="docs/images/badges/abi.svg" />
  <img alt="v2rayNG 2.4.2" src="docs/images/badges/v2rayng.svg" />
  <img alt="Tailscale tsnet 1.107" src="docs/images/badges/tailscale.svg" />
  <img alt="GPL-3.0" src="docs/images/badges/license.svg" />
</p>

<p align="center">
  <a href="https://github.com/TTStick/v2rayNG-Tailclient-android/releases/download/v2.4.2-ts/v2rayNG-tailscale-2.4.2-ts-arm64.apk"><b>⬇️ 下载 APK（arm64，debug 签名）</b></a>
  &nbsp;·&nbsp;
  <a href="README.md">使用说明</a>
  &nbsp;·&nbsp;
  <a href="build-native.sh">原生库构建脚本</a>
</p>

<p align="center">
  <sub>基于 <a href="https://github.com/2dust/v2rayNG">v2rayNG 2.4.2</a>（GPL-3.0）改造 · Tailscale 通过官方 <a href="https://pkg.go.dev/tailscale.com/tsnet">tsnet</a>（BSD-3-Clause）集成 · Xray 由 <a href="https://github.com/2dust/AndroidLibXrayLite">AndroidLibXrayLite</a> 构建</sub>
</p>

> [!IMPORTANT]
> **代码来源**：Android App 基于 **v2rayNG 2.4.2** 源码改造；Tailscale 使用官方 **tsnet** 库，仅参考了 **tailscale-android** 的 Android 适配方式（未复用其 UI/AAR）；Xray 来自 **AndroidLibXrayLite / Xray-core**；tun2socks 来自 **hev-socks5-tunnel**。每个文件的「原样 / 修改 / 新增」边界与版本/提交见下方 [代码来源与改造范围](#代码来源与改造范围)。

> **仓库布局**：GitHub 仓库根目录就是 v2rayNG fork，Android 源码在 `V2rayNG/`；本地开发工作区里对应 `v2rayNG-master/V2rayNG/`。下文路径以 GitHub 仓库根目录为准。

---

**目录**：[一眼看懂](#一眼看懂) · [代码来源](#代码来源与改造范围) · [为什么不是装两个 App](#为什么不是装两个-app) · [整体架构](#整体架构) · [分流流程](#一次访问如何分流) · [功能清单](#功能清单) · [快速开始](#快速开始) · [实测验证](#实测验证) · [构建](#构建) · [项目结构](#项目结构) · [常见问题](#常见问题) · [踩坑记录](#实现踩坑记录) · [许可](#许可与声明)

---

## 一眼看懂

| 侧边栏新增入口 | 登录后：设备列表 / 出口节点 | VPN 开启时访问 MagicDNS |
| :---: | :---: | :---: |
| <img src="docs/images/screens/01-sidebar.png" width="250" alt="侧边栏 Tailscale 入口" /> | <img src="docs/images/screens/03-tailscale-running.png" width="250" alt="Tailscale 运行状态与设备列表" /> | <img src="docs/images/screens/04-magicdns.png" width="250" alt="MagicDNS 访问" /> |
| Tailscale 与订阅、路由、设置并列 | Running、账号、100.64.x、在线设备 | `testpeer.test.local:8081` 直接打开 |

> 截图为中文界面，测试环境是本地 Headscale（账号 `test`，节点 `testpeer`）。官方 Tailscale 的界面和交互一致。

---

## 代码来源与改造范围

本项目**不是**从零写的，也**不是** Tailscale 或 v2rayNG 的官方发行版。它是一个基于 v2rayNG 源码的改造项目，上游代码、第三方库和自己新增的代码边界如下。

### 上游来源（版本 / 提交）

| 组件 | 上游仓库 | 版本 / 提交 | 许可证 | 使用方式 |
| --- | --- | --- | --- | --- |
| **v2rayNG** | [2dust/v2rayNG](https://github.com/2dust/v2rayNG) | 本仓库即其 fork；改造基于 fork HEAD `8b4e966`（versionName `2.4.2` / versionCode `762`，含上游 Fix #6532）；上游 tag `2.4.2` 对应提交 `99a9106` | GPL-3.0 | 整个 Android App 的基础源码，保留上游 git 历史 |
| **Tailscale tsnet** | [tailscale/tailscale](https://github.com/tailscale/tailscale) | `tailscale.com v1.107.0-pre.0.20261124123425-6dce0b211825` | BSD-3-Clause | Go 库；`libtailnet` 通过它实现用户态节点 |
| **tailscale-android** | [tailscale/tailscale-android](https://github.com/tailscale/tailscale-android) | `main` 分支快照（下载于 2026-11-26；Go 依赖版本见 `go.mod`） | BSD-3-Clause | 仅作 Android 适配参考；**未编译、未复用其 UI/AAR** |
| **AndroidLibXrayLite** | [2dust/AndroidLibXrayLite](https://github.com/2dust/AndroidLibXrayLite) | `e23aca42e775ea9c31dc4e37a3472927caa3b9cf` | LGPL-3.0 | 提供 Xray 的 Go 源码/AAR 构建入口 |
| **Xray-core** | [XTLS/Xray-core](https://github.com/XTLS/Xray-core) | `v1.260327.1-0.20261109052709-676eaf66f8f0` | MPL-2.0 | 经 AndroidLibXrayLite 编译进 `libv2ray.aar` |
| **hev-socks5-tunnel** | [heiher/hev-socks5-tunnel](https://github.com/heiher/hev-socks5-tunnel) | `75dbc1e9ace6c70d3d1b94df7c283efe1de7effc` | MIT | 编译为 `libhev-socks5-tunnel.so`（tun2socks） |
| **gomobile / x/mobile** | [golang/mobile](https://github.com/golang/mobile) | `v0.0.0-20261011034528-197770444867` | BSD-3-Clause | 生成合并 AAR 的 `libgojni.so` 与 Java 绑定 |
| **geoip-only-cn-private.dat** | [Loyalsoldier/geoip](https://github.com/Loyalsoldier/geoip) releases | 2026-11 发布文件 | 见上游仓库/数据说明 | 放入 app assets，避免首次运行缺规则文件 |

> `libv2ray.aar` **不是**从网上下载的成品：它由本项目的 `builddeps/src/combined`（AndroidLibXrayLite 的 Xray Go 源码 + 新增的 `tsbridge`）通过一次 `gomobile bind` 生成。详见 `build-native.sh`。
>
> `V2rayNG/app/libs/arm64-v8a/*.so` 同样是从 hev 源码现场编译，不是预编译二进制。
>
> AAR 内还包含 AndroidLibXrayLite 提供的 `assets/geoip.dat`、`assets/geosite.dat`；app 额外放入的 `geoip-only-cn-private.dat` 来自 Loyalsoldier/geoip 的发布文件。
>
> 仓库根目录就是 v2rayNG fork（保留上游 git 历史）；本仓库另保留 `tailscale-android-main/` 快照，并以 git submodule 引用 `AndroidLibXrayLite/`、`hev-socks5-tunnel/`。`builddeps/src/AndroidLibXrayLite/` 是固定提交的源码副本（含 assets），用于离线重建 AAR。所有上游文件保留原版权与许可证。

### 上游代码的改造边界

**原样保留（未改逻辑）**

- v2rayNG 的服务器/订阅管理、导入导出、测速、Xray 配置生成框架、原有的代理/分流/分应用/路由设置等。
- v2rayNG 的 UI 框架、主题、Compose 组件、MMKV 存储、通知/服务生命周期（除下表列出的文件）。
- `tailscale-android-main/android/` 下的官方客户端代码只作为参考，未参与编译。

**移除的上游功能**

- root 模式：`CoreRootService`、`root/` 包（RootManager / RootShell / RootProxyManager / RootLanSharing / RootProcessRunner）
- root 局域网 / Wi-Fi 热点 / USB 共享
- 相关设置开关、字符串、manifest 声明、单元测试，以及 `libhevsockstun.so` 与 root 版 hev 可执行文件构建

**修改过的上游文件**

> 下表 `V2rayNG/...` 均相对仓库根目录。

| 文件 | 改动 |
| --- | --- |
| `V2rayNG/app/build.gradle.kts` | `versionName = "2.4.2-ts"`；ABI 先只保留 arm64；引用 `libs/` 下的 AAR/so |
| `V2rayNG/app/src/main/AndroidManifest.xml` | 注册 `TailscaleActivity` 与 `TailscaleService` |
| `V2rayNG/app/src/main/java/com/v2ray/ang/AppConfig.kt` | 新增 Tailscale 的 PREF key、tag、端口、网段常量 |
| `V2rayNG/app/src/main/java/com/v2ray/ang/handler/SettingsManager.kt` | 新增 Tailscale 设置读取；修正 MagicDNS 域名数组解析 |
| `V2rayNG/app/src/main/java/com/v2ray/ang/core/CoreConfigManager.kt` | 新增 `configureTailscale()`：注入 socks 出口、IP/域名规则、DNS server、端口 53 劫持 |
| `V2rayNG/app/src/main/java/com/v2ray/ang/service/CoreVpnService.kt` | bypass-LAN 模式下补 `100.64.0.0/10`、`fd7a:115c:a1e0::/48` 路由 |
| `V2rayNG/app/src/main/java/com/v2ray/ang/receiver/BootReceiver.kt` | 开机时按需启动 `TailscaleService` |
| `V2rayNG/app/src/main/java/com/v2ray/ang/ui/main/MainDrawer.kt`、`MainActivity.kt` | 侧边栏 Tailscale 入口与导航 |
| `V2rayNG/app/src/main/java/com/v2ray/ang/enums/NotificationChannelType.kt` | 新增 Tailscale 通知渠道 |
| `V2rayNG/app/src/main/res/values*/strings.xml`、`drawable/ic_tailscale_24dp.xml` | 中英文文案、图标 |
| `V2rayNG/settings.gradle.kts`、`V2rayNG/gradle/wrapper/gradle-wrapper.properties` | 国内 Maven / Gradle 镜像（构建便利，非功能逻辑） |
| `compile-hevtun.sh` | 允许通过 `ABIS` 环境变量选择 ABI |

**本项目新增的文件**

| 路径 | 说明 |
| --- | --- |
| `V2rayNG/app/src/main/java/com/v2ray/ang/tailscale/TailscaleManager.kt` | 单例：管理 Go Bridge、SOCKS/DNS 端口、设置、状态刷新 |
| `V2rayNG/app/src/main/java/com/v2ray/ang/tailscale/TailscaleModels.kt` | 解析 tsnet status JSON（设备/账号/Exit Node） |
| `V2rayNG/app/src/main/java/com/v2ray/ang/service/TailscaleService.kt` | 前台服务：启动桥接、5 秒同步状态、通知、开机恢复 |
| `V2rayNG/app/src/main/java/com/v2ray/ang/ui/tailscale/TailscaleActivity.kt` | Tailscale 页面：登录/设备列表/Exit Node/高级设置/日志 |
| `V2rayNG/app/src/debug/java/com/v2ray/ang/debug/TailscaleDebugReceiver.kt`、`V2rayNG/app/src/debug/AndroidManifest.xml` | **仅 debug**：测试时写入控制服务器/Auth Key；release 不包含 |
| `tailscale-android-main/libtailnet/tsbridge.go` | 新增 Go 桥接：登录/状态/SOCKS5(TCP+UDP)/DNS/ExitNode/Ping |
| `tailscale-android-main/libtailnet/interfaces.go` | Android netlink 受限时，把 Kotlin 采集的网卡 JSON 交给 netmon（接口 JSON 格式参考 tailscale-android 的 `libtailscale/ifaceparse`，BSD-3-Clause） |
| `tailscale-android-main/libtailnet/tsbridge_test.go` | 桥接生命周期测试（非 App 组件） |
| `tailscale-android-main/cmd/testpeer/main.go` | 本地测试 tailnet 节点（非 App 组件） |
| `builddeps/src/combined/**` | 合并构建模块：Xray Go 源码 + tsbridge，供 gomobile bind |
| `build-native.sh` | 原生库与合并 AAR 的构建脚本 |
| `docs/**` | README 图表、截图、徽章（本项目自制）；`app-icon.png` 取自 v2rayNG 的 launcher 资源（GPL-3.0） |

### 构建产物（非上游下载）

| 产物 | 生成方式 |
| --- | --- |
| `V2rayNG/app/libs/libv2ray.aar` | `builddeps/src/combined` 经 `gomobile bind` 生成，内含 Xray + tsbridge + 一个 `libgojni.so` |
| `V2rayNG/app/libs/arm64-v8a/libhev-socks5-tunnel.so` | `compile-hevtun.sh` + NDK 从 hev 源码编译 |
| [GitHub Releases 附件](https://github.com/TTStick/v2rayNG-Tailclient-android/releases/tag/v2.4.2-ts) | 由 `V2rayNG/app/build/.../v2rayNG_2.4.2-ts_arm64-v8a.apk` 上传；源码仓库不存 APK |

**测试工具（不参与 APK）**

- Headscale `v0.29.7`：测试时从 [juanfont/headscale](https://github.com/juanfont/headscale) 下载，二进制较大，**未随仓库提交**；需要时可自行下载。
- `builddeps/test_socks.py`、`builddeps/uihelper.py`：本项目写的测试辅助脚本。
- `builddeps/src/AndroidLibXrayLite/`：上游 Go 源码的本地副本（固定提交），用于重建 AAR。

### 版权与许可证

| 部分 | 许可证 |
| --- | --- |
| 本仓库对 v2rayNG 的修改、新增 Kotlin/Go 代码、文档与图表 | GPL-3.0（作为 v2rayNG 衍生作品） |
| v2rayNG 原始代码 | GPL-3.0 |
| Tailscale / tsnet / tailscale-android | BSD-3-Clause |
| AndroidLibXrayLite | LGPL-3.0 |
| Xray-core | MPL-2.0 |
| hev-socks5-tunnel | MIT |
| gomobile / x/mobile | BSD-3-Clause |

分发 APK 或再发行时，请同时满足 GPL-3.0 的源码提供义务，以及 LGPL-3.0 / MPL-2.0 / BSD-3-Clause / MIT 的声明与再链接要求。所有上游版权归其原作者所有。

---

## 为什么不是「装两个 App」

Android 同一时间只允许一个 `VpnService` 生效。官方 Tailscale 和 v2rayNG 都要建 VPN，只能互相抢占。

| 方案 | 结果 |
| --- | --- |
| 两个 VpnService 同时开 | ❌ 系统只保留后建立的那个 |
| 官方 Tailscale App + v2rayNG | ❌ 来回踢 VPN，代理和组网不能共存 |
| **本方案：v2rayNG 独占 TUN + Tailscale 用户态 (tsnet)** | ✅ 同一进程内分流，互不抢 VPN |

本方案里 **Tailscale 不创建 TUN**，而是作为一个 Go 用户态节点运行，向 Xray 暴露本地 SOCKS5 / DNS。Xray 按目标决定：tailnet 流量交给它，其余流量继续走原来的代理规则。

---

## 整体架构

<p align="center">
  <img src="docs/images/diagrams/architecture.png" width="100%" alt="整体架构" />
</p>

要点：

- **唯一 TUN**：Android 侧只有 v2rayNG 一个 `VpnService`，TUN → hev-socks5-tunnel → Xray。
- **一次分流**：Xray 命中 `100.64.0.0/10`、`fd7a:115c:a1e0::/48`、`*.ts.net` 或当前 tailnet 的 MagicDNS 域名时，转到 `socks 127.0.0.1:11808`；其余流量走原来的代理出口。
- **Tailscale 用户态**：tsnet 负责登录、设备状态、WireGuard/DERP、SOCKS5、MagicDNS DNS（`127.0.0.1:15353`）和 Exit Node，不接管系统路由。
- **控制平面**：默认官方 controlplane，也支持自建 Headscale。

---

## 一次访问如何分流

<p align="center">
  <img src="docs/images/diagrams/flow.png" width="100%" alt="分流流程" />
</p>

| 目标 | 命中规则 | 走的路径 |
| --- | --- | --- |
| `100.64.0.1`、`*.ts.net`、`test.local` | ① IP / 域名 | Xray socks 出口 → tsnet → tailnet 设备 |
| 任意 DNS 查询的 53 端口 | ② 端口 53 | Xray DNS 模块 → `127.0.0.1:15353` → MagicDNS |
| `baidu.com` 等普通目标 | ③ 其余 | 原来的 VMess / VLESS / SS / Trojan 代理 |

生成的 Xray 配置长这样（由 `CoreConfigManager.configureTailscale()` 自动注入）：

```jsonc
{
  "outbounds": [
    { "tag": "tailscale", "protocol": "socks",
      "settings": { "address": "127.0.0.1", "port": 11808 } }
  ],
  "routing": {
    "rules": [
      { "ip": ["100.64.0.0/10", "fd7a:115c:a1e0::/48", "100.100.100.100/32"],
        "outboundTag": "tailscale" },
      { "domain": ["domain:ts.net", "domain:test.local", "full:testpeer.test.local"],
        "outboundTag": "tailscale" }
    ]
  },
  "dns": {
    "servers": [
      { "address": "127.0.0.1", "port": 15353,
        "domains": ["domain:ts.net", "domain:test.local", "full:testpeer.test.local"],
        "skipFallback": true }
    ]
  }
}
```

> 域名列表由当前 tailnet 的 MagicDNS 后缀和所有 peer 名字动态生成；换 tailnet、加设备后会自动更新（`TailscaleService` 每 5 秒同步一次）。

---

## 功能清单

| 能力 | 状态 | 说明 |
| :--- | :---: | :--- |
| 代理 + Tailscale 同时工作 | ✅ | 一个 VPN、一次分流 |
| 官方 Tailscale 登录 | ✅ | 浏览器登录 URL、Auth Key |
| 自建 Headscale | ✅ | 高级 → 控制服务器 |
| 账号 / 在线状态 / 设备列表 | ✅ | 名称、OS、IP、流量、在线状态、Exit Node 标记 |
| MagicDNS | ✅ | 自定义 tailnet 后缀、peer 短名/FQDN |
| Exit Node 选择 | ✅ | 选择后 tailnet 路由走该节点 |
| 接受子网路由 | ✅ | `RouteAll` |
| 全部流量走 Tailscale | ✅ | 需 Exit Node；外网绕过 Xray |
| 开机自启 | ✅ | 若已启用，随系统启动前台服务 |
| 桥接日志 | ✅ | 高级 → Bridge logs |
| 别人主动连手机 / ICMP / Taildrop | ❌ | 用户态 tsnet 不支持 |
| 自定义配置 profile 自动注入 | ❌ | 仅标准 profile 会自动加 tailscale 路由 |

> **Root 功能已移除**：本版本删除了 v2rayNG 原有的 root 模式、root 热点/USB 共享、`su` 检测及相关 iptables 透明代理代码，不再包含 `libhevsockstun.so`。只保留标准 VpnService 与本地代理模式。

---

## 快速开始

### 1. 安装

从 [Releases](https://github.com/TTStick/v2rayNG-Tailclient-android/releases/tag/v2.4.2-ts) 下载 APK，或：

```bash
curl -L -o v2rayNG-tailscale-2.4.2-ts-arm64.apk \
  https://github.com/TTStick/v2rayNG-Tailclient-android/releases/download/v2.4.2-ts/v2rayNG-tailscale-2.4.2-ts-arm64.apk

adb install -r v2rayNG-tailscale-2.4.2-ts-arm64.apk
```

APK 为 **debug 签名**，仅用于测试；正式分发请用你自己的 keystore 重新签名。
包名仍是 `com.v2ray.ang`，会与官方 v2rayNG 冲突，安装前先卸载。

### 2. 启用 Tailscale

打开侧边栏 → **Tailscale** → 打开 **启用 Tailscale**。

<p align="center">
  <img src="docs/images/screens/02-tailscale-off.png" width="260" alt="启用 Tailscale" />
  &nbsp;&nbsp;
  <img src="docs/images/screens/06-connected.png" width="260" alt="代理 VPN 已连接" />
  <br/>
  <sub>左：首次启用 Tailscale　·　右：代理 VPN 已连接（状态栏出现钥匙图标）</sub>
</p>

### 3. 登录

- **官方 Tailscale**：点 **登录**，浏览器完成授权；也可以填 **Auth Key**。
- **Headscale**：先在 **高级 → 控制服务器** 填 `http://<host>:8080`，再填预授权 Key。
- 登录成功后状态变为 **Running**，显示本机 `100.64.x.x` 和设备列表。

<p align="center">
  <img src="docs/images/screens/07-login.png" width="270" alt="首次登录" />
  <br/>
  <sub>首次登录：状态为 NeedsLogin，点「登录」或「打开登录页面」</sub>
</p>

### 4. 同时开代理

回到主界面，像平时一样选服务器、启动 VPN。两者同时生效：

- 访问 `100.64.x.x`、`设备名.你的tailnet.ts.net` → Tailscale
- 访问其它地址 → 你的代理规则

<p align="center">
  <img src="docs/images/screens/05-proxy-internet.png" width="280" alt="代理访问外网" />
  <br/>
  <sub>Tailscale 保持 Running 时，普通网站仍按代理规则访问</sub>
</p>

### 5. Exit Node（可选）

- 在 **出口节点** 里选择节点；
- 如果要让**外网流量也走 Exit Node**，打开 **全部流量走 Tailscale**。
- 修改 Exit Node / Route all / 启用开关后，**重启一次代理 VPN**，让 Xray 重新生成配置。

---

## 实测验证

环境：Android 14 arm64 模拟器 + 本地 Headscale v0.29.7 + 一个 tsnet 测试节点 `testpeer`。

| 验证项 | 结果 |
| :--- | :--- |
| 代理 VPN 启动，Xray 配置加载 | ✅ |
| 代理链路：Chrome 访问百度 | ✅ |
| Headscale Auth Key 登录 | ✅ `Running`，本机 `100.64.0.3` |
| 设备列表 | ✅ `testpeer` / macOS / 100.64.0.1 / 在线 |
| VPN 开启时访问 `http://100.64.0.1:8081` | ✅ 返回 testpeer 页面 |
| VPN 开启时访问 `http://testpeer.test.local:8081` | ✅ MagicDNS 解析并访问成功 |
| 官方 controlplane 连通 + 登录 URL | ✅ URL 正常生成（真实账号 SSO 需自行完成） |
| Exit Node 数据面 | ⏳ 规则已实现，未接真实 Exit Node 压测 |
| 入站 / ICMP / Taildrop | ❌ 用户态模式限制 |

---

## 构建

### 环境

- JDK 17
- Go 1.27.4
- Android SDK Platform 37 / Build-Tools 36
- Android NDK 28.2
- gomobile + gobind

首次安装 gomobile：

```bash
GOPROXY=https://goproxy.cn,direct go install \
  golang.org/x/mobile/cmd/gomobile@v0.0.0-20261011034528-197770444867
GOPROXY=https://goproxy.cn,direct go install \
  golang.org/x/mobile/cmd/gobind@v0.0.0-20261011034528-197770444867
gomobile init
```

### 1. 原生库（hev + 合并 AAR）

```bash
# hev-socks5-tunnel 以 submodule 引用，首次构建先初始化
git submodule update --init --recursive

./build-native.sh
```

脚本会：

- 用 NDK 编译 JNI 库 `libhev-socks5-tunnel.so`
- 把 `libtailnet` 的 Go 源码同步到合并模块
- 用 **一次** `gomobile bind` 输出 `libv2ray.aar`（Xray + tsbridge 共用一个 Go 运行时）

> 两个独立 gomobile AAR 不能同时装进一个 APK：各自带 `go.Seq` 和 `libgojni.so`，会重复类/重复 so。这是必须合并构建的原因。

### 2. APK

```bash
cd V2rayNG
./gradlew :app:assemblePlaystoreDebug
```

输出：

```
V2rayNG/app/build/outputs/apk/playstore/debug/v2rayNG_2.4.2-ts_arm64-v8a.apk
```

> 本地开发工作区里 v2rayNG 源码在 `v2rayNG-master/V2rayNG/`；`build-native.sh` 会自动识别两种目录布局。

其它 ABI：

```bash
ABI=armeabi-v7a GOMOBILE_TARGET=android/arm   ./build-native.sh
ABI=x86_64       GOMOBILE_TARGET=android/amd64 ./build-native.sh
```

并同步修改 `V2rayNG/app/build.gradle.kts` 的 `splits.abi.include`。

国内网络已配置阿里云/腾讯 Maven 镜像与 Gradle 腾讯镜像；Go 使用 `goproxy.cn`。

---

## 项目结构

```text
.
├── README.md
├── build-native.sh                     原生库一键构建（自动识别仓库/本地布局）
├── docs/images/
│   ├── app-icon.png                    取自 v2rayNG launcher 资源
│   ├── badges/                         本地 SVG 徽章
│   ├── diagrams/                       架构图、分流图（SVG 源 + PNG）
│   └── screens/                        实机截图（中文界面）
├── V2rayNG/                            v2rayNG fork 源码（已改造，保留上游历史）
│   ├── app/
│   │   ├── libs/                       libv2ray.aar + arm64-v8a/*.so（构建产物）
│   │   └── src/main/java/com/v2ray/ang/
│   │       ├── tailscale/              Manager、状态模型（新增）
│   │       ├── service/TailscaleService.kt（新增）
│   │       ├── ui/tailscale/           Tailscale 页面（新增）
│   │       ├── core/CoreConfigManager.kt    configureTailscale()
│   │       ├── handler/SettingsManager.kt   Tailscale 设置
│   │       └── receiver/BootReceiver.kt     开机自启
│   ├── gradle/wrapper/                 已配置腾讯 Gradle 镜像
│   └── settings.gradle.kts             已配置阿里云/腾讯 Maven 镜像
├── AndroidLibXrayLite/                 上游 submodule（gitlink，需 init）
├── hev-socks5-tunnel/                  上游 submodule（gitlink，编译 .so 用）
├── tailscale-android-main/             上游快照（仅新增 libtailnet/ 与 cmd/）
│   ├── libtailnet/
│   │   ├── tsbridge.go                 登录/状态/SOCKS5/DNS/ExitNode（新增）
│   │   └── interfaces.go               Android netlink 受限时的网卡列表（新增）
│   └── cmd/testpeer/                   本地测试节点（新增，不参与 APK）
└── builddeps/
    ├── src/AndroidLibXrayLite/         上游固定提交源码副本 + assets（离线重建 AAR）
    ├── src/combined/                   本项目合并模块（Xray + tsbridge）
    ├── test_socks.py                   集成测试用 SOCKS5（本项目脚本）
    └── uihelper.py                     UI 自动化辅助（本项目脚本）
```

> `AndroidLibXrayLite/`、`hev-socks5-tunnel/` 是 git submodule（gitlink），克隆后默认是空目录，需 `git submodule update --init --recursive`。`builddeps/src/AndroidLibXrayLite/` 是固定提交的源码副本，用于不依赖 submodule 重建 AAR。

固定版本 / 提交：

- v2rayNG fork 起点 `8b4e966`（versionName `2.4.2` / versionCode `762`，含上游 Fix #6532；上游 tag `2.4.2` = `99a9106`）
- AndroidLibXrayLite `e23aca42e775ea9c31dc4e37a3472927caa3b9cf`
- hev-socks5-tunnel `75dbc1e9ace6c70d3d1b94df7c283efe1de7effc`
- tailscale.com `v1.107.0-pre.0.20261124123425-6dce0b211825`
- gomobile `golang.org/x/mobile v0.0.0-20261011034528-197770444867`

---

## 常见问题

<details>
<summary><b>为什么官方 Tailscale App 不能同时开？</b></summary>

Android 只允许一个 `VpnService` 生效。本应用已经占用了 VPN，Tailscale 改以用户态 tsnet 运行；再开官方 Tailscale 会互相踢掉 VPN。使用本应用时请停用官方 Tailscale 的 VPN。
</details>

<details>
<summary><b>改了 Exit Node / 全部流量走 Tailscale，为什么没生效？</b></summary>

Xray 配置只在启动/重启时生成。修改后到主界面把代理 VPN **停止再启动**，tailscale 规则会重新注入。
</details>

<details>
<summary><b>MagicDNS 不解析怎么办？</b></summary>

1. 确认 Tailscale 状态是 `Running`，设备列表有目标设备；
2. 高级里看 **Bridge logs** 是否有 DNS 监听 `127.0.0.1:15353`；
3. 换 tailnet 或改节点名后，等 5 秒让域名列表同步，再重启代理 VPN；
4. 只影响 `*.ts.net` / 当前 tailnet 后缀，公共域名仍走原 DNS。
</details>

<details>
<summary><b>为什么别人连不上我的手机？</b></summary>

Tailscale 是用户态实现，只有出站（手机访问别人）和 MagicDNS。别人主动连手机、ICMP ping、Taildrop 暂不支持。
</details>

<details>
<summary><b>Tailscale 自己连不上控制平面 / DERP 怎么办？</b></summary>

tsnet 使用设备本身的网络直连 Tailscale，不经过 Xray 代理。如果所在网络必须靠代理才能访问 Tailscale，当前版本不会自动套代理；可以先用系统级网络或换网络。
</details>

<details>
<summary><b>分应用代理要注意什么？</b></summary>

不要在「仅代理选中应用」模式里把 v2rayNG 自己加进去，否则 Tailscale 的控制/DERP 流量会绕回 VPN，容易形成环路。默认已排除自身。
</details>

<details>
<summary><b>可以只用 Tailscale、不用代理吗？</b></summary>

可以。保持 Tailscale 启用即可；但如果不启动 v2rayNG 的 VPN，系统流量不会进入 TUN，Tailscale 只作为本机上的节点运行，其它应用不会自动走 tailnet。要接管流量仍需启动 VPN。
</details>

---

## 实现踩坑记录

1. **两个 gomobile AAR 不能共存**：各自带 `go.Seq` / `libgojni.so`，重复类、重复 so。必须把 Xray 与 tsbridge 合并进一次 `gomobile bind`。
2. **Android 禁止 app UID 用 netlink 枚举网卡**：Go `net.Interfaces()` 报 `netlinkrib: permission denied`。Kotlin 侧用 `NetworkInterface` 生成 JSON，`SetInterfacesJSON()` 注册 `netmon.RegisterInterfaceGetter`。
3. **Tailscale 日志目录 panic**：Android 无 HOME/cache 目录，`logpolicy` 找不到日志状态目录。启动前设置 `TS_LOGS_DIR` / `TMPDIR` 到应用私有目录。
4. **`JsonUtil.parseString` 只解析 JSON 对象**：解析域名数组失败，导致 MagicDNS 域名退化成只有 `domain:ts.net`。改为 `JsonParser.parseString(...).takeIf { it.isJsonArray }`。
5. **Android 进程里 localapi `QueryDNS` 返回空**：A/AAAA 改用 `Server.LookupIP()` 直接构造应答，其它类型仍走 `QueryDNS`。
6. **单 VpnService 的配置时机**：Xray 配置只在启动/重启生成，切换 Tailscale 路由开关后要重启代理。

---

## 许可与声明

各组件许可证与代码来源见上方「[代码来源与改造范围](#代码来源与改造范围)」。简要说明：

- 本仓库对 v2rayNG 的修改与新增代码：GPL-3.0
- v2rayNG：GPL-3.0 · Tailscale/tsnet：BSD-3-Clause · AndroidLibXrayLite：LGPL-3.0
- Xray-core：MPL-2.0 · hev-socks5-tunnel：MIT · gomobile：BSD-3-Clause

本仓库包含对应源码，`build-native.sh` 可从源码重建 `libv2ray.aar` 与 hev 原生库。
Tailscale 是 Tailscale Inc. 的商标，本项目与 Tailscale Inc.、v2rayNG 作者均无隶属关系。

> 仅供学习、研究与个人使用。请遵守所在地法律法规以及你所在网络/服务的使用条款。

<p align="center">
  <sub>Built with v2rayNG · Tailscale tsnet · Xray-core · hev-socks5-tunnel</sub>
</p>
