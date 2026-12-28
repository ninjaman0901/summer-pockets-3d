# 鸟白岛 J｜山腰林径与校前中巷

这是 I 版之后的独立桌面试玩。运行不依赖动画盘，也不需要打开 Godot 编辑器。启动时不要同时开多份岛屿场景。

## 先从这里试

打开本目录的终端，输入：

```bash
bash visit-hillside.sh middlelane
```

或者双击本目录的「试玩-J-山腰林径与校前中巷」启动项。原来的 `bash run-summer-pockets.sh` 仍从码头开场。WASD 行走，鼠标转头，Shift 跑步，M 查看地图。用 `bash visit-hillside.sh --help` 查起点；用 `bash visit-hillside.sh --check` 检查资源。

[13 页实机与路线对照](proof/hillside/鸟白岛_J版_校前中巷与山腰林径.pdf) · [画面依据](proof/hillside/index.md) · [23 条地点关系](proof/hillside/relations.csv)

| 把 middlelane 换成 | 先往哪里走 |
|:--|:--|
| middlelane | 从上排两户之间下行。短白栏处顺弯下坡，不必回到校门旁的旧路。到横巷后可进西排，再走另一边的东巷。 |
| bankfoot | 从横巷低处回看。沿弯口白栏向上，回到上排两栋木屋之间。 |
| pooldescent | 从学校外墙出发，先沿泳池高台旁走到上排。 |
| eastrow、twolots | 先看林缘住宅收拢后的木窗、侧檐和门前土路。合计 7 户移位，周边 19 户用了分层外墙、门廊和格窗收饰。 |
| slopepath | 从田边进林上坡。到了林坡中间再找横向土径，经过凸面镜、双门小库，才见轨道和岔口。右侧营地旁是洞口。 |
| midfork、railmirror | 分别从半山支径和两条来路汇合后的弯口开始。镜杆只保留一处。 |
| fieldmargin、inlandfan | 离开正中的痕迹，在林地下坡或横走。没有为了展示可走范围另铺一排硬路。 |
| firgrove、eastfern | 岬角上方林地的两侧。与旧轨区是不同的地形，不是从鸟居直接进洞。 |
| capewood | 灯塔林下方。可以靠近草地和林缘，走过旧弯再往前几步，从林冠之间找白色灯室。 |
| gateinside、lastbend | 从加藤家门内向外看，再从街上沿门廊旁经过。主巷没有在门口截停。 |
| ridgewest | 从原来的长山脊回望住宅。路不再画满整条脊，草坡仍能走。 |
| pier | 下船点。 |

## 核对时请区分

1. **中巷本身**从约 20.4 米下到 4.45 米，水平轴长约 79 米，弯段比上排陡。它接的是下方横巷；进另外两组住户后，地面仍可局部起伏。46 户门外另做了连续逐户走测，不是说每家都有室内。
2. **半山分岔**借现有上山径的中段，横接约 38 米，再沿约 34 米石土路到旧轨开头。旧的村边入口仍能走，洞湾下不补海堤。动画只支持局部地标顺序，不证明两条故事路线在地图上一定怎样相连。
3. **加藤家门外**沿街有继续走的方向；宅地整体向林坡内移 6 米，现有室内、院子、土藏和门口一起动，门前补邻屋。原约 95 米的长带只保留门前约 12 米硬面。余下回到能走的自然坡，不指定宅后必须下山。没把两栋新邻居做成可进房间，也没有重建主屋完整室内。
4. **森林**检查的是地形、树冠、上下坡和横穿，而不是“多画几条路”。草叶会扫过腿部。树下可通过面积是分区几何估计，不能当作把每一个点都走过。
5. **拍摄**实机站位另行定镜；连续通行看原始物理记录。阁楼窗口仍可能看见偏大的泳池。岩坎、林下和沿街房屋的重复模型仍有打磨空间。只覆盖上述区域，不是全岛逐栋重排，未发布到网页或手机版。

## 复核材料

[先读实走结论和已知限制](proof/hillside/checks.md)

- [逐帧走测汇总](proof/hillside/measure/routes.json)、[旧路线复测](proof/hillside/logs/old-tests.report)、[142 个起点](proof/hillside/optional-starts.json)。
- [中巷几何剖面](proof/hillside/measure/school_fit.json)、[外坡净空](proof/hillside/measure/driven_check.json)、[院墙和灯帽](proof/hillside/measure/KatoResidence_wall_qc.json)、[邻屋门及电杆](proof/hillside/measure/GateNeighbors_installed_qc.json)。
- [直接实走光学抽查](proof/hillside/measure/sealed-triple-recorded.tsv)、[横向取样](proof/hillside/measure/sealed-triple-combined.tsv)、[林下分区投影](proof/hillside/measure/forest-offpath.tsv)。
- 本机 J 的运行资源均已随目录保留。工具下含诊断和创作阶段脚本，其中一些需源版或中间数据；启动试玩无需执行生成脚本。
