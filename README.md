# plain-report-ppt（朴素单位汇报 PPT 技能）

原版技能 `plain-report-ppt` 的 GitHub 分发仓库，方便在新电脑上免手动拷贝直接安装。

- 技能用途：制作科研院所 / 单位工作汇报 PPT（微软雅黑、字号 ≥18pt、大段文字框、5 种朴素公文样式、无 AI 感卡片与渐变）。
- 内置 5 个可编辑 `.pptx` 样式样板（位于 `assets/templates/`），附 PPTD 生成脚本与交付后字体/字号核验脚本。

## 新电脑一键安装（推荐）

> 下面的一键命令固定指向已实测验证的提交版本（避免 GitHub raw 分支缓存延迟），脚本内部会自动下载配套安装包并校验 SHA-256。

在新电脑打开 PowerShell，直接运行：

```powershell
irm "https://raw.githubusercontent.com/yystuio/plain-report-ppt-skill/41b3277c9598cf31d6f7fec6566db594fe888018/install_from_github.ps1" | iex
```

或者直接在新电脑的 Kimi 里发这句话：

> 请用 PowerShell 执行 `irm "https://raw.githubusercontent.com/yystuio/plain-report-ppt-skill/41b3277c9598cf31d6f7fec6566db594fe888018/install_from_github.ps1" | iex`，把 plain-report-ppt 技能安装到本机 Kimi 技能目录，并告诉我自检是否通过。

安装脚本会自动完成：

1. 从 GitHub 下载 `plain-report-ppt.skill` 并校验 SHA-256：
   `5cdb9f949b12e72c09e0d42326122786df443442d18dfe0beb8a4677e90938e3`
2. 安装到 `%APPDATA%\kimi-desktop\daimon-share\daimon\skills\plain-report-ppt`。
3. 若该目录已有旧版，自动备份到 `skills` 同级外的 `skill-backups` 目录。
4. 自检：运行 `verify_pptx.py` 校验内置模板，并运行 `build_plain_deck.py` 生成测试 PPTD。

### 参数与依赖

- 依赖 Python 3.10+ 和 PyYAML（生成脚本与自检用到；如缺依赖请运行 `python -m pip install pyyaml`）。
- 指定 Python 路径（先把脚本下载到本地再运行）：
  ```powershell
  irm "https://raw.githubusercontent.com/yystuio/plain-report-ppt-skill/41b3277c9598cf31d6f7fec6566db594fe888018/install_from_github.ps1" -OutFile "$env:TEMP\install_prp.ps1"
  powershell -ExecutionPolicy Bypass -File "$env:TEMP\install_prp.ps1" -PythonExe "C:\path\to\python.exe"
  ```
- 安装完成后**重启 Kimi 桌面端或新开一个对话**，通过“写汇报 PPT / 去 AI 感 PPT”等需求触发（也可在对话中明确指定使用 `plain-report-ppt`）。

## 手动安装

```bash
git clone https://github.com/yystuio/plain-report-ppt-skill.git
```

将仓库内的 `plain-report-ppt` 文件夹整个复制到 `%APPDATA%\kimi-desktop\daimon-share\daimon\skills\` 下即可（也可直接解压 `plain-report-ppt.skill`，它本质是 zip 包）。

## 说明

本技能只负责内容与视觉规范，实际新建 / 改造 / 交付 PPT 仍遵循 Kimi 平台当轮的 `kimi-slides` / `pptx-surgical` 路由规则（详见 `SKILL.md`）。
