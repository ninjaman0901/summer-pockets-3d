# 海堤环行 · 实机记录

[四页新旧版对照册](Seawall.pdf) · [实走路线图](views/coast-atlas.png) · [游戏内 M 图](views/M.png) · [各段做法与复跑命令](../../docs/SEAWALL.md)

实机画面都来自 Godot 4.4.1，没有原片、原作贴图或桌面裁图。每张图和测试日志反映的是它自己的机位或走法。拍对照图时摆放相机，连续试走时不摆放角色。跑图由程序发送正常按键和转向，在正式主场景中以玩家胶囊体移动，不是人手操作录像。独立出发点与连续行程分开记，不把射线、地形统计或镜位切换计入行程。

## 对应前三张图

| 对象 | 同一机位，原版 | 同一机位，新版 | 从地面自己走 |
|---|---|---|---|
| 阁楼木箱 | [旧](views/old/ref1.png) | [新](views/current/ref1.png) | [27 起点](views/27.png) |
| 住宅门阶 | [旧](views/old/ref2.png) | [新](views/current/ref2.png) | [28 起点](views/28.png) |
| 西湾双路 | [旧](views/old/fork.png) | [新](views/current/fork.png) | [29 起点](views/29.png) |
| 从低处看梯脚 | [旧](views/old/back.png) | [新](views/current/back.png) | [侧边旧](views/old/edge.png) / [侧边新](views/current/edge.png) |

- **箱盖的动态复测**：[记录](qa/installed-crate.log)、[统计](qa/crate/luminance.csv)、[旧采样](qa/crate/old.json)、[新采样](qa/crate/current.json)。18 帧小幅移动，每帧按世界位置投影到同一批 375 个点；以 0–255 亮度的最大值减最小值，取各点极差的中位数，旧 24.5、新 3.0。95 分位 31.93 → 8.0；大于 18 的点数从 258 降至 11。另 4 帧固定相机两版都稳定。残余高变化点会受纹理边界、小箱遮挡和取整影响；这不是所有硬件、光线下必定没有任何变化的保证。
- **门阶的步行复测**：[68 户台账](qa/door-survey.csv)；26 处更改各自设置地面起点，经门前再走回梯脚或来路，[26/26，104.83 m](qa/plots4.log)，无腾空。Sc02 从右侧村路上去，实际到门前约 7.765 m，返回约 4.447 m 处。另测 5 条住宅横巷[各走往返，268.98 m](qa/east4.log)。
- **双路的步行复测**：29 号起步，左边上村，经山腰巷到另一侧下坡，沿右侧低路回来。[542.67 m / 6,121 帧 / 无腾空、无飞行](qa/fork4.log)；[实际轨迹](qa/fork4.csv)。两路在西口汇合，不是要删除的一组重叠路面。

## 对应第四张图

[26 西湾起点](views/26.png) · [30 海面望向堤岸](views/30.png) · [东岸弯道](views/coast/walkculvert290.png) · [南岸林坡](views/coast/walkwharfwest260.png) · [西湾林石](views/coast/walkwharfwest1081.png) · [店前接口俯看](views/coast/h-shop.png) · [保留钓场入口](views/coast/h-jetty.png) · [灯塔下的衔接](views/coast/h-lamp.png)

全程不是原来的内圈。起点在北岸旧码头，分成 15 个实走段（起点分开了第一个既有段）。每段都核对位置、贴地和转向；轨迹 CSV 约每 0.52 m 存一次脚下位置，帧统计在每个物理帧做。

| 正式版实走 | 水平距离 | 帧数 | 回到原点偏差 | 腾空 / 飞行 | 轨迹 |
|---|---:|---:|---:|---:|---|
| [正向 19/19](qa/orbit.log) | 3,278.44 m | 36,653 | 8.42 cm | 0 / 0 | [CSV](qa/orbit.csv) |
| [反向 19/19](qa/orbitrev.log) | 3,280.17 m | 36,682 | 6.60 cm | 0 / 0 | [CSV](qa/orbitrev.csv) |

路段的设计中线为 3,280.28 m；角色实际转弯时会切过一点弯心，两个方向的脚下里程会有小差异。最远单帧移动约 9.54 cm。三条接村支线[分别往返，含走上干道的部分共 193.34 m](qa/links4.log)，没有加进外圈里程。

