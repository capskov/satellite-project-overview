# Satellite Project Overview · 工程卫星总图与汇报插图

**Agent-first engineering map illustration — from CAD/GIS and satellite imagery to presentation-ready static maps.**

面向 AI Agent 的工程制图技能：以原有 CAD/DWG/DXF 设计资料及真实卫星、正射影像为基础，自动化完成工程信息梳理、地图表达、标签排版、引线优化和静态成果交付。

**不是交互地图编辑器，也不是通用 GIS 分析软件。** Agent 是设计师，程序是按需使用的计算和渲染助手。

[English documentation](README.en.md) · [安装与使用](#用-codex-安装推荐) · [风格库](#风格库abc) · [Agent Skill](skills/satellite-project-overview/SKILL.md) · [版本记录](CHANGELOG.md)

![实际绘图工具生成的工程总图合成示例](skills/satellite-project-overview/assets/example-overview.png)

*公开合成示例，用于展示工程总图的视觉表达；不是实际项目的测量或设计成果。*

## 面向哪些任务？

| 工程类型 | 常见交付成果 |
|---|---|
| 市政给水、排水、综合管线、管线迁改 | 管线走向、接驳与穿越节点、实施范围、项目总览 |
| 公路、城市道路、桥梁、铁路、交通工程 | 线路方案、道路改造、分期实施、关键控制点示意 |
| 园区、片区开发、公共设施及基础设施 | 项目区位、服务对象、建设范围、设施分布 |
| 工程汇报与出版 | 大幅展示挂图、项目 PPT 插图、方案汇报、设计说明书、A4 附图 |

原始输入可以是 CAD/GIS 工程几何、卫星或正射底图及设计资料；DWG 读取需要当前环境可用的 CAD 工具，不是本技能内置解析器。优先保留真实配准与工程锚点；无卫星图时也可制作明确标为示意的矢量总图。默认交付高清 PNG 和可编辑 SVG（影像仍为栅格），按需要配合其他工具输出 PDF 或 PPT。

## 为什么不是普通地图生成器？

| 方向 | 常见目标 | 本项目的区别 |
|---|---|---|
| Web 地图、交互式 GIS | 图层切换、浏览、查询、手工编辑 | 以可直接插入汇报及印刷的静态工程图件为目标 |
| 通用 GIS Agent | 空间分析、地理数据处理、专题制图 | 重点是既有设计成果的工程语义与视觉表达，非通用分析 |
| 通用自动标签工具 | 减少重叠、自动排列文字 | 工程标签框、四边偏侧钝角、无折点直引线、工程几何保护、整体审美 |
| 图像生成或地图海报 | 视觉效果、地理艺术表达 | 真实设计锚点和工程线位可追溯，采用确定性 SVG/PNG 渲染，而非生成图片替代工程数据 |

以上为不同工具类别的定位区别，并非断言其他项目不具备相关能力。

## 核心特点

- **Agent 主导自动化**：根据资料判读线路、节点、河道、道路、桥梁、铁路、工程范围及工程量；信息须有依据，不编造。选择风格、组合构图、检查实际成图，不要求人手工逐个拖动标签。
- **工程真实性**：CAD/GIS 真实几何、原始 TIF/GeoTIFF 或其他影像配准；精确叠加时不移动工程锚点、不任意概化设计线位。
- **固定视觉风格**：A 工程白卡、B 现代轨道交通、C 地理编辑式。固定 SVG 风格卡可先选择，不重复生图。
- **专业注记**：框体随文字收紧，四边偏侧钝角连接，无折点直引线，节点符号与穿越表达、标签错层及保护区避让。
- **复杂局部布局**：按需调用连锁腾挪、局部联合重排、候选接点搜索及锁定；短引线优先，极端密集允许较长直线，必要标签不能静默丢弃。
- **静态出版表达**：依据工程内容组织标题、图例、关键工程量、指北针和比例尺（有可靠依据时），保留地物与设计线路的视觉层次；复核大幅挂图及缩小到 PPT/A4 后的可读性。

## Agent 工作方式

```text
CAD/GIS 设计几何 + 原始卫星/正射影像 + 工程资料
   → Agent 判读、核实坐标与工程语义
   → 选择风格、全局构图、测量标签与保护区
   → 按需调用排版辅助工具（连锁腾挪 / 联合搜索）
   → SVG / PNG 渲染 → Agent 看图复核 → 静态交付
```

本项目不是独立桌面软件或常驻服务。既有 CAD 工具可配合使用；不自动安装 CAD，不需要为了插图修改原始设计。简单图由 Agent 直接完成，复杂图可组合已有工具或自行编写辅助程序。C 风格仍由 Agent 生成 SVG；A/B 有专用渲染脚本。技能不替代设计图、测量或工程量核定。

## 用 Codex 安装（推荐）

当前正式主线：**v0.4.1**（定位、检索与安装文档更新；v0.4.0 算法不变）。 [安装、工具与回退指南](skills/satellite-project-overview/references/quick-start.md) · [版本记录](CHANGELOG.md)。

在需要安装的电脑上打开 Codex，发送：

> 请从 https://github.com/capskov/satellite-project-overview 安装 `skills/satellite-project-overview` 技能。

Codex 可以调用内置 skill-installer 完成安装。安装后开始新一轮对话；需要时输入 `$satellite-project-overview`，或者直接说“按默认卫星总图风格做”。

## 通过通用 Skills CLI 安装

支持 Agent Skills 的客户端可通过通用安装器从 GitHub 安装（需要 Node.js/npm；具体目标客户端由安装器选择）：

```sh
npx skills add capskov/satellite-project-overview --list
npx skills add capskov/satellite-project-overview --skill satellite-project-overview
```

也可在支持文件型 Skills 的 Agent 中直接提供仓库路径，或手动安装完整技能目录。该命令按公开 CLI 文档编写；本仓库尚未独立验证每个客户端的安装。通过 CLI 的真实安装有助于 [skills.sh](https://skills.sh/) 收录；不代表已经被目录审核或上架。

## 手动安装

从本仓库 GitHub 页面选择 **Code → Download ZIP**，解压后，将 `skills/satellite-project-overview` 整个文件夹复制到：

- Windows：`%USERPROFILE%\.codex\skills\satellite-project-overview`
- macOS / Linux：`~/.codex/skills/satellite-project-overview`

若设置了 `CODEX_HOME`，应放到 `$CODEX_HOME/skills/satellite-project-overview`。安装后确认文件夹内直接有 `SKILL.md`、`assets`、`references`、`scripts`、`examples` 和 `tests`；不要多套一层文件夹。原位置已有同名技能时先备份，按需选择更新，不要覆盖自己修改的内容。

技能本身是指引和工具，不会自动安装CAD或开启服务。用自然语言发任务，例如：

> 根据给水DWG和卫星底图制作汇报总图，标出水源、园区、两处过河，以及我指出的铁路和桥梁，按默认卫星总图风格输出高清图片。

CAD读写使用当前环境支持的工具。仓库推荐可选配合 [CAD Agent Foundation](https://github.com/capskov/cad-agent-foundation)；它需要另行安装，本技能不自动安装或更改CAD配置。

## 图像生成工具

技能目录的 `scripts/render_overview.py` 按显式配置生成 PNG 和 SVG。需要 Python 3.10+、Pillow、背景影像及可用的系统字体；具体配置、坐标空间和运行命令见[绘图配置](skills/satellite-project-overview/references/render-config.md)。工具不会自动识别河岸或决定工程线路。

参考设计和细节见 [SKILL.md](skills/satellite-project-overview/SKILL.md)、[样式与排版](skills/satellite-project-overview/references/visual-style.md)。

## 风格库（A/B/C）

原默认 A 保留原视觉样式。B **现代轨道交通风格 v1.1.0**（用户确认的较大圆角、粗白边版本），可直接说“按卫星总图 Skill 的 B 风格，细长三角直指节点，底部双色分期尺”。

![B 现代轨道交通风格合成示例](skills/satellite-project-overview/assets/styles/rail-transit/example-preview.svg)

[风格选择与样张](skills/satellite-project-overview/references/styles.md) · [B 风格详细工作流](skills/satellite-project-overview/references/styles/rail-transit.md)。B 使用 Node.js 18+ 的独立 SVG 标注工具，已有 A 的 Python 工具不变。样张全部为合成数据。


新增 C **地理编辑式工程总图**。三种风格共享 [公共排版系统](skills/satellite-project-overview/references/layout-system.md)；A/B 旧样张保持，新增四边显式连接、钝角及符号净空规则，B 新图例按实际项目配置。指北针建议有依据时加入，比例尺按用途和最终纸面换算。

![固定 A/B/C 风格卡（无卫星底图）](skills/satellite-project-overview/assets/style-gallery.svg)

未指定风格时展示已保存的 SVG 样张并推荐，默认 A；明确选择或要求直接做时不重复询问。不需要现场重画风格卡。C 暂无专用通用 CLI。

## v0.4.0：Agent 辅助密集标注排版

可选辅助程序，不替代 Agent 的工程理解与审美判断。新增四边联合接点搜索、多标签连锁腾挪、Agent 指定局部联合重排、锁定与失败报告。极端密集允许个别较长直引线，仍须无折点、钝角、无碰撞、锚点固定、必要标签完整。原 A/B 渲染器、风格卡及默认 A 不变。

![审核通过的合成压力测试](skills/satellite-project-overview/examples/dense-quarter/approved.svg)

[使用说明](skills/satellite-project-overview/references/agent-assisted-layout.md) · [测试记录](skills/satellite-project-overview/references/release-verification-0.4.0.md)

仅调用辅助工具时需要 Python 3.10+ 与 `shapely>=2,<3`；原有 A/B 出图不增加强制依赖。

```sh
python -m pip install -r skills/satellite-project-overview/requirements-layout.txt
python skills/satellite-project-overview/scripts/assist_layout.py skills/satellite-project-overview/examples/dense-quarter/scene.json result.json
python -m unittest discover -s skills/satellite-project-overview/tests -v
```

## 检索与复用

适用检索场景：CAD 转卫星总图、DWG/DXF 工程总览图、工程卫星图标注、管线迁改汇报插图、工程标签避让与引线排版；英文参见 [English README](README.en.md)，包含 engineering project overview map, CAD-to-satellite map, infrastructure presentation graphics, cartographic callouts, dense label placement, static SVG map illustration。若此技能解决了你的实际工程制图问题，欢迎 Star、提交可复现的匿名示例或反馈，不要公开真实项目敏感资料。
