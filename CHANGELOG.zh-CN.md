# 更新日志

<p>
  <a href="./CHANGELOG.md">English</a>
  &nbsp;|&nbsp;
  <strong>简体中文</strong>
  &nbsp;·&nbsp;
  <a href="./README.zh-CN.md">返回 README</a>
</p>

**CubeSwitch OS** 的所有重要变更都记录在此文件中。

---

## [未发布]

### 修复
- 收藏星标改为纯金色五角星（去掉蓝色圆环），封面右上角星标放大，全部游戏列表最右侧显示收藏星标。
- 启动游戏现在严格遵循 muOS 的「存档状态启动 / 启动项」设置（`visual/launch_swap`）：按原生 `repeat_delay` 阈值区分短按 A 与长按 A，并照搬原生前端相同的 `launch_flag` 映射表写入或移除 `/tmp/ra_no_load`，使 Pickles 仅在设置要求不加载存档时传入 `--fresh`、RetroArch 仅在此时关闭 `savestate_auto_load`。

---

## [0.1.0] - 2026-12-17


### 新增
- CubeSwitch OS 首个公开版本：面向 MustardOS（muOS 2606.0+）的 Switch 风格 720×720 SDL2 前端。
- 首页：Switch 风格封面横排、顶部状态栏（时间/Wi-Fi/电池，充电时亮草绿填充并在电池右侧显示白色小闪电）、底部快捷圆形按钮与按键提示。
- 左上角头像设置入口（首页游戏行按上 + A）：外观与音效、游戏库、关于与切换三类精简设置。
- 全部游戏四种布局（列表+预览、小网格、三列网格、横排），支持收藏（X）、筛选/排序抽屉（Y），方向键与肩键均可翻页。
- 以光标为中心向四周展开的异步封面解码优先级队列、后台预取、每帧上传预算、TTF_SizeUTF8 截断测宽与筛选状态延迟落盘，高速翻页更流畅。
- 通过 frontend.sh 钩子接入原生 muOS 设置并按 B 直返 CubeSwitch；附带 CubeSwitch 主题（暗黑青蓝配色、网格矢量图标、开关机/充电图与音效）。
- 干净的安装脚本（`install/install.sh`），自动备份 frontend.sh。
- 开源版默认通用头像；移除个人设备型号与游戏种子数据。

### 修复
- 退出游戏后的预热多帧刷新，解决首帧黑屏需按键才显示的问题。
- 进入原生设置后再返回 CubeSwitch 的安全退出监听竞态问题。
- 原版二宫格八块图标缺失与文字重叠问题。
- 电池填充上下留空问题。