[14 段主环 + 3 条支路的首尾与坡度](qa/segments.csv) · [地面与栏杆 31/31](qa/contacts4.log)。23,631 次地面碰撞探测都找到支撑，另在 7 段新栏杆分别慢走和跑撞后退回。探测覆盖沿线中央约 1.5 m 范围，不是每个墙角、每一厘米都测过。额外去离开步道的山坡、攀爬栏杆、飞行降落，不属于两次沿岸试走。

## 其他区域

安装后重新跑过的检查放在 qa 根目录；建模期间的独立专项与跨区回归放在 [qa/dev](qa/dev/)。其中一部分早于最终的植被和地图收尾；不是所有测试都是在交付目录再次跑过的。校验清单以外，旧版有自己的档案，勿把旧报告当作现版的复跑结果。

- [港口经山路、白鸟居、海坡、旧码头再回港](qa/lane_walk.log)：3,239.70 m，49/49。[白鸟居两边](qa/lane_fork-alley.log)、[小卖铺与邻屋间隙](qa/shop_walk-shopwalk.log)、[沿海住宅](qa/shore_lane-quay.log)、[湾畔村巷](qa/hamlet_walk-quay.log)各自再测。
- [渡轮、浮桥与候船廊](qa/harbor_walk.log)、[港口→神社→沙滩→灯塔→返回](qa/cape_walk.log) 1,151.40 m；[外缘岩台](qa/outer_shelf.log)、[钓场路面](qa/fishing_track.log)。旧码头、渡轮与神社主体不是这次重做的对象。
- [从池边 16 号到学校阁楼，再返回并走到校门外](qa/campuswalk.log)：87/87，普通走动 236.94 m，加上游戏 E 攀爬 52.65 m。[设备屋](views/campus/A07-equipment.png) → [屋面](views/campus/A14-metal.png) → [凸窗](views/campus/A17-left-sash.png) → [阁楼](views/campus/B09-inside.png) → [开窗望海](views/campus/B11-bay.png) → [校门](views/campus/A01-gate.png)。该测试中的另两张全景是返回操场后切到的观察镜位。[原窗进出](qa/gate_attic-dormer.log) 25/25，[桌前三件陈设](qa/attic_table-dormer.log) 42/42。
- [校门右侧下坡往返](qa/singlegrade-gateexit.log) 137.73 m；[池墙与坡度](qa/seal-campus.log) 2,266 条底部接触射线，失败 0。大门至第一栋屋外约下降 4.09 m，旧错误折返路未恢复。
- [18 条既有路的逐节点实走](qa/dev/lane_network.log) 37/37，6,479.09 m，122,501 帧。[记录 CSV](qa/dev/lane_network.csv)。这是**每条分别设一个起点，再走完往返**。路线依次为 CountryRoad、HarborRoad、SchoolRoad、ValleyRoad、BeachRoad、WestRoad、VillageStreet、MarketStreet、SchoolLane、CapeRoad、ReservoirWalk、BeachWalk、JettyLane、ForestPass、FishingLane、ShrineSteps、LanternBeach、ShrineDescent。另用[项目既有测试再跑一遍](qa/trails.log)。
- [港口→田地→山口→学校与泳池→水库→海之家→防波堤→回港](qa/dev/p1_continuous_coast.log) 2,764.97 m。另有[学校往返](qa/dev/school_from_port.log)、[内圈双向](qa/dev/round_island_walk.log)、[西南侧村路和岩台](qa/dev/outer_walk.log)、[山径及山顶](qa/dev/mountain_surface.log)、[鸣濑家外院](qa/dev/naruse_court.log)、[蓄水池边缘](qa/dev/reservoir_rim.log)、[山腰村落](qa/dev/hill_hamlets.log)。重叠路线不累加为净覆盖距离。
- [M 开关与闭环](qa/map-1.log)、[26](qa/26.log)、[27](qa/27.log)、[28](qa/28.log)、[29](qa/29.log)、[30](qa/30.log) 均由正式版启动场景验证；30 还验证退出观察后恢复脚下碰撞。[原工程旧清单校验](qa/base-verified.log) 988 项一致，保留原文件夹。

在项目根目录执行 `sha256sum --quiet -c proof/seawall/qa/release.sha256` 可以复核交付文件。Godot 编辑器的可变缓存和清单自身不纳入。
