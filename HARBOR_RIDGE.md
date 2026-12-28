# 港口主山 · B 版地形试玩

**先看峰线，再看留给人活动的地方。** A 版只有港口民居后的窄峰。B 版把前方的山脊横向展开，峰顶从约 79.8 米降到 76.5 米；谷路另一侧也从原地形长出带缓台的后坡。两侧都有真实地面和碰撞。**中间仍是可以走的低谷，不是连成一片的山顶。** 没有靠升高镜头、换背景图或遮住旧路来填满天空。

目前是地形和宅地选址试玩，未完成最终植被、岩壁、挡墙、台阶或街坊。琥珀色门架、院落与仓库只是占地示意。正式加藤家、室内、地图标记和原有指路牌仍在原处。

## 最值得看的三个位置

在本目录打开终端，和原来一样运行：

```sh
bash run-summer-pockets.sh
```

1. **码头正面。** 默认出生点在原候船棚下。先直走约 17 米，再沿石阶抬头约 15°，用上排瓦屋和电线杆作参照。山肩朝画面右侧延伸，左边仍保留谷口和天空。
2. **山腰拟门。** 走完石阶往左，沿第一排房子上坡。经过白栏杆，在上方仍写着「加藤家」的旧路牌附近分路。跟原路牌会去旧宅；要上试放点，跟琥珀色标桩，穿过两栋房之间的窄巷，沿淡赭色步道转上平台。门前稍偏右可回望港口。
3. **后坡缓台。** 这是另一处单独试走区，可以从下表的 `ridgewest` 直接进入。实测矩形约 31 × 6.9 米，海拔约 49.1–50.6 米，核心区域坡度中位约 4.8°，离开矩形后坡度会变化。它不是接着山腰门架走的一段通道，低谷到后坡的正式上山路还没定。这里只试地，没有决定搬哪些房子。

| 想看什么 | 直接启动 |
| --- | --- |
| 棚外，面对主山 | `bash run-summer-pockets.sh -- --harbor=ridgeview` |
| 白栏杆上方的分路 | `bash run-summer-pockets.sh -- --harbor=ridgepass` |
| 两宅之间的开口 | `bash run-summer-pockets.sh -- --harbor=ridgeslot` |
| 山腰门架 | `bash run-summer-pockets.sh -- --harbor=ridgegate` |
| 山腰回望港口 | `bash run-summer-pockets.sh -- --harbor=ridgebench` |
| 后坡缓台 | `bash run-summer-pockets.sh -- --harbor=ridgewest` |
| 仍可进入的原加藤家 | `bash run-summer-pockets.sh -- --harbor=kato` |

**关闭试验层：** `bash run-summer-pockets.sh -- --old-hill`。此时关闭整个新山、试放宅地、临时路与局部树木避让，回到 KatoLane 地形，并不是切换到 A。若关闭时误用了山上起点，会安全落到棚外的观景点。要对比 A，运行旁边 `Summer-Pockets-3D-P1-HarborRidge-Study` 文件夹里的同名脚本。A、B 的本地游戏数据目录分开。

## 三张验收图

- [01｜棚外 A、B 同机位](proof/harbor-ridge/opening.png)：同一石阶，同一眼高 1.65 米、垂直视角 65°、1280 × 720，未额外缩放某一张。
- [02｜扩展范围、保留地与地形剖面](proof/harbor-ridge/site-and-walk.png)：上图看低路和两侧可用地，中图看剖面到底有多陡，底图才是从实走数据量到两个门位的路程。
- [03｜出生点、石阶、山腰和后坡](proof/harbor-ridge/corners.png)：真实地面定点渲染，不是连续行走录像。对照机位通过地面射线取眼高；坡地实走时胶囊会比射线基准稍高，详见 [实际落脚差距](proof/harbor-ridge/checks/validation.log)。

## 什么变了，什么没变

- **体量。** 仅在本次港口窗口估算，25 米及以上的水平投影从 A 版约 1,896 平方米增至约 4,303 平方米。B 的前山约 2,171 平方米，后坡约 2,132 平方米。面积增长不等于新增同样大的平地，更不等于全岛数据。
- **使用范围。** 前山可试走原码头到拟门再返回；后坡以一块约 214 平方米的核心缓地做独立验证。后坡中央不是楼顶或远景图。主要路网交汇处、向日葵田、两块梯田、农田十字路与 30 栋港口民居均留在原处。因为保地，左侧不能像右肩那样直接铺开。
- **宅地。** 原门位置 (−323.85, 4.20, 46.52)，拟门位置 (−73.85, 43.60, −12.48)，差 39.4 米，朝港口 +X。预留 17.6 × 20 米，主屋与土藏现有包围盒约 14.94 × 17.56 米。原屋不搬。两块低一级的 34.25 米预留地只插角桩。近巷 24、25、30 号房与试道边的占地间距约 0.96、0.83、0.67 米，正式改墙或出檐还需逐栋看。
- **限制。** 山腰局部坡面最陡约 38°，旧路与山脊之间仍有陡壁。没有新增穿山捷径和环山车道；要把两侧变成连续的主探索区，需先选可上山的缓坡、决定如何跨越谷路，再定房屋。没有对未确认区域搬迁、上传或发布。所有尺寸都是本地游戏和设计值，不是原作测量。

## 本机验证

| 项目 | 验收记录 |
| --- | --- |
| 真实出生点到山腰拟门再回 | [步行](proof/harbor-ridge/checks/ridge.log)、[跑步](proof/harbor-ridge/checks/fast.log) |
| 原加藤家来回 | [开启地形层](proof/harbor-ridge/checks/old.log)、[关闭地形层](proof/harbor-ridge/checks/withdraw.log) |
| 旧巷、两处谷路交叉、学校方向、农田十字路连走 | [独立环线](proof/harbor-ridge/checks/links.log) |
| 后坡缓台周边单独试走 | [后坡](proof/harbor-ridge/checks/bench.log) |
| 地形边界、保地、原有资产、净空 | [网格和走廊](proof/harbor-ridge/checks/verify.log)、[真实场景碰撞](proof/harbor-ridge/checks/region.log) |
| 启动与镜头 | [原启动脚本](proof/harbor-ridge/checks/launcher.log)、[旧山安全落点](proof/harbor-ridge/checks/old-hill.log)、[同位核对](proof/harbor-ridge/checks/camera-and-trace.log) |
| 每个物理帧、刹车、离地情况和里程 | [汇总](proof/harbor-ridge/checks/validation.log) |

路线分别统计，不能把后坡直接起步算成从码头走过来的路。脚本中移动里程仅统计主动行走段；图上剖面用全部物理帧的累计水平位移，包含收步，且只量到第一次抵达大门。没有重跑与这次范围无关的全部地图。桌面版测试不代表手机版。

### 开发与复核

新模型由 `tools/build_harbor_ridge_study.py` 从旧地面、道路和住宅范围生成。开关由 `scripts/harbor_ridge.gd` 控制。图片与本次运行记录只看 `proof/harbor-ridge/`；`proof/harbor-ridge-a/` 和 `proof/kato-slope/` 是前序记录。以下命令为只读验收；如要重新生成地形，请先另开开发副本。

```sh
python -B tools/verify_harbor_ridge_study.py
python -B tools/check_massif_traces.py
sha256sum -c --quiet proof/harbor-ridge/BUILD.sha256
```

