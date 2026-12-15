# 夏洛克桌宠 · Sherlock Desk Pet (DeepSeek Harness plugin)

把《神探夏洛克》的脸和经典福尔摩斯装束（同料深色粗花呢猎鹿帽、Inverness 斗篷与葫芦烟斗）的桌面夏洛克，作为 DeepSeek Harness 插件使用。

启用这个 bundle 后，它会：

- 自动在 Windows 桌面上召唤夏洛克（自带 `bin/SherlockPet.exe`，透明、置顶、可拖动、可调大小）；
- 散步时改走 **侧身步态**：两腿交替迈步、屈膝抬脚、身体起伏，向左走时整只角色镜像朝左（v3.4）；
- 在每条会话的输入框下方加一条小型控制栏：**推理**、**余额**、**大小 xx%**（点击循环切换 45/55/70/85/100%）、**收起 / 召唤**；
- 注册模型可调用的工具 `sherlock_pet`：`status` / `show` / `hide` / `say` / `click` / `deduce` / `sleep` / `wake` / `walk` / `stopwalk` / `balance` / `size` / `home`；
- 提供同源、需要 DSH 登录状态的本地接口 `GET /sherlock-pet/status` 和 `POST /sherlock-pet/action`（只给页面上的控制栏使用）。

## 使用

1. 在 **Plugins** 里启用 **夏洛克桌宠**（dsh-sherlock-desk-pet）。插件加载时自动启动桌面程序；停用时桌面程序会收到退出命令并保存设置。
2. 打开任意会话，在输入框下方找到 `🎩 夏洛克桌宠 · 运行中` 控制栏：
   - **推理**：双击效果——托腮思考后举起放大镜；
   - **余额**：让夏洛克查询 DeepSeek Harness 的钱包余额（充值 / 赠送）；
   - **大小 55%**：点一下循环切换预设大小；
   - **收起**：结束桌面进程（插件仍在，点 **召唤** 可以重新打开）。
3. 也可以直接右键桌面上的夏洛克：那里还有完整的菜单（聊天、散步、闭眼养神、始终置顶、开机自启、退出等）。
4. Agent 可以调用 `sherlock_pet` 工具做同样的事，例如让夏洛克说一句吐槽：`{"action":"say","text":"游戏开始了。"}`。

## 说明与限制

- 仅 Windows（.NET Framework 4.8，Windows 10/11 自带）。桌宠本体窗口使用 WPF，透明置顶。
- Harness 余额查询读取本机 Harness 的登录态（`%DSH_HOME%\.credentials.yaml` 或 `%USERPROFILE%\.dsh\.credentials.yaml`），仅用于本次请求，不写入日志。若系统 Schannel 被限制，会回退到 Harness 自带 Python 运行时。
- 桌面程序的位置、大小、偏好和上次余额摘要保存在 `bin/settings.ini`；`bin/petcmd.txt` 是插件给桌宠发命令的本地通道；`bin/petpid.txt` 在运行时保存进程号。
- 插件不会修改 Harness 的会话内容；除了 `sherlock_pet` 工具和输入框下的控制栏，它只管理自己启动的桌面进程。关闭插件后不会再有任何后台运行。
- 本项目是粉丝向原创演绎，与 BBC 剧集、演员及制作方无关。

## 开发

源代码在仓库的 `src/`（C# / WPF）、`tools/`（矢量原画与构建脚本）。`plugin/bin/SherlockPet.exe` 是构建产物的一份拷贝。重建桌宠：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\build.ps1
copy dist\SherlockPet.exe plugin\bin\SherlockPet.exe /Y
python tools\build_art.py all
python tools\make_plugin_icon.py
```

---

## English

**Sherlock desk pet** brings a classic Sherlock Holmes desktop pet — the BBC Sherlock face in a tweed deerstalker and Inverness cape — into DeepSeek Harness.

When the bundle is enabled, it starts the bundled `bin/SherlockPet.exe` on your Windows desktop and adds a small control bar below the composer in every session: **Deduce**, **Balance**, **Size xx%** (click to cycle 45 / 55 / 70 / 85 / 100%), and **Hide / Summon**. When he strolls he now uses a **profile-view walk cycle** — alternating steps, bent knees, a small body bob, and the whole figure mirrors when walking left. The model-facing `sherlock_pet` tool offers `status`, `show`, `hide`, `say`, `click`, `deduce`, `sleep`, `wake`, `walk`, `stopwalk`, `balance`, `size` and `home`.

Requirements: Windows 10/11 with .NET Framework 4.8; DSH 0.3.0-rc.2 (`engines.dsh: ^0.3.0-rc.2`).

The balance check reads the local Harness sign-in (`%DSH_HOME%/.credentials.yaml` or `%USERPROFILE%/.dsh/.credentials.yaml`), makes one HTTPS request to Harness's Platform wallet endpoint, and never logs or writes the token. When Windows Schannel is restricted, it falls back to the OpenSSL Python runtime bundled with Harness. Disabling the bundle quits the desktop process and keeps `bin/settings.ini`. The plugin passes `SHERLOCK_PET_INSTANCE_FILE=bin/instance.txt` to the copy it starts, and every copy also writes `%TEMP%\SherlockDeskPet_instance.txt`, so a reload or a standalone copy is handled correctly; commands are delivered through the running copy's `petcmd.txt`.

This is a fan-made derivative artwork; it is not affiliated with the BBC series, its actors or producers.
