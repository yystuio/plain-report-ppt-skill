---
name: plain-report-ppt
description: 制作或改造“去 AI 感”的科研院所/单位工作汇报 PPT（微软雅黑、字号不小于 18pt、大段文字框优先、朴素蓝白/藏青顶栏/公文/墨蓝/黑白样式，无渐变纹理与卡片矩阵）。Use when the user asks for a 单位汇报、科研汇报、技术方案、工作汇报 PPT，或提出“去 AI 味、不像模板、朴素一点、全用微软雅黑、文字不小于 18PT、用整段文字框代替小文本框”等要求，或要求把做好的 PPT 规范保存/复用为模板风格。
---

# Plain Report PPT（朴素单位汇报 PPT）

## 平台路由约束（必须先遵守）

本 skill 只负责内容结构与视觉规范，**不替代平台 PPT 路由与交付规则**：

1. 同时加载 `kimi-slides` skill 以获取当轮有效的 CLI 与校验规范。
2. **新建 PPT**：走 PPTD 生成 → `kimi-slides check` → 当轮 `<ppt-delivery-command>` 指定的 `request_delivery.py`。不得用 `kimi-slides` CLI 或 python-pptx 私自导出 pptx 冒充交付。`status` 为 `done` 且 `skipped` 为空时，只使用 `deliveries` 中返回的 `deliveryPath`（格式为 `pptx`）作为交付链接，并在回复末尾输出指向该 PPTX 的 `<KIMI_REF type="kimi-slides" path="..." />`。
3. **改造已有 `.pptx`**：严格按当轮 `<pptx-routing-hint>` 处理——有对齐工作副本则改工作副本的 `.pptd`/`.page` 并运行 `request_fold.py`，只有目标出现在 `folded` 或 `synced` 中才算完成；无对齐工作副本则按提示用 `pptx-surgical`。绝不自行 `kimi-slides convert`。
4. **写回前检查文件锁**：若目标 `.pptx` 被 PowerPoint/WPS 打开（同目录存在 `~$文件名.pptx` 或 `open(path, 'r+b')` 抛 `Permission denied`），不要杀进程、不要删锁文件、不要改走另存覆盖。如实告知用户“文件正被打开，请关闭后我再写入”，等工作副本就绪、文件解锁后再执行 fold。
5. 文字较长且内容较密时**拆页**，绝不为了塞进一页把字号缩到 18pt 以下。

## 硬性规范（默认，用户明确指定其他值时以用户为准）

- **字体**：全部 `微软雅黑`。每个 text 元素的 `content.fontFamily` 必须显式写 `微软雅黑`（**封面标题、副标题、落款最容易漏**，漏了会回退成 MiSans）；主题 `textStyles` 和 `tableStyles` 里的 `fontFamily` 也全部写 `微软雅黑`。
- **字号**：内页正文 20pt（空间紧张时最低 18pt），内页标题 27–28pt，封面标题 40–44pt，落款 20–22pt。页码默认不加；如加页码也必须 ≥18pt。表格字号同样 ≥18pt。
- **大段文字框优先**：每个内容页正文放进**一个**大文字框（`bounds: [48, 98, 864, 414]`），内用 `<p><strong>加粗引导词：</strong>正文……</p>` 分段，`lineHeight: 1.3`，`marginTop` 8–12。只有确实适合左右对照时才用两个大文字框。流程链在段落中用 `→` 写出，不画一堆小框。
- **标题**：用“一、二、三……”公文编号＋名词性短语（如“五、监测分区与样地布设”），避免口号式标题和疑问句。
- **去 AI 感禁忌**：不用深色渐变封面、波浪纹理、彩色圆角卡片矩阵、彩色小标签（kicker）、图标堆砌、右上角装饰字、过小的密排表格。默认纯白背景。
- 封面落款单位用 `汇报单位：××××××` 占位时，在回复中提醒用户替换；可主动问一次实际单位名，但不要为问名字阻塞交付。

## 五种内置样式与样板文件

五种样式具体坐标和颜色见 [references/styles.md](references/styles.md)。用户未指定时默认用 **样式 2（藏青顶栏）** 或 **样式 1（经典蓝白）**：

1. 经典蓝白（深蓝 `#1F4E79` 标题＋细蓝线）
2. 藏青顶栏（`#1B365D` 顶部色条白字标题）
3. 深灰公文（黑灰标题＋粗细双线＋纯黑正文）
4. 海洋墨蓝（`#0F4C5C` 标题＋左侧短竖条）
5. 黑白极简（纯黑标题＋灰线，无彩色）

`assets/templates/` 下附有对应的 5 个可编辑 `.pptx` 样式样板（封面、目录、大段正文页、18pt 表格页、双栏文字页、结束页），可直接发给用户预览挑选，或复制作为参考文件（**不要**为了改它们而违反第 3 条的 convert 禁令；新建 deck 直接用下面的生成脚本产出 PPTD 即可）。

## 标准工作流（新建 PPT）

1. 明确主题、页数倾向（默认 20–24 页，封面＋正文＋结束页）和样式编号（默认 2）。内容要写实、给具体方法/参数/标准依据；不确定的标准文号或参数先搜索核实，核实不了就注明“以现行正式文本为准”。
2. 在工作区写一个 JSON 规格文件（如 `work/xxx_spec.json`），结构见 `scripts/build_plain_deck.py` 顶部 docstring：`title`、`subtitle`、`unit`、`date`、`style`（1–5）、`slug`、`slides`（每项 `title` + `paras` 列表，`paras` 元素为 `[引导词, 正文]` 二元组）。
3. 运行生成脚本（会强制所有文字微软雅黑、字号 ≥18，并自动在 20pt/18pt 间按行高预算选择）：
   ```bash
   python "<本 skill 目录>/scripts/build_plain_deck.py" work/xxx_spec.json <out_dir>
   ```
4. 校验并抽查渲染效果：
   ```bash
   kimi-slides check <out_dir> -s all
   kimi-slides screenshot <out_dir>/<slug>.pptd -o <临时截图目录> --format jpg --scale 1.3
   ```
   截图放到工作区的临时目录或系统临时目录，不要留在 PPTD 文件夹里。用 `ReadMediaFile` 至少查看封面、文字最长的一页、结束页；有溢出或拥挤就精简该页段落或拆成两页，再重跑 `check`。
5. 按当前会话 `<ppt-delivery-command>` 原样执行 `request_delivery.py`（注意用会话给的 `--conversation-key` 和刚生成的 `.pptd` 绝对路径），确认 `skipped` 为 `[]`。
6. **交付后核验**（可选但推荐）：
   ```bash
   python "<本 skill 目录>/scripts/verify_pptx.py" "<deliveries 返回的 deliveryPath>" --font 微软雅黑 --min-pt 18
   ```
   必须 `ok: True`。若出现非微软雅黑字体或 <18pt 字号，回到 PPTD 找出漏写 `fontFamily` 或 `fontSize` 的元素修正后重新交付。
