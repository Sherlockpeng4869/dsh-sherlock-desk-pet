# 夏洛克桌宠 · Sherlock Desktop Pet

![夏洛克桌宠 预览](preview/showcase.png)

一只《神探夏洛克》风格的原创动漫桌宠：透明、置顶、会眨眼、会推理、会吐槽。**v3.4** 保持深色粗花呢 Inverness 造型，散步时是 **纯侧脸侧身步态**；这一版重点补厚了侧脸的头发：在帽檐下叠了多层蓬松卷发和刘海，额角、鬓角到后脑的头发连成一体，不再有“帽子下面发量稀薄/快秃了”的感觉。它同时是一个可安装、可启停的 **DeepSeek Harness 插件**。

## v3.4 更新内容

- **头发加厚、帽发贴合**：给侧脸的头顶加了 4 层重叠的卷发团，并在额前加了两条从帽檐下钻出来的刘海。发团一直顶到帽檐内侧，帽檐下沿压住刘海与头顶卷发；鬓角、耳后与后脑的卷发连在一起，不再露头皮，也不再像帽子浮在稀疏的头发上。
- **真正的侧脸**：`walk1`–`walk12` 用独立侧脸绘制：只画一只眼睛，鼻尖、嘴唇、下巴、耳朵与烟斗都朝行进方向；额前新增的刘海盖住原本偏高的发际线。
- **五官保持 v3.3 的修正**：半垂的冰蓝灰单眼、清晰的眉毛、收短的鼻尖和小耳朵；帽子整体下移 16px，帽冠与发顶严丝合缝。头发仍用与正面一致的深蓝黑高光与卷曲画法。
- **侧身步态**：两腿交替支撑/摆动，大腿—小腿按膝关节弯曲、脚踝随步转动；身体上下起伏、斗篷轻摆。向左走时整只角色镜像朝左，停下后回到正面待机。其它姿态保持正面不变。插件版本更新为 `3.4.0`。

## v3.1 更新内容

1. **造型统一（根据上传的剧照参考）**：上一版“棕色斗篷 + 黑色大衣 + 灰蓝围巾”的混搭全部去掉。猎鹿帽、Inverness 斗篷与大衣改为同一块 **深橄榄褐粗花呢**；斗篷直接罩住袖子，形成干净的披风轮廓。内搭改为深色马甲、白衬衫、黑领带；烟斗叼在嘴角，金色只留在怀表链与 221B 小领针上。21 张姿态（含 12 帧行走）全部重绘。
2. **成为 DeepSeek Harness 插件**：`plugin/` 插件包 `dsh-sherlock-desk-pet@3.4.0`，已安装在当前 `desktop` profile 并启用：
   - 启用即自动在桌面召唤夏洛克，停用即关闭（保留 `bin/settings.ini`）；
   - 会话输入框下方出现控制条：`推理`、`余额`、`大小 55%`、`收起` / `召唤`；
   - 注册模型可调用的工具 **`sherlock_pet`**；
   - Plugin Manager 里带本地化标题、说明和原创图标。
3. **v2.0 的能力全部保留**：Harness 余额查询、Ctrl+滚轮缩放 / 大小预设、约 100 条夏洛克式台词、12 帧 12 fps 行走、多频待机呼吸与随机眨眼。

## 立即开始

- **直接运行（独立桌宠）：** 双击 [`dist/SherlockPet.exe`](dist/SherlockPet.exe)。本会话中已经由 Harness 插件启动。
- **退出：** 在夏洛克身上点右键 → `退出`；或者在 Harness 输入框下方控制条点 `收起`。
- **系统要求：** Windows 10 / 11，使用系统自带的 .NET Framework 4.8。
- 位置、置顶、自言自语、大小与最近一次余额摘要保存在 exe 同目录的 `settings.ini`；删除它即可恢复默认。

## 作为 DeepSeek Harness 插件使用

插件包位于 [`plugin/`](plugin)，包名 `dsh-sherlock-desk-pet`，版本 `3.4.0`；已经通过 `plugin_manager install_bundle` 安装进当前 `desktop` profile 并启用（DSH 0.3.0-rc.2）。

### 启用后会发生什么

