# 安装、使用与版本回溯

## 安装
使用支持文件型 Agent Skills 的客户端（如 Codex）。安装完整 `skills/satellite-project-overview` 目录，而不是只复制 SKILL.md。其他 Agent 可将该目录放到客户端识别的 skills 位置，或显式要求读取 SKILL.md；是否能自动发现技能取决于客户端。升级前备份本地修改，重开会话确认版本。无需启动常驻服务。

Windows Codex 默认位置：`%USERPROFILE%\.codex\skills\satellite-project-overview`。macOS/Linux 默认：`~/.codex/skills/satellite-project-overview`。设置 CODEX_HOME 时使用其 skills 子目录。

## 通用 Skills CLI（另选安装方法）

```sh
npx skills add capskov/satellite-project-overview --list
npx skills add capskov/satellite-project-overview --skill satellite-project-overview
```

该方法依据公开 CLI 用法提供，尚未逐一实测所有客户端。安装后核验 `SKILL.md` 版本和目录完整性。当前 v0.4.1 为文档及发现性更新，核心计算与 v0.4.0 相同。

## 工具按需使用
| 任务 | 入口 | 环境 |
|---|---|---|
| 风格选择 | [固定 SVG 卡](../assets/style-gallery.svg) | 无需现场重画 |
| A 白卡出图 | [render_overview.py](../scripts/render_overview.py) | Python 3.10+、Pillow、可用字体 |
| B 一体三角出图 | [render_rail_transit.cjs](../scripts/render_rail_transit.cjs) | Node.js 18+ |
| C 地理编辑式 | [风格规则](styles/cartographic-editorial.md) | Agent 直接生成 SVG，按实际环境渲染 |
| 密集注记辅助搜索 | [assist_layout.py](../scripts/assist_layout.py) | Python 3.10+、Shapely 2.x |
| 回归验证 | [test_assist_layout.py](../tests/test_assist_layout.py) | Python 3.10+、Shapely 2.x |

A、B 原有配置和用法不变；C 与辅助布局结果的风格转换由 Agent 完成。CAD 数据读取、字体和最终 PNG/PDF 渲染环境按任务准备，不捆绑安装，不自动访问网络。缺少可选工具时可采用其他可靠方案，不阻塞简单图。

## 首次自检
在技能目录内执行，使用本机可用的 Python 3.10+ 命令（Windows 可用 py -3）：
```sh
python -m pip install -r requirements-layout.txt
python scripts/assist_layout.py examples/dense-quarter/scene.json layout-result.json
python -m unittest discover -s tests -v
```
依赖建议装在专用虚拟环境，不自动修改用户全局环境。预期合成场景 status=complete、final.placed=12、final.conflict_pairs=0、min_angle>90，9 项回归测试通过。输出 JSON 不等于已完成地图；Agent 必须按选定风格实际渲染、看图。若依赖不能安装，报告限制并允许 Agent 直接排版。不得伪造验收结果。

## 推荐任务
“按 satellite-project-overview 制作工程卫星总图，先展示固定风格卡；保护真实 CAD 锚点和管线，密集区按需使用连锁腾挪和局部联合重排，输出 SVG/PNG 并看图验收。”

详细输入输出见 [辅助布局说明](agent-assisted-layout.md) 和 [公共排版规则](layout-system.md)。

## 回溯
正式主线为 main。稳定算法基准固定提交 [v0.4.0](https://github.com/capskov/satellite-project-overview/tree/d4994c60f2535e7d4b7a9f898929b471c4347084)，[上一版 v0.3.0](https://github.com/capskov/satellite-project-overview/tree/21a40476c7e6b0adf58004941727e2c8b21102e8)。可从具体提交下载 ZIP、备份现用技能后恢复整个目录，不回退工程源数据，不强制改写 main 历史。后续改算法先跑固定合成回归和旧渲染样例，再评估真实项目；发生回归优先修复或以新提交 revert。固定提交比移动分支更适合复现。
