# 版本记录

## v0.4.1 — 2026-11-29
- 中英双语项目介绍，明确 Agent-first 工程静态卫星总图、挂图、PPT 及设计说明书插图定位，与通用 GIS/交互式地图编辑器区分。
- 丰富 Agent Skills 触发描述，加入客户端展示元数据、通用 Skills CLI 安装指引、skills.sh 页面分组配置。
- 不改变 A/B/C 样式、算法、审核样图及回归测试。第三方目录收录和跨客户端安装尚待独立验证。


## v0.4.0 — 2026-11-29
- Agent 主导设计，新增可选几何搜索助手：四边钝角连接、连锁腾挪、指定密集簇联合重排、人工锁定、预算和未排报告。
- 极端局部密集允许较长单一直引线，不允许折点、交叉或移动锚点。
- 审核通过的 12 节点合成场景及 31 节点连锁场景纳入回归；9 项测试通过，原 A/B 渲染器未修改。
- 完善安装指引、可选依赖、回归运行及固定提交回退方法。
- [验证记录](skills/satellite-project-overview/references/release-verification-0.4.0.md)；[固定算法基准](https://github.com/capskov/satellite-project-overview/commit/d4994c60f2535e7d4b7a9f898929b471c4347084)。

## v0.3.0
- 公共排版规则、四边连接、B 动态图例、C 地理编辑式、固定 A/B/C SVG 风格卡。
- [固定提交](https://github.com/capskov/satellite-project-overview/commit/21a40476c7e6b0adf58004941727e2c8b21102e8)。