- Host 插件加载时会自动启动 `plugin/bin/SherlockPet.exe`（透明置顶的 WPF 桌面窗口）；插件卸载 / 停用时会写入 `quit` 命令把它正常关闭。
- 客户端向 `conversation.composer.dock` 注册了一个小控制条，出现在会话输入框下方：

  `🕵 夏洛克桌宠  ● 运行中    推理   余额   大小 55%   收起`

  - **推理**：托腮思考 → 举起放大镜表演；
  - **余额**：查询 Harness 钱包余额（充值 / 赠送）；
  - **大小 xx%**：点击循环切换 45% → 55% → 70% → 85% → 100%；
  - **收起 / 召唤**：关闭或重新启动桌面进程。
  - 每次操作的结果会短暂显示在状态文字里，失败时用错误色显示原因。
- 注册的工具 `sherlock_pet` 让 Agent 也能做这些事：

  | action | 说明 |
  | --- | --- |
  | `status` | 查看是否在桌面运行、当前大小、上次余额 |
  | `show` / `hide` | 召唤 / 收起桌宠 |
  | `say` | 让桌宠说 `text`（≤400 字） |
  | `deduce` / `click` | 推理表演 / 随机说一句 |
  | `sleep` / `wake` | 闭目养神 / 叫醒 |
  | `walk` / `stopwalk` | 散步巡逻（约 8.5 秒）/ 停下 |
  | `balance` | 查询 Harness 余额，等结果写入后返回充值余额 |
  | `size` | 设为 0.35–1.25 之间的 `scale` |
  | `home` | 回到主屏右下角 |

- 插件页面元数据：标题 **夏洛克桌宠** / **Sherlock desk pet**，中英双语说明，图标为 `plugin/icon.png`（由新装束的 idle 原画裁出的圆形肖像）。详情页回退到 [`plugin/README.md`](plugin/README.md)。

### 插件结构细节

| 文件 | 作用 |
| --- | --- |
| `plugin/package.json` | `dsh.bundle.patch` 指向 bundle 补丁；`dsh.client` 注册 Web 客户端；`engines.dsh: ^0.3.0-rc.2` |
| `plugin/cordis.patch.yml` | 插入 host 行 `sherlock-pet` → `dsh-sherlock-desk-pet` |
| `plugin/index.js` | Host 插件：生命周期、同源 HTTP API、`sherlock_pet` 工具 |
| `plugin/client.js` | Web 客户端：在 `conversation.composer.dock` 注册控制条组件，使用 `--dsw-alias-*` 主题变量与 zh/en 字典 |
| `plugin/bin/SherlockPet.exe` | 桌宠本体（素材、余额助手已内嵌），由插件启动 |
| `plugin/bin/settings.ini` | 桌宠位置、大小等运行时偏好；`petcmd.txt` 是控制命令通道，`petpid.txt` 是当前进程号 |
| `plugin/locale/*.json` | Plugin Manager 的本地化标题与说明（`meta.title` / `meta.description`） |
| `plugin/icon.png` | 256×256 原创插件图标（< 256 KiB） |

Host 还注册了两个同源接口（由 DSH Web 服务器要求登录态，不对外监听新端口）：

- `GET /sherlock-pet/status` → `{ ok, running, scale, balance, topmost, chatter, version }`
- `POST /sherlock-pet/action` → `{ action, ... }`，返回 `{ ok, message, ...status }`

在另一个 profile 安装：**Plugins → Add plugin** 选择本地 `plugin` 目录（或在有工具权限时 `plugin_manager install_bundle`，target 填该目录绝对路径）。本机已经安装好；改动插件文件后，可对行 `include:sherlock-pet` 调 `set_plugin(enabled: true)` 让修改即时生效。

## 怎么玩

| 操作 | 夏洛克的反应 |
| --- | --- |
| **左键单击** | 随机说一句台词（38 条点击台词 + 各语境台词，共约 100 条），切换成开口说话的样子 |
| **左键双击** | 来一段即兴推理：先托腮思考 → “啪”地举起放大镜 → 给出一个俏皮的结论 |
| **按住左键拖动** | 把他拖到桌面的任意位置；放下时可能会吐槽一句 |
| **Ctrl + 鼠标滚轮** | 在 35%–125% 之间调整大小（每次 5%） |
| **右键单击** | 打开桌面端的完整菜单 |
| **透明区域点击** | 事件直接穿透到下面的窗口，不会挡住桌面 |

### 右键菜单（桌面端）

