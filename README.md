# 卫星总图与方案插图 · Satellite Project Overview

将项目线路与卫星或正射底图整理成适合汇报、PPT和A4附件的工程总览：蓝色主管配白边、重点接驳与穿越节点、按文字收紧的说明框，以及半透明河道或项目区域。默认样式、可运行工具与合成示例均在本仓库。

技能由智能体理解工程资料和选择图面表达，绘图脚本按明确输入落图。线路、河道及项目范围须由本项目资料确认；示意图不替代设计图或测量成果。公开示例是虚构数据，不含真实工程底图与坐标。

## 用 Codex 安装（推荐）

当前正式主线：**v0.4.0**。 [安装、工具与回退指南](skills/satellite-project-overview/references/quick-start.md) · [版本记录](CHANGELOG.md)。

在需要安装的电脑上打开 Codex，发送：

> 请从 https://github.com/capskov/satellite-project-overview 安装 `skills/satellite-project-overview` 技能。

Codex 可以调用内置 skill-installer 完成安装。安装后开始新一轮对话；需要时输入 `$satellite-project-overview`，或者直接说“按默认卫星总图风格做”。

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

## 风格库（A/B/C，0.4.0 保持原外观）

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
