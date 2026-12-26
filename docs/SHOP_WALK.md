# 海堤转进小卖铺 · 建模重做预览

> 本文保留上一期建模重做版的记录。现在的地形与入口朝向、同脚位转身走拍、复测方法以 [朝向修正版](ORIENTATION.md) 为准。


从 `bash run-cape.sh slope` 下坡，跟着弯道走到海边。**让海在左手边**，沿三道钢索的堤路直走，过旧堤尽头，顺着架空线向右绕进村。红色矮棚在右，钢护栏和菱纹挡墙在左上方。贴着红棚这一侧的**低路**前进，不用先爬坡。到了镜杆附近，留意右侧藤墙后露出的木店和冰柜。过矮墙的端头再转进去，别从铁栏中间穿。

想缩短第一段，运行 `bash run-cape.sh 11` 从旧岸上直接往前。只想看氷旗与扭蛋机，用 `bash run-cape.sh 12`。**WASD** 移动、鼠标转头，**Shift** 跑步，**M** [看地图](../proof/shop/map.png)，**H** 隐藏操作栏，**T** 切换时段。右上局部图的橙线是主路，短浅蓝线是可以折回来的支坡。支坡上端的横杆代表本版的步行边界。

![沿堤接入村路](../proof/shop/shopwalk.jpg)

## 七个方向，同一个地方

下列地点名均可放在 `bash run-cape.sh` 后面。只有第一张的机位需要站在水面外侧看，按 **Esc** 就回到岸上。其余都是角色能落脚的地方，转头或移动会恢复普通视野。截图为游戏运行画面，不含参考视频、字幕或人物。

| 参考与本机第 3 集约略时间 | 运行入口、实机图 | 在现场找什么 |
|---|---|---|
| 1 · 14:41–42 | [seaboard](../proof/shop/seaboard.jpg) | 横看钢索、浅色电杆、堤面潮痕及林坡；[shopwalk](../proof/shop/shopwalk.jpg) 为走路视角 |
| 2 · 14:48–50 | [split](../proof/shop/split.jpg) 和 [lower](../proof/shop/lower.jpg) | 分别在高处俯看岔口、沿红棚旁的低路向前。橙色镜杆和白色电杆分开 |
| 3 · 14:57–58 | [shoproad](../proof/shop/shoproad.jpg) | 继续往前，看路弯、红牌、深木色低檐、蓝白冰柜与右侧藤墙 |
| 4 · 15:01–03 | [reverse](../proof/shop/reverse.jpg) | 朝街对面抬头，看单独一栋两层木廊住宅 |
| 5 · 15:41–42 | [shop](../proof/shop/shop.jpg) | 看蓝底红氷旗、两层四台扭蛋机和浅墙邻屋；中间有窄缝可走 |
| 6 · 15:44 左右 | [flag](../proof/shop/flag.jpg) | 从店檐向外看藤墙、黑色竖栏和低墙，旗在右侧 |
| 7 · 16:11–12 | [eaves](../proof/shop/eaves.jpg) | 在同一屋檐下横移，旗在左、木门与藤叶在后方 |

## 哪些是补出来的

- 第 1 图和第 2 图之间夹着人物近景。只能对照电杆的形制和线向，不能确认是同一根杆。旧堤出口、补岸、转弯半径和路的长度是为步行补的设计。第 2 图的坡和低路在坡脚接回；没有把上端指定成学校、神社或任何已知地点。
- 3–7 图按店门、旗、檐口和相对站位衔接，做成同一条街。店屋、邻屋、藤墙屋、对街木廊与转弯后的两栋房子，加上路边红棚，都有实体位置。建筑背面、院落尺寸、坡脚圃地和植被按场地推定。藤墙和沿栏种植带从同一处挡住坡脚；6、7 图取到的是同一面旗，没有为每个视角另放一面。
- 这里叫“海堤小卖铺”用于导览。旧地图加藤家附近的“粗点心店”属于早期项目设定，保留原位置，不认定就是这家。这里只做外景和步行，店内、购物、人物与剧情不在本版范围内。
- 沿用上一版的堤岸接口并局部调整 `ground.glb`、`LaneGrade.glb` 的地表高程，打开 `LaneLower.glb` 旧堤端头横挡；加上新地表、坡和分流护栏。原港口、渡轮、学校、灯塔、神社和原村落建筑不重做。