- **聊两句** / **来一段推理**
- **Harness 余额：¥x.xx · 点击刷新**：查询 DeepSeek Harness 钱包余额
- **大小（当前 55%）**：迷你 45% / 小 55% / 中 70% / 大 85% / 原始 100%
- **闭目养神 / 叫醒夏洛克**
- **去散散步 / 停下脚步**：约 8.5 秒，有完整腿部动作，碰边掉头
- **偶尔自言自语**、**始终置顶**、**开机自动启动**、**回到屏幕右下角**、**关于夏洛克**、**退出**

### Harness 余额

- 桌面端菜单或插件控制条都可查。数据来自 Harness 登录账号的 Platform 钱包汇总接口（`/api/v0/users/get_user_summary` 的 `normal_wallets` / `bonus_wallets`），需要先在本机 DeepSeek Harness 登录并且联网。
- 凭据从 `%DSH_HOME%\.credentials.yaml` 或 `%USERPROFILE%\.dsh\.credentials.yaml` 读取，只用于这一次 HTTPS 请求：**不会写进日志、不会写到磁盘、不会经其他程序转发**；`settings.ini` 里只存上次的余额文字（不含 token）。
- 正常走 .NET HTTPS；如果系统 Schannel 在该环境里无法获取凭据（部分桌面沙箱会这样），会自动改用 Harness 自带 Python 运行时（OpenSSL）执行一个**内嵌在 exe 里**的小助手 `balance_helper.py`。
- 结果用气泡显示充值余额与赠送余额，菜单项与插件控制条会显示最近一次充值余额。

### 大小与位置

- 默认 `scale=0.55`（窗口约 231×231 DIP，角色约 195 DIP 高）。菜单 5 档 + Ctrl+滚轮微调（35%–125%）。缩放锚定中心与底部并保证角色不跑出当前显示器。
- 大小会被记住；`settings.ini` 中的 `scale=` 可直接手改。插件控制条里的 `大小 xx%` 一键循环。

### 动画细节

- **行走（纯侧脸侧身）**：`walk1`–`walk12` 共 12 帧 @ 12 fps。两条腿是侧视 FK：大腿绕髋、小腿绕膝（最大屈膝约 34°）、靴子随脚踝角度翻转；支撑腿半周期、摆动腿半周期，左右交替。躯干随步态上下起伏（约 26 源像素），斗篷绕肩轴 ±1.35° 轻摆。头部是独立侧脸绘制：单眼、鼻尖、耳朵、下巴与烟斗朝右；帽子已下移 16px 并压住刘海与后脑头发。向左走时整只角色水平镜像，停下后恢复正面待机。
- **待机**：两个不同周期的呼吸分量 + 两个不同周期的姿态摇摆 + 轻微重心横移；随机眨眼（22% 概率连眨两下）、托腮发呆、侧目待机（`idle2`）、按时段问候、偶尔自言自语。
- **说话**：`talk` / `talk2` 两帧交替 + 小点头；**开心**会轻跳；**放大镜**会轻晃；**小憩**呼吸更慢并带 Z 字。
- 姿态切换大多 180ms 交叉淡化（行走帧直切保证连贯）。

## 角色与姿态

![八套表情与姿态](preview/poses.png)

| 姿态 | 使用场合 |
| --- | --- |
| **待机** | 披着斗篷、叼着烟斗、目光半垂，嘴角一点“我早看穿了”的坏笑 |
| **侧目** | 偶尔移开视线，像在打量新的线索 |
| **眨眼** | 随机眨眼 / 连眨 |
| **说话** | 气泡出现时张嘴说话（两帧交替） |
| **思考** | 托腮抬眼；发呆或推理第一阶段 |
| **放大镜** | 举起黄铜放大镜、镜片带闪光；推理第二阶段 / 查余额时 |
| **小憩** | 闭眼、头微歪、冒出 Z 字 |
| **开心** | 眯眼笑；被叫醒、推理结束时 |

![12 帧侧身行走循环](preview/walk.png)

![实机：侧身向左行走](preview/walk_live.png)

当前造型按下列设定绘制（全部是 [`tools/build_art.py`](tools/build_art.py) 里的原生 SVG 路径，由 resvg 渲染成 1024×1024 透明 PNG）：

