# CubeSwitch OS

**为 MustardOS（muOS）打造的任天堂 Switch 风格 720×720 SDL2 桌面前端。**<br />
专为 **muOS 2606.0（Andromeda）** 的 RG CubeXX 级掌机设计，让掌机拥有类似 Switch 的流畅交互界面，同时完整保留所有游戏、存档、BIOS、收藏与设置。

<div align="center">

<img src="./install/cubeswitch-logo.png" alt="CubeSwitch OS" width="180" />

<p>
  <img src="https://img.shields.io/badge/Platform-MustardOS%20(muOS)%202606.0%2B-4EA94B?style=flat-square" alt="Platform" />
  <img src="https://img.shields.io/badge/Device-Anbernic%20RG%20CubeXX%20(H700)-6E63D6?style=flat-square" alt="Device" />
  <img src="https://img.shields.io/badge/Display-720x720-333333?style=flat-square" alt="Display" />
  <img src="https://img.shields.io/badge/Language-Python%203%20%2B%20SDL2-3776AB?style=flat-square&logo=python&logoColor=white" alt="Language" />
  <a href="https://github.com/ooooyasumi/cubeswitch-os/releases/latest"><img src="https://img.shields.io/badge/Release-v0.2.0-6E63D6?style=flat-square" alt="Release" /></a>
  <img src="https://img.shields.io/badge/License-MIT-2EA44F?style=flat-square" alt="License" />
</p>

<p><a href="https://github.com/ooooyasumi/cubeswitch-os/releases/latest">直接下载 (v0.2.0)</a> &nbsp;·&nbsp; <a href="https://github.com/ooooyasumi/cubeswitch-os/releases">Releases</a></p>

<p>
  <a href="./README.md">English</a>
  &nbsp;|&nbsp;
  <strong>简体中文</strong>
</p>

<p>
  <a href="#特性">特性</a>
  &nbsp;·&nbsp;
  <a href="#界面预览">界面预览</a>
  &nbsp;·&nbsp;
  <a href="#ai-安装引导"><strong>🤖 AI 安装引导</strong></a>
  &nbsp;·&nbsp;
  <a href="#安装方法">安装方法</a>
  &nbsp;·&nbsp;
  <a href="#注意事项">注意事项</a>
  &nbsp;·&nbsp;
  <a href="./CHANGELOG.zh-CN.md">更新日志</a>
</p>

</div>

---