## 这次改了哪里

- 将店前右侧由横向长墙改成有正山墙、侧窗和进深的窄邻屋，另起后屋。改了檐架、门面、四台扭蛋机、冰柜、单面氷旗和小路的相对位置。对街的斜瓦面与二层木廊从店前看向右抬高。
- 调整分岔口的电杆、凸面镜、红棚、转角住宅和坡面；将栅栏弯至藤墙后方，给低路留出看到冰柜的角度。屋檐、藤叶、坡面和堤岸水色分别调整。
- 取景不是固定玩法。店前低机位及其余特写会在移动或转头后过渡到普通站姿，不能用这些截图代替自然步行视野。

仍有明显差异：2 图近护栏角度不同；3 图现有高路和山林挡住天际，画面底部沥青约占三成，参考约五成半，浅色路肩较宽；4 图前方白山墙较大；6 图前景看不到红色机角和坐凳；7 图棚梁较长、露天更少。屋后与山路连接仍属推测，不作逐帧复原承诺。

## 实测与复现

在本版工程目录内运行。Godot 4.4.1，兼容渲染器；无需联网。第一条只走路，第二条依次重置为各个入口拍照，两种检查不混算。

```sh
bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --script res://tests/verify_shop_walk.gd -- --harbor=shopwalk
bash run-summer-pockets.sh --engine-args --single-window --resolution 1280x720 --max-fps 25 --audio-driver Dummy --script res://tests/verify_shop_views.gd -- "--out=$PWD/proof/local-walk"
bash run-cape.sh 12 --check-start
bash run-cape.sh split --proof "$PWD/proof/local-split.png"
```

- 本次输入实走：19/19，4,674 个物理帧，水平累计 259.53 米，含进店前坪、檐下、两屋夹缝、支坡上下和原路返回。未飞行、未离地；单帧最大位移约 0.096 米。累计里程不是单程长度。
- 独立路线复测：从旧村坡下到堤岸，绕进店前和屋间小路，再上支坡并折回，19/19，累计 311.87 米。另从 12 入口出发，按 W 恢复站姿后穿过檐下并进出夹巷，12/12，累计 34.61 米；巷内取样处两侧碰撞墙间距约 1.21 米。以上均为输入驱动的自动行走，不代表真人试玩。
- 旧港走廊 11/11、村道 11/11、环岛线路 14/14。原工程另存，本版与原版并列。
- 入口实机图及地图检查 10/10。另从海堤 11 入口按普通步行视野走拍：10/10，累计 90.74 米。下列图片来自同一次行走，视场为 65°，中途没有切换预设机位：
  [藤墙路口](../proof/shop/walk/approach.png) · [前坪](../proof/shop/walk/patio.png) · [店面](../proof/shop/walk/facade.png) · [檐下回望](../proof/shop/walk/reverse.png) · [对街](../proof/shop/walk/balcony.png)

## 重建模型（仅供修改者）

日常游玩不需要重建。先复制本版工程，进入副本目录，准备 Python 3、NumPy 和**未经本版修改**的 VillageArt-Final。第一条命令只从旧版读取三份地形/堤岸输入，输出放在当前副本；不要在旧版目录执行。

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B tools/build_shop_route.py "$HOME/Downloads/Summer-Pockets-3D-P1-VillageArt-Final"
python3 -B tools/build_little_shop.py
python3 -B tools/build_shop_edge.py
```

`tools/shop_profile.py` 保存路径与建模草测点，`little_shop.json` 的机位是建筑局部草测坐标。最终实机镜头以 `scripts/main_island.gd` 的 `QUAY_STARTS` 和 `scripts/cape_view.gd` 的 `SEABOARD` 为准。