- **脸（保持《神探夏洛克》主角风格）**：苍白偏冷肤色、窄脸与高颧骨、浓而略挑的眉、冰蓝灰半垂眼、略带坏笑的嘴角；
- **头饰**：**深橄榄褐粗花呢猎鹿帽**——圆顶、前后双檐、上翻的耳扇在帽顶系成深色蝴蝶结；
- **外套**：同料 **Inverness 斗篷**直接罩住肩膀与袖子（所以看不到上一版那两条突兀的深色袖管），前开襟露出深色马甲与长大衣前襟；大衣与斗篷下摆用深色牛角扣；
- **其他**：白衬衫与黑色领带、深色马甲、黄铜怀表链、**221B** 小领针、深色长裤、皮靴，以及一柄从嘴角弯下的红木**葫芦烟斗**（带黄铜箍；小憩时摘下）。

## 实机截图

![v3.4 实机：深色粗花呢造型的桌宠](preview/plugin_live.png)

![Harness 输入框下方由插件注入的控制条](preview/plugin_dock.png)

（3840×2160 @175% 实机截图：桌宠在屏幕右下角，默认 55% 大小；`夏洛克桌宠 · 运行中 · 推理 / 余额 / 大小 55% / 收起` 这一行由插件注入在会话输入框下方。）

## 文件结构

```
sherlock-desk-pet/
├─ dist/                      ← 独立桌宠分发目录
│  ├─ SherlockPet.exe         ← v3.4 程序（21 张素材与余额助手已内嵌）
│  ├─ README.md
│  └─ preview/
├─ plugin/                    ← DeepSeek Harness 插件（已安装到 desktop profile）
│  ├─ package.json / cordis.patch.yml
│  ├─ index.js                ← Host：生命周期、HTTP API、sherlock_pet 工具
│  ├─ client.js               ← Web 客户端：composer dock 控制条
│  ├─ icon.png / README.md / locale/{zh,en}.json
│  └─ bin/SherlockPet.exe     ← 插件自带的桌宠本体
├─ src/                       ← C# / WPF 源码（C# 5 语法，.NET Framework 4.x）
│  ├─ Program.cs / PetWindow.cs / BubbleWindow.cs / Speech.cs
│  ├─ BalanceFetcher.cs       ← Harness 余额查询（.NET HTTPS + Python 回退）
│  ├─ balance_helper.py       ← 内嵌的 OpenSSL 余额查询助手
│  ├─ Settings.cs / Native.cs / StartupHelper.cs / AssemblyInfo.cs / app.manifest
├─ assets/raw/                ← 21 套姿态的 SVG 源文件与 1024×1024 透明 PNG
│                              idle, idle2, blink, talk, talk2, think, magnify, sleep, happy, walk1..walk12
├─ assets/sherlock.ico
├─ tools/
│  ├─ build_art.py            ← 当前原画源头：猎鹿帽 / 斗篷 / 表情 / 正面静态双腿
│  ├─ side_walk.py            ← v3.4 侧身行走 12 帧（FK 腿部 + 起伏 + 斗篷摆）
│  ├─ build.ps1               ← 用系统自带 csc.exe 编译（保留 settings.ini）
│  ├─ make_preview.py         ← showcase / poses / walk 预览图
│  ├─ make_plugin_icon.py     ← 从 idle 原画生成 plugin/icon.png
│  ├─ make_icon.py            ← exe 图标
│  └─ test_balance.py         ← 只读余额接口探针（不打印 token）
├─ preview/                   ← 预览图与实机截图
├─ vendor/pydeps/             ← 仅重建图片时需要（构建期依赖）
├─ archive/                   ← 旧版压缩包（v1.0–v3.1）
├─ SherlockDeskPet-v3.4.zip         ← 独立桌宠运行包
├─ SherlockDeskPet-v3.4-source.zip  ← 完整源码 + 插件包
├─ SherlockDeskPet-v3.4-plugin.zip  ← 可直接分发的插件目录压缩包
└─ README.md
```

运行时只需要 `dist/SherlockPet.exe`（或插件目录里的 `plugin/bin/SherlockPet.exe`）。

## 重新构建

