# 风格库 / Style gallery

同一技能、多套视觉语言；统一 [公共布局](layout-system.md)。

![A/B/C 固定风格卡](../assets/style-gallery.svg)

| ID | 名称 | 固定样张 | 适用 |
|---|---|---|---|
| default | A · 默认工程白卡 | [标签卡](../assets/styles/default/label-preview.svg) · [完整示例](../assets/example-overview.png) | 给水、接驳、园区 |
| rail-transit | B · 现代轨道交通 v1.1.0 | [标签卡](../assets/styles/rail-transit/label-preview.svg) · [完整示例](../assets/styles/rail-transit/example-preview.svg) | 分期、线性工程 |
| cartographic-editorial | C · 地理编辑式工程总图 | [标签卡](../assets/styles/cartographic-editorial/label-preview.svg) · [完整合成示例](../assets/styles/cartographic-editorial/example-preview.svg) | 综合管网、片区、地图出版式汇报 |

## 选风格（固定预览，零重复绘制）
未指定风格的新卫星总图任务，先直接展示 [A/B/C 固定 SVG 风格卡](../assets/style-gallery.svg)（亦可展示各单独卡），结合项目推荐一个，让用户选择；同一项目已选定、明确指定、要求直接执行时不重复询问；没有选择时沿用 A。使用已保存的卡片，不现场重画、不调用 Image 生成卡片、不因无卫星底图而阻止选风格。界面不支持内嵌 SVG 时提供原始链接或已有渲染预览。后续新风格新增固定卡并更新风格库，旧卡不覆盖。

B 的 [执行规则](styles/rail-transit.md) 与 [参数](../assets/styles/rail-transit/style.json)；C 的 [执行规则](styles/cartographic-editorial.md) 与 [参数](../assets/styles/cartographic-editorial/style.json)。C 采用确定性 SVG 排版，暂没有通用专用 CLI。所有卡均为固定合成示意，不含实际工程底图或坐标。