> [!IMPORTANT]
> **不想自己敲命令？** 把 [AI 安装引导](#ai-安装引导) 的提示词和本项目地址复制给 ChatGPT / Claude / Gemini，让它一步步带你完成安装。想手动安装请看 [安装方法](#安装方法)。

## 界面预览

<table>
  <tr>
    <td align="center" width="50%">
      <img src="./docs/screenshots/home.png" alt="CubeSwitch 首页" width="420" />
      <br />
      <sub>首页（真机实拍）— Switch 风格封面横排（真实游戏封面）、顶部状态栏（充电闪电）、底部圆形快捷按钮</sub>
    </td>
    <td align="center" width="50%">
      <img src="./docs/screenshots/home-avatar.png" alt="左上角头像聚焦" width="420" />
      <br />
      <sub>左上角头像聚焦（按上 + A）— CubeSwitch 精简设置入口</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="./docs/screenshots/library-grid.png" alt="全部游戏网格" width="420" />
      <br />
      <sub>全部游戏 — 密集体网格，以光标为中心向四周展开异步解码</sub>
    </td>
    <td align="center" width="50%">
      <img src="./docs/screenshots/library-carousel.png" alt="全部游戏横排" width="420" />
      <br />
      <sub>全部游戏 — 横向封面条 / 三列布局（L2/R2 在 4 种布局间切换）</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="./docs/screenshots/library-list.png" alt="全部游戏列表" width="420" />
      <br />
      <sub>全部游戏 — 列表 + 大图预览（L1/R1 及左/右键翻页）</sub>
    </td>
    <td align="center" width="50%">
      <img src="./docs/screenshots/cs-settings.png" alt="CubeSwitch 设置" width="420" />
      <br />
      <sub>CubeSwitch 精简设置 — 通过左上角头像进入的 CubeSwitch 专属设置</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="./docs/screenshots/home-sysconfig.png" alt="底栏系统设置选中" width="420" />
      <br />
      <sub>底栏「系统设置」选中 — 按 A 离开 CubeSwitch，进入原生 muOS 设置</sub>
    </td>
    <td align="center" width="50%">
      <img src="./docs/screenshots/native-muconfig.png" alt="原生 muOS 设置" width="420" />
      <br />
      <sub>原生 muOS 系统设置（muxconfig，不是 CubeSwitch 页面），套用 CubeSwitch 主题；按 B 返回 CubeSwitch</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="./docs/screenshots/album-grid.png" alt="相册网格" width="420" />
      <br />
      <sub>相册 — 自动收录系统截图与用户媒体，顶部分游戏筛选，图片/视频缩略图网格（L1/R1 翻页）</sub>
    </td>
    <td align="center" width="50%">
      <img src="./docs/screenshots/album-delete.png" alt="相册批量删除确认" width="420" />
      <br />
      <sub>相册删除 — X 单删确认框；SELECT 多选后用 X 批量删除并确认</sub>
    </td>
  </tr>
</table>

## 特性

- **Switch 风格界面** — 720×720 暗黑主题（#303030 底色、#474747 焦点区域、#36DAEE 青蓝高亮），顶部状态栏显示时间/Wi-Fi/电池，悬浮游戏标题、封面横排、底部圆形快捷按钮与按键提示。
- **轻量原生 SDL2 前端** — 使用 Python 3 与 ctypes 调用 SDL2、SDL2_image、SDL2_ttf、SDL2_mixer，无需额外运行时依赖。
- **通过 muOS Pickles 启动游戏** — 通过 muOS 自带的加载器（core.cfg）启动任意 ROM，原有核心、遮罩、着色器、存档全部继续可用。
- **全部游戏四种缩放布局** — 列表+预览、小网格、三列网格、单个游戏横排（L2/R2 切换），支持收藏（X）、筛选排序抽屉（Y），筛选记忆延迟落盘。
- **相册** — 自动收录 `/mnt/mmc/MUOS/screenshot/` 系统截图与 `/mnt/mmc/MUOS/album/` 图片/视频（另含 `video`/`videos`/`pictures`）：按截图时间归属到游戏，顶部圆形游戏筛选条（含「全部」「其他」），Y 打开类型筛选抽屉，L1/R1 整页翻页。图片查看器支持左右切图、A/X 切换信息与 L2/R2 缩放；视频调用系统 `mpv` 全屏循环播放（A 暂停、B 退出、左右 ±5 秒、L1/R1 ±10 秒、X/Y 静音）。相册支持删除：X 单删确认，SELECT 进入多选后 A 勾选、X 批量删除确认，删除会同时清理元数据、缓存缩略图与纹理缓存。
- **游戏库自动刷新** — 启动后每 30 秒及每次进入「全部游戏」时轻量探测 ROM/封面目录 mtime；仅当目录有变化时才防抖后启动后台子进程重扫（不阻塞渲染），完成后自动刷新首页与列表并保留当前选中的游戏，底栏提示「正在扫描新游戏…」/「已更新：N 个游戏」。`library.json` 采用临时文件 + 原子替换写入；手动「重新扫描游戏与封面」保留并与自动扫描互斥。
- **高速翻页不卡顿** — 封面由后台线程异步解码，优先级队列按「从当前光标向四周展开」的顺序调度（横排为 ±1、±2…，网格为径向距离排序）。快速翻页时主渲染线程绝不被图片解码阻塞，滑出光标范围的旧封面请求会自动丢弃；同时围绕光标做封面预取，每帧按预算上传 GPU 纹理；标题截断测量改用 TTF_SizeUTF8，避免反复生成丢弃文字纹理。
- **Switch 同款充电显示** — 充电时电池填充变为亮草绿色（#5EF718），电池右侧显示细长白色小闪电，与 Switch UI 一致。
- **左上角头像进入 CubeSwitch 设置** — 首页游戏行按上聚焦左上角头像，按 A 打开 CubeSwitch 精简设置面板（这是 CubeSwitch 自己的轻量设置，不是 muOS 原生设置）：
  - **外观与音效**：界面音效开关、音效音量、焦点颜色、过渡动画、封面收藏标记、顶部无线图标
  - **游戏库**：首页游戏数（8/10/12 款）、游戏库布局、重新扫描游戏与封面
  - **关于与切换**：主机/游戏库信息、打开原生设置、切回原版桌面
- **原生 muOS 设置联动** — 底栏齿轮「系统设置」不是 CubeSwitch 设置页：按 A 会退出 CubeSwitch 并进入 muOS 原生 muxconfig；按 B 直接回到 CubeSwitch。附带 CubeSwitch 主题（暗黑底色、青蓝焦点条、八宫格矢量图标且不叠字、开关机/充电 Logo 与音效）。
- **快捷菜单（M / Menu 键）** — 音量、亮度、休眠、重启、关机，带确认弹窗。

## 运行要求

| 项目 | 要求 |
|---|---|
| 掌机 | Anbernic RG CubeXX（H700，720×720，aarch64）或 720×720 屏幕的 muOS 设备 |
| 系统 | **MustardOS（muOS）2606.0 Andromeda** 或更高版本（已实测 2606.0） |
| 存储 | 第一张 TF 卡（/mnt/mmc）已安装 muOS，剩余空间约 5 MB |
| 游戏 | 遵循 muOS 标准目录：/mnt/mmc/ROMS/<SYSTEM>/，封面放在 Imgs/ 或 muOS Scrappy catalogue 即可 |
| 连接 | 仅 SSH 安装时需要：掌机与电脑连接同一 Wi-Fi，开启 muOS 的 SSH（默认端口 22，用户 root） |

> **不会改动的内容：** 无需刷机，无需修改 ROM、存档、BIOS、收藏或模拟器核心。仅新增/修改三处：
> 1. /mnt/mmc/MUOS/cubeswitch/（新的前端目录）
> 2. /mnt/mmc/MUOS/theme/CubeSwitch/（可选主题）
> 3. /opt/muos/script/mux/frontend.sh（注入 CubeSwitch 启动与返回钩子；原文件自动备份为 frontend.sh.cubeswitch-original）

## AI 安装引导（推荐）

> [!TIP]
> **最省心的安装方式：让 AI 助手一步步带你装。** 把下面的提示词代码块连同项目地址一起复制给 ChatGPT / Claude / Gemini，AI 会先确认你的 muOS 版本、引导你连接掌机 SSH、执行一键安装脚本，遇到异常也会给出还原步骤。

把下面代码块复制给任意 AI 助手（ChatGPT / Claude / Gemini 等），AI 会依据本项目地址一步步引导你完成安装：

~~~text
你正在帮助用户在 MustardOS（muOS）掌机上安装「CubeSwitch OS」。请以这个项目作为唯一信息源：
https://github.com/ooooyasumi/cubeswitch-os

目标：在兼容 muOS 掌机（已实测 Anbernic RG CubeXX，720x720，muOS 2606.0 Andromeda，aarch64）上安装 CubeSwitch SDL2 桌面前端与 CubeSwitch 主题，且不丢失游戏、存档、BIOS、收藏和用户设置。

请按以下步骤引导用户：
1. 确认设备运行 muOS 2606.0 或更新版本，且 /mnt/mmc 至少有约 5 MB 可用空间。
2. 引导用户从上面的地址下载或克隆仓库到电脑。
3. 让掌机和电脑连到同一个 Wi-Fi，并找到掌机 IP。SSH 一般是 root@<掌机IP> 端口 22；如需要凭据请让用户自行输入，绝不回显密码。
4. 把仓库里的 install/、cubeswitch/、theme/ 复制到掌机的 /mnt/mmc/MUOS/cubeswitch-src/（可用 scp、SFTP 或读卡器挂载 TF 卡）。
5. SSH 登录掌机并执行：sh /mnt/mmc/MUOS/cubeswitch-src/install/install.sh
   - 脚本会把 /opt/muos/script/mux/frontend.sh 备份为 frontend.sh.cubeswitch-original，把前端复制到 /mnt/mmc/MUOS/cubeswitch，把主题复制到 /mnt/mmc/MUOS/theme/CubeSwitch，写入 enabled=1 并 sync。
6. 可选步骤：在 muOS 设置 → 主题中选择 CubeSwitch，让原生设置也使用暗黑青蓝主题。
7. 重启掌机，确认 CubeSwitch 正常启动。告诉用户如何打开 CubeSwitch 设置（首页游戏行按上选中左上角头像后按 A）、如何进入原生 muOS 设置（底栏齿轮按 A）以及如何按 B 返回 CubeSwitch；如何切回原版桌面（首页底栏 → 电源 → 切回原版桌面）。
8. 如果出现异常，引导用户用 frontend.sh.cubeswitch-original 还原 frontend.sh，或删除 /mnt/mmc/MUOS/cubeswitch/enabled 后重启。

重要安全规则：
- 不要修改 /opt/muos/frontend/muxfrontend（muOS 会校验完整性）。
- 覆盖 frontend.sh 之前必须备份（install.sh 已内置备份）。
- 不要删除或覆盖用户的 ROM、存档、BIOS 或设置。
- CubeSwitch 需要 720x720 的 muOS 设备；如果用户的分辨率或 muOS 版本不符，请先提醒风险。
~~~

想自己手动安装？直接跳到 [安装方法](#安装方法)。

## 安装方法

### 1. 准备掌机
1. 确认掌机已启动过 **muOS 2606.0**，并已连接 Wi-Fi。
2. 在 muOS 设置中开启 **SSH**（端口 22，用户 root）。
3. 在 muOS 状态/网络界面或路由器后台找到掌机 IP（例如 192.168.1.50）。

### 2. 将项目复制到掌机
下载或克隆本仓库，把 cubeswitch/、theme/、install/ 三个目录复制到掌机第一分区任意目录（例如 /mnt/mmc/MUOS/cubeswitch-src/）：

~~~sh
scp -r install cubeswitch theme root@<掌机IP>:/mnt/mmc/MUOS/cubeswitch-src/
~~~

也可以直接读卡器挂载 TF 卡，把这三个目录复制到 /mnt/mmc/MUOS/cubeswitch-src/。

### 3. 在掌机上执行安装脚本
~~~sh
ssh root@<掌机IP>
sh /mnt/mmc/MUOS/cubeswitch-src/install/install.sh
~~~

安装脚本会：
- 复制前端脚本、图标、音效和桌面入口到 /mnt/mmc/MUOS/cubeswitch/；
- 复制主题到 /mnt/mmc/MUOS/theme/CubeSwitch/；
- 写入 enabled=1 启用 CubeSwitch；
- 将 /opt/muos/script/mux/frontend.sh 备份为 frontend.sh.cubeswitch-original 后替换为带钩子的版本；
- 执行 sync。

### 4. 启用主题（推荐）
安装脚本不会擅自改当前主题。需要原生设置也呈现暗黑青蓝风格时：打开 **muOS 设置 → 主题 → 选择 CubeSwitch**（或把设备上的 /opt/muos/config/theme/active 改为 CubeSwitch）。中文显示请保留 muOS 原有中文字体设置。

### 5. 重启
执行 reboot，重启后 frontend.sh 会在 launcher 动作下自动进入 CubeSwitch。首次启动会扫描 /mnt/mmc/ROMS 生成 /mnt/mmc/MUOS/cubeswitch/library.json（4000+ 游戏的大库首次全量扫描可能约 1 分钟）。之后把新 ROM 放到 ROMS/<SYSTEM>/ 顶层即可，前端会在约 30 秒内自动检测变化并在后台刷新游戏列表；也可以在 CubeSwitch 设置里手动「重新扫描游戏与封面」。

## 使用方法

### 按键说明
| 按键 | 功能 |
|---|---|
| 方向键 / 左摇杆 | 切换光标（支持长按连发） |
| A | 开始游戏 / 确认 / 聚焦头像时打开 CubeSwitch 设置（相册中查看图片、播放视频或勾选） |
| B | 返回 / 取消 / 从原生设置返回 CubeSwitch |
| X | 收藏/取消收藏（相册中删除当前文件；多选时删除所选） |
| Y | 打开筛选与排序抽屉（相册中打开类型筛选） |
| SELECT | 相册中进入/退出多选模式（A 勾选、X 删除所选） |
| L1 / R1 | 全部游戏中翻页（列表为上下翻页，横排为左右翻页） |
| L2 / R2 | 切换游戏库缩放布局 |
| M / Menu | 快捷菜单（音量、亮度、休眠、重启、关机） |

### 打开 CubeSwitch 设置
- 在首页游戏行按 **上** 聚焦左上角个人头像（出现青蓝呼吸光环和「CubeSwitch 设置」提示）。
- 按 **A** 打开 CubeSwitch 精简设置，按 **B** 返回首页。

### 打开原生 muOS 设置
- 在首页底栏选中齿轮图标（系统设置）按 **A**，CubeSwitch 退出并进入 muxconfig。
- 在 muxconfig 中按 **B** 即可直接返回 CubeSwitch。

### 切回原版桌面
- 首页底栏选择 **电源 → 切回原版桌面**，会移除 enabled 标记并回到 muOS 原版桌面。
- 想重新启用，执行 printf '1' > /mnt/mmc/MUOS/cubeswitch/enabled（或从 Applications 里的 CubeSwitch 桌面入口返回）并重启。

### 相册
- 首页底栏选择相册图标进入。相册自动收录系统截图（`/mnt/mmc/MUOS/screenshot/`）与用户媒体（`/mnt/mmc/MUOS/album/`，以及 `video`/`videos`/`pictures`）。
- 顶行圆形游戏筛选条：按 **上** 聚焦后用左右 / L1R1 切换游戏（「全部」「其他」或具体游戏）；按 **Y** 打开类型筛选（全部 / 图片 / 视频），按 **A** 确定。
- 网格中按 **A** 查看图片或播放视频；**L1/R1** 整页翻页；**X** 删除当前文件（弹出确认框）；**SELECT** 进入多选模式，**A** 勾选 / 取消，**X** 删除所选（弹出确认框），**B** 或 **SELECT** 退出多选。
- 图片查看器：左右切图，**A/X** 显示或隐藏信息，**L2/R2** 缩放；视频全屏播放：**A** 暂停，**B** 退出，左右 ±5 秒，L1/R1 ±10 秒，X/Y 静音。

## 卸载与恢复
~~~sh
rm -rf /mnt/mmc/MUOS/cubeswitch
rm -rf /mnt/mmc/MUOS/theme/CubeSwitch
if [ -f /opt/muos/script/mux/frontend.sh.cubeswitch-original ]; then
  cp -f /opt/muos/script/mux/frontend.sh.cubeswitch-original /opt/muos/script/mux/frontend.sh
  chmod 755 /opt/muos/script/mux/frontend.sh
fi
sync
reboot
~~~
如需恢复默认主题，在 muOS 设置 → 主题中选回 MustardOS 即可。

## 注意事项

- **不要修改 /opt/muos/frontend/muxfrontend**：muOS 会校验该二进制完整性。CubeSwitch 不触碰它，只通过 frontend.sh 与之协同工作。
- **先备份**：install.sh 会自动备份 frontend.sh；首次安装也建议备份整个 /mnt/mmc/MUOS/ 或 SD 卡。
- **游戏与存档**：启动游戏走 muOS Pickles，原有游戏设置、遮罩、着色器与存档都会保留；CubeSwitch 不会删除或改写 ROM、BIOS 和存档。
- **封面**：CubeSwitch 从 ROMS/<SYSTEM>/Imgs|imgs|Images/（同名匹配）和 muOS Scrappy catalogue（/mnt/mmc/MUOS/info/catalogue/<SYSTEM>/box/）读取封面；没有封面的游戏会显示主机占位卡。
- **主题回退**：theme/CubeSwitch 刻意复用系统 MustardOS 的图标素材回退机制，不复制 100MB+ 的 glyph 资源，只提供配色方案、网格图标、开机/充电图与音效。
- **分辨率**：针对 720×720 设计，其他分辨率未验证。
- **启动失败兜底**：frontend.sh 在 CubeSwitch 启动失败时会自动回退到原版 muxfrontend；也可以删除 /mnt/mmc/MUOS/cubeswitch/enabled 后重启回到原版桌面。

## 项目结构

~~~text
.
├── cubeswitch/
│   ├── cubeswitch.py          # SDL2 Switch 风格前端（界面、输入、异步封面缓存）
│   ├── settings_panel.py      # CubeSwitch 精简设置面板（头像菜单）
│   ├── indexer.py             # 快速 ROM/封面索引器
│   ├── launch_cubeswitch.sh   # 启动钩子：拉起 cubeswitch 并处理 LAUNCH/ACTION/APP/MEDIA/POWER
│   ├── album_mpv_input.py     # 相册视频：把手柄输入转发到 mpv IPC
│   ├── assets/
│   │   ├── icons/             # 界面图标与主机占位图（含默认头像）
│   │   └── sounds/            # 按键音效
│   └── desktop_entry/CubeSwitch/  # muOS Applications 里的返回入口
├── theme/CubeSwitch/          # muOS 主题：暗黑配色、网格 SVG、开关机/充电图、音效
├── install/
│   ├── install.sh             # 掌机端一键安装脚本
│   ├── frontend.sh.cubeswitch # 修改后的 /opt/muos/script/mux/frontend.sh
│   └── cubeswitch-logo.png    # 项目图标
├── docs/screenshots/          # 真机实拍截图（720x720）
├── VERSION                    # 0.2.0
├── CHANGELOG.md / CHANGELOG.zh-CN.md
└── README.md / README.zh-CN.md
~~~

## 开发与校验

CubeSwitch 使用纯 Python 3 + ctypes，无需编译。可执行语法检查：

~~~sh
python3 -m py_compile cubeswitch/cubeswitch.py cubeswitch/settings_panel.py cubeswitch/indexer.py cubeswitch/album_mpv_input.py
sh -n cubeswitch/launch_cubeswitch.sh
sh -n install/frontend.sh.cubeswitch
~~~

掌机运行时自带 SDL2/SDL2_image/SDL2_ttf/SDL2_mixer 与 /usr/bin/python3，launch_cubeswitch.sh 会用 python3 -S -m cubeswitch 启动。在装有 SDL2 的 Linux/macOS 主机上也可以用 SDL_VIDEODRIVER=dummy 做无界面逻辑冒烟测试。

## 更新日志

见 [CHANGELOG.zh-CN.md](./CHANGELOG.zh-CN.md)（[English](./CHANGELOG.md)）。

## 许可

[MIT](./LICENSE) © CubeSwitch contributors。Nintendo Switch 是 Nintendo 的商标；本项目为爱好者自制 UI，与 Nintendo 无任何关联。
