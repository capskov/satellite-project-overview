# Agent 辅助连锁腾挪（v0.4.0）

适用于 A/B/C，补充原有公共布局规则，不改变各风格外观及默认 A。Agent 是主设计师，程序是可选的几何搜索辅助，不得强制程序决定构图或删减信息。简单项目可以直接绘制；复杂项目先根据实际工程和底图确定信息、风格、保护区、真实锚点、实测字体尺寸。候选位置、预算及角度偏好均可调整，允许 Agent 自编辅助程序。仍须遵守真实锚点、无压线、钝角、短引线优先、自由错层及现有验收要求。

## 使用时机与策略
1. 出图前按文字实际尺寸准备标签，允许保留全部必要信息的单行/多行候选。确定工程几何保护对象；普通地物由 Agent 判读，不把整幅地图硬设禁区。识别局部过密或引线过长的区域。
2. 可先调用 `scripts/assist_layout.py`。候选同时搜索标签框位置、四边偏侧接点、角度、距离、文字版式。空间采样保留不同区域，不只保留最近候选；允许 Agent 提供额外候选位置。搜索预算只是控制运行成本，不能证明全图无解。遇到局部节点间距小于标签宽度（尤其约1/4或更小）时，按真实局部空间竞争判断难度，而不是按全图标签数量判断。
3. 初排后，对没有位置的标签尝试挪动相邻标签，递归搜索阻挡者的可行位置，失败回滚；极端密集区域允许 Agent 指定局部标签组进行联合重排；不必先后逐个满足，优先为候选最少的标签预留通道。必要时允许个别较长直引线，不能因缩短引线而牺牲必要标签、钝角或零碰撞。成功后继续尝试缩短引线和改善角度偏好。以保留全部必要标签为先，优化时不允许丢失已排标签；程序的分数只是提示，不代替审美。
4. 已确认位置可锁定。只优化某一区域时，将其他已认可的标签设为 locked；针对未锁定的标签补充 proposed 候选、改变偏好或扩大搜索预算。无解先找阻碍并改候选/分行/区域，仍无解则扩图、局部大样或编号索引，经 Agent 判断；不得静默删除重要标签或降低硬约束。
5. 使用返回的 rect、port、anchor 和 layout 渲染为对应风格。B 用完整封闭三角而非普通线，输入 pointer=triangle，tip_width、corner_clearance、leader_width 与实际风格匹配。图形衬边、阴影、其他符号和地名必须如实传入。现有 A/B renderer 接口不变；Agent 将结果转成 A 的 box_at/leader 或 B 的 box/tip_edge/tip_base，C 可直接生成 SVG。转换后实际渲染再验收，未提供的障碍物不受程序保护。

## CLI（可选依赖）
Python 3.10+，`python -m pip install 'shapely>=2,<3'`。无需服务、网络、CAD 或 Image 生成。示例渲染另需 Pillow、CairoSVG 和系统字体。

```sh
python scripts/assist_layout.py examples/chain-layout/scene.json result.json
```

输入为同一展示坐标系（x向右、y向下）。`bounds=[xmin,ymin,xmax,ymax]`；`routes=[{"points":[[x,y],...],"width":9}]` 中 width 含衬边实际宽；`obstacles` 为 GeoJSON geometry（同一画布坐标，不是经纬度）；每个 label 有唯一 id、anchor、layouts=[{width,height,lines,cost?}]，可提供 priority、radius、pointer、tip_width、corner_clearance、shadow、preferred_edges。无标签的保护点用 obstacle（例如缓冲圆）表示。`locked` 与 `proposed` 的元素格式同为 `{rect:[x,y,w,h],edge:"bottom",fraction:0.22,layout:0}`；locked 仅一个，proposed 数组；尺寸以对应 layout 为准。实际不允许的 proposed 会被滤掉，locked 不合法会明确报错。

`search.joint_cluster` 为 Agent 指定的现有标签 ID 数组；仅当其中存在未排标签时启动约束联合重排；组外和锁定标签固定。`search.joint_work` 限制候选试探及兼容性检查次数，默认1500000，可按实际调整。`joint_search` 返回 requested/status/work/budget，区分未请求、无需恢复、预算耗尽、候选无解和成功恢复。只在保留原有标签并新增可排标签时接受联合搜索，不把候选无解当作空间上绝对无解。

`search` 可选：gap、route_gap、leader_width、marker_radius、edges、fractions、distances、tangents、preferred_angle、angle_cost、edge_preference_cost、chain_depth、repair_budget、candidates_per_label、optimize_candidates、passes。默认角度偏好不是强制角度，候选距离并非强制最短引线。各值均以当前画布为单位；按工程复杂度调整，不硬编码到所有项目。`departure_radius` 仅是与锚点相连的线路出发区，需按真实符号范围设置，不是通用绕开碰撞机制。工具检查配置中给出的线路缓冲、节点、保护区、标签和引线/完整三角形；不能自动识别未提供的卫星地物。

输出 status 为 complete 或 needs_agent_review；initial_layout、layout、initial/final 指标、unplaced、candidate_counts、events（实际移动的ID及前后坐标）供 Agent 决策。事件允许部分标签有更长引线换取整体更好。程序不自行重写源图。无解报告不是最终工程图。初排与优化均进行几何过滤，碰撞指标不代表没有遗漏标签；必须一起核查。极端场景长引线可接受，仍须单一无折点直线、严格钝角及无碰撞；不得用折线、挪动真实锚点或静默删标签换取分数。

## 参考来源与取舍
思路参考 [map-generator](https://github.com/shellx22/map-generator/blob/main/mapgen/layout_engine.py) 的初排后优化、[label-placer](https://github.com/AtelierCartographie/label-placer) 的 ejection chains 与多布局/锁定机制。实现独立编写，没有直接复制第三方代码或导入其依赖。保留本技能自身的钝角与四边接点规则，不采用默认隐藏引线、移动工程点、固定外围栏、自动隐藏必要标签或默认允许冲突的做法。

## 已审核合成回归场景
[审核通过的联合重排](../examples/dense-quarter/approved.svg)；初排和最终的量化基线见 [expected.json](../examples/dense-quarter/expected.json)。12 个节点中 7 个局部密集，邻点间距约为标签宽度 0.24–0.27 倍；叠加线路分支、道路和设施保护区。初排9个、普通连锁11个、联合搜索12个；零碰撞、零折点、锚点固定。最小角92.62°，最长引线175.18px。此合成图用户已审核通过，不是要求所有工程图复用其构图或长度。