在 Windows PowerShell 中（无需安装 .NET SDK / Node / Python 包）：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\build.ps1
Copy-Item .\dist\SherlockPet.exe .\plugin\bin\SherlockPet.exe -Force
```

`build.ps1` 用 `%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\csc.exe` 编译 `src\*.cs`，以嵌入资源方式打包 `assets\raw\*.png`（21 张）和 `src\balance_helper.py`，并应用图标与 manifest；编译不再删除现有 `settings.ini`。

想改画（需要 Python 3 + Pillow；`resvg_py` 在 `vendor/pydeps`）：

```powershell
python tools\build_art.py all   # 重新生成 assets/raw/*.svg 与 *.png（含 12 帧行走）
python tools\make_preview.py    # 重新生成 preview/showcase.png、poses.png、walk.png
python tools\make_plugin_icon.py # 重新生成 plugin/icon.png
```

`tools\build_art.py` 里的关键函数：`deerstalker()`（猎鹿帽）、`pipe()`（葫芦烟斗）、`cape()`（深色粗花呢 Inverness 斗篷，罩在袖子之上）、`coat()` / `torso()`（长大衣与内搭）、`hair_front()` / `head()`（脸与发型）。**行走帧**由 `tools/side_walk.py` 的 `build_side_walk_svg(phase, DEFS)` 单独绘制：`_leg()` 生成侧视大腿/小腿/靴子，`build_side_walk_svg()` 按 12 个相位合成整身。`leg_shapes()` / `legs_walk()` 只再用于正面静态双腿，`scarf()` 是旧版蓝围巾的弃用函数。改完 `build.ps1` → 复制到 `plugin/bin` → 在 DSH 里 `set_plugin(enabled: true)` 让宿主端重载即可。

### 调试开关（仅供开发）

`petcmd.txt` 控制通道现在**始终可用**（插件也用同一通道）：支持 `click` / `double` / `sleep` / `wake` / `walk` / `stopwalk` / `balance` / `menu` / `closemenu` / `size:0.55` / `echo:文本` / `pos:x,y` / `home` / `quit`。在 exe 旁额外放置空文件 `debug.flag` 时才会写出 `startup.log` 追踪日志。正式发布不包含 `debug.flag`。

## 已知说明

- **仅 Windows**（WPF / .NET Framework 4.x）；界面语言为简体中文（插件元数据与控制条提供中/英文）。
- **DPI**：在 3840×2160、175% 缩放的机器上实测通过（PerMonitorV2）；不同缩放副屏间拖动时，角色在副屏可能看起来偏大或偏小。
- **Harness 余额** 依赖 Harness 登录状态与平台接口；接口不是公开稳定 API，若平台改版可能失效（会给出错误提示，不影响其它功能）。余额只在点击菜单 / 控制条 / 工具时查询，没有后台定时请求。
- **插件** 需要 DSH 0.3.0-rc.2 左右（`engines.dsh: ^0.3.0-rc.2`），通过 `conversation.composer.dock` 这一个公开 slot 注册 UI，不修改 Harness 的其他页面。浏览器端完整自动点击验证受本环境输入权限限制，已实测的是控制条真实渲染、读取状态、桌面端工具链路与启用/停用生命周期。
- **开机自动启动** 需要写入当前用户的 Startup 文件夹；受限制环境中可能失败并弹提示。
- 这是粉丝向原创动漫演绎，与 BBC 剧集、演员及制作方无关。角色脸型灵感来自 BBC《神探夏洛克》的福尔摩斯，服装为经典福尔摩斯（猎鹿帽 + Inverness 斗篷）的手绘二次元改编。

## 设计参考与第三方

- [BBC Sherlock 角色外形描述（dark curly hair, piercing blue eyes, high cheekbones, tall and lean, Belstaff coat）](https://logicals.dreamwidth.org/11145.html?mode=reply&style=light)
- [The Science of Deduction · BBC Sherlock 角色资料](https://science-of-deduction.dreamwidth.org/)
- [豆瓣：新版 Sherlock 观感（修长瘦削、长风衣、小围巾）](https://movie.douban.com/subject/3986493/discussion/25726146/)
- [PBS Masterpiece · The Six Thatchers 台词](https://www.pbs.org/wgbh/masterpiece/shows/sherlock/episodes/s4-e1/)
- [知乎：《神探夏洛克》各季台词摘录](https://zhuanlan.zhihu.com/p/19821456141)

第三方构建期依赖：[resvg-py](https://pypi.org/project/resvg-py/)（MPL-2.0，许可证随 `vendor/pydeps` 保留），用于把 SVG 光栅化为透明 PNG；运行中的 exe 不依赖它。字体使用 Windows 自带的 Microsoft YaHei UI / Georgia。

余额查询借助了 DeepSeek Harness 本机登录态以及其自带的 Python 运行时（仅在系统 HTTPS 栈不可用时作为回退）。本项目与 DeepSeek Harness 官方无隶属关系。
