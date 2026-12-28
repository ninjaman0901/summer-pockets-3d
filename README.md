# 鸟白岛 3D 漫游 · Summer Pockets（Godot 4.4.1）

> **当前本地试玩：L · 推箱长街。** [启动与走法](L-试玩说明.md) · [九页实走对照](proof/torii/L版_推箱长街与两端坡地.pdf) · [苍线跨集核查（现状，未重建）](proof/torii/空门苍_山路跨集核对.pdf)。用 `bash visit-lane.sh` 从第一户出发；末尾加 `alley` 看白鸟居，`eastbank` 看东侧坡脚。

> **上一版记录：K · 校前三村。** [试玩说明](K-试玩说明.md) · [十页实走对照](proof/hamlets/鸟白岛_K版_校前三村实走对照.pdf) · [村巷实测图](proof/hamlets/maps/校前三村实测图.png)。执行 `bash visit-hamlets.sh` 从高村出发，或 `bash visit-hamlets.sh gateexit` 从校门里开门出发。下方 J 及此前内容都是历史记录。

> **上一版记录：J · 山腰林径与校前中巷。** [启动与路线](J-试玩说明.md) · [十三页实机与路线对比](proof/hillside/鸟白岛_J版_校前中巷与山腰林径.pdf) · [跨集地点依据](proof/hillside/index.md)。执行 `bash visit-hillside.sh` 从校前中巷出发；原码头启动不变。

> **上一版记录：I · 西村八户与果园岬。** [启动与路线](BREATHING.md) · [十二页实机对比](proof/breathing/西村八户与果园岬_I版实机对照.pdf) · [八户门前小巷](proof/breathing/settlement/estate_plan.png) · [等尺度扩岸图](proof/breathing/west_headland_comparison.png)。原码头启动不变；要从新住区开始，请执行 `bash visit-west.sh`。以下是 H 及更早的版本记录。

> **此前本地试玩：H · 山脚民居与隐径。** [启动与路线](HIDDEN.md) · [十页实机对比](proof/hidden/山脚民居与隐径_H版实机对照.pdf) · [入口图](proof/hidden/鸟白岛-H版住宅与步行路网.png)。以下为 G 及更早记录。

> **此前本地试玩：G · 鸣濑外院、村巷与旧轨（过渡版）。** [启动与路线](WOODLAND.md) · [八页实机对照](proof/woodland/鸣濑外院与旧轨林道_G版实机对照.pdf)。下方为 F 和以前的历史记录。

> **此前本地试玩：F · 校坡、草鞍和灯塔林。** [启动与路线](CONTINUITY.md) · [八页实机对照](proof/continuity/校坡、草鞍与灯塔林_F版实机对照.pdf)。下方为 E 和以前的历史记录。

> **此前本地试玩：E · 港后坡巷与加藤家。** [启动与路线](EPISODE_LANE.md) · [六页同机位对照](proof/episode-lane/港后坡巷与加藤家_E版实机对照.pdf)。以下保留 D 及以前工作记录。

> **当前为自然步行独立试玩版**。[启动与核查说明](NATURAL_WALK.md) · [8 页实机图册](proof/natural-walk/鸟白岛实机核查.pdf) · [350 项位置清单](proof/natural-walk/建筑与地标350项.csv)。
> 用 `bash run-summer-pockets.sh` 从码头出发。山腰是试位，加藤家仍在原址。文内旧版说明只作历史记录。

基于 **Godot 4.4.1** 制作的非官方、非商业性质《Summer Pockets》鸟白岛（鳥白島）全岛 3D 漫游与室内探索复刻工程。所有 3D 场景、着色器与脚本均独立自建，不包含任何原作官方素材。

> **版权与协议声明 / Copyright & License**
> - 原作《Summer Pockets》（含《Summer Pockets REFLECTION BLUE》）及其世界观、地点设定与相关知识产权的版权均归 **Visual Arts Co., Ltd.（株式会社ビジュアルアーツ）** 及 **Key 社** 所有。
> - 本项目采用 **[CC BY-NC-SA 4.0（署名-非商业性使用-相同方式共享 4.0）](LICENSE)** 发布，**严禁用于任何形式的商业用途或盈利性分发**，并须严格遵守 Visual Arts / Key 社的二次创作规范。详情见 [LICENSE](LICENSE)。

## 快速启动

需要 **Godot 4.4+**（推荐 `4.4.1.stable`）。在项目根目录运行：

```sh
bash run-summer-pockets.sh --check   # 检查引擎与资源状态
bash run-summer-pockets.sh           # 从港口码头出发漫游全岛
bash run-cape-forest.sh              # 海岬与林下视角启动
```

**常用操作**：`WASD` 移动、`Shift` 跑步、`F` 切换步行/自由飞览（飞行中 `Space`/`Ctrl` 升降）、`V` 整岛俯览、`M` 导览图、`T` 切换白天/日落/星夜、`E` 交互（开门/推窗/攀爬）、`H` 隐藏界面拍照、`Esc` 释放鼠标。

## 核心地标与可探索区域

可通过 `bash run-summer-pockets.sh -- --harbor=<入口名>` 直达各场景（也可从港口全程步行抵达）：

| 地标 / 区域 | 快速入口 | 简介 |
|---|---|---|
| **加藤家（Kato Residence）** | `kato` / `katoliving` / `katokura` | 庭院、主屋玄关、起居室、缘侧走廊与后院土藏 |
| **海之家食堂（Marin Canteen）** | `canteen` / `canteeninside` | 港口旁双层木造食堂，含开放式吧台与室内餐区 |
| **鸣濑神社（Naruse Shrine）** | `naruseshrine` / `shrinesteps` / `shrinesanctuary` | 石阶、白鸟居、参道、神殿与观景台 |
| **高山秘密基地（Secret Base）** | `hideout` / `hideoutin` | 沿山路回头弯支径直达的山腰木屋与室内乒乓球桌空间 |
| **鸟白岛学校（2 层教学楼 + 阁楼）** | `schoolfoyer` / `schoolclass` / `schoollibrary` / `schoolmusic` / `loft` | 可自由步行的双层教室、图书室、音乐室走廊楼梯与屋顶阁楼 |
| **久岛鸥森林铁道、洞窟与海盗船海湾** | `kamometrail` / `kamomecave` / `piratecove` / `piratecabin` | 约 174m 森林旧轨与岔道、约 115m 封闭岩洞与 28m 三桅海盗船海湾 |
| **港口山坡村巷与山脊望海路** | `portalleys` / `hillridge` | 多级错层山坡石阶巷道与沿海山脊上坡路 |
| **加藤家上坡路** | `sidealley` / `homehill` / `lastbend` / `gateinside` | 从主路看鸟居侧巷、最后一段浅色窄坡、两屋之间的转角、门内回望 |
| **灯塔室内 & 小卖铺室内** | `lighthousein` / `littleshopin` | 可步入探索的灯塔底层/楼梯与粗点心店室内 |
| **蓄水池、环岛海堤与林间山径** | `reservoir` · `bash run-seawall.sh` · `bash run-mountain.sh` | 水库堤岸、约 3.28km 环岛步行路线、山顶大树与自然化绿坡农田 |

---

## 海岬与林下（前版导览入口）

先运行 **`bash run-cape-forest.sh`**。画面正对小艇泊位，是按反馈截图配准的高机位。按 **Esc** 回到岸上，往蓝色门架走；从浮桥回头看，旧泊位的高低两排石墙都能看到。不是另一张地图，也没有把参考图贴上去。

| 想看哪里 | 在本目录执行 | 看什么 |
|---|---|---|
| [小艇泊位](proof/cape-forest/views/31.png) | `bash run-cape.sh 31` | 高低两排收口和靠岸的那片林子。Esc 回草地 |
| [灯塔转角](proof/cape-forest/views/7.png) | `bash run-cape.sh 7` | 左侧短护栏到此收住，前方可去灯塔，也可左转下沙滩 |
| [塔外日落](proof/cape-forest/views/8.png) | `bash run-cape.sh 8` | 俯瞰沙口与近岸。Esc 回塔下 |
| [林下入口](proof/cape-forest/views/32.png) | `bash run-cape.sh 32` | 沿浅色落叶穿过林坡，然后接回西侧海堤 |
| [沙口](proof/cape-forest/views/33.png) | `bash run-cape.sh 33` | 顺旧坡回到塔前岔口 |
| [西堤回望](proof/cape-forest/views/34.png) | `bash run-cape.sh 34` | 从堤岸反向穿林，不沿沙滩硬绕灯塔 |

**WASD** 走、**Shift** 跑、**M** 看图、**T** 换时段、**H** 隐藏提示。环岛橙线表示步行路线，不表示整圈都有混凝土海堤。塔后的短虚线是现有草坡上的穿林段。

[同机位前后对照、跑图和接缝检查](proof/cape-forest/README.md) · [画面依据、哪些是推断、复测方式](docs/CAPE_FOREST.md)

---

<details>
<summary>上一版及更早版本的记录（历史图片、旧里程与旧校验值不代表当前构建）</summary>

# 鸟白岛 · 海堤环行

在本目录运行 **`bash run-seawall.sh`**。人在西湾岸上，海在左手边。沿栏杆走，遇到村子和码头沿原步道通过。**M** 地图的橙线连成一圈；细短分支可以拐入村路。**WASD** 行走，**Shift** 跑步，**T** 换光线，**H** 隐藏提示。

[游戏实拍与新旧对照（PDF）](proof/seawall/Seawall.pdf) · [实走路线图](proof/seawall/views/coast-atlas.png) · [逐项复测](proof/seawall/README.md) · [制作说明及复跑方法](docs/SEAWALL.md)

| 想先看哪里 | 在本目录运行 |
|---|---|
| [西湾岸上](proof/seawall/views/26.png)，沿海堤往外岬走 | `bash run-cape.sh 26` |
| [海面侧望](proof/seawall/views/30.png)，按 Esc 返回这段海堤 | `bash run-cape.sh 30` |
| [阁楼窗边木箱](proof/seawall/views/27.png)，左右挪动看箱盖 | `bash run-cape.sh 27` |
| [下村门阶](proof/seawall/views/28.png)，走上平台右转，再到门口 | `bash run-cape.sh 28` |
| [西湾岔口](proof/seawall/views/29.png)，走左边上村路，往东再下坡，沿低路回到这里 | `bash run-cape.sh 29` |
| [北岸旧码头](proof/seawall/views/M.png)，外圈连续跑图的实际起终点 | `bash run-cape.sh quay` |

**一圈约 3.28 公里**。新接 7 段，沿用 7 段。海堤是窄步道，不是机动车公路；经过码头、海滩、神社和岬角时会接回不同的原有铺地，不会另铺一条平行路。海面视角是固定镜位，26、27、28、29 均是落地视角。30 返回的岸上位置与 26 不同。

名称含 **Seawall · Island Walk**，使用独立配置目录。下文保留先前各版的玩法和记录；当前编号以本页顶部和 `bash run-cape.sh --help` 为准。

---

## 校舍与屋顶

**先玩 `bash run-cape.sh 16`**。人在泳池旁，按 **E** 翻过铁网。跟着箭头沿池边到白色设备屋，走过木棚和体育馆前面的低顶，从靠右的外梯上蓝灰屋面。走到屋脊后半段再转向后连廊，踩上校舍灰瓦，靠近左侧凸窗按 **E**。进屋后，面朝走道时左前方是放着三件物品的桌子；右转，沿箱堆另一侧的木台阶上去，在邻窗前按 **E** 看海。

| 想从哪里开始 | 在这个目录运行 |
|---|---|
| [学校全景](proof/campus-rebuild/views/17-start.png)，Esc 回操场 | `bash run-cape.sh 17` |
| [从体育馆屋顶看向后连廊](proof/campus-rebuild/views/R1-rear-bridge.png) | `bash run-cape.sh 25` |
| [灰瓦上的左窗](proof/campus-rebuild/views/A17-left-sash.png)，E 进入 | `bash run-cape.sh 18` |
| [阁楼走道](proof/campus-rebuild/views/24-loft.png)，转身看木台 | `bash run-cape.sh 24` |
| [桌面三件物品](proof/campus-rebuild/views/23-table.png)，走动恢复普通视角 | `bash run-cape.sh 23` |
| [邻窗开窗后](proof/campus-rebuild/views/19-open.png)，按 E 开合 | `bash run-cape.sh 19` |
| 校内面向大门，E 开门出校，右转沿池墙下坡 | `bash run-cape.sh 22` |
| 从小卖铺经村子到学校 | `bash run-cape.sh 13` |

**WASD** 行走，鼠标转向，**E** 攀爬或开窗，**G** 开关路线提示，**H** 隐藏提示，**M** 地图。16 已开启引导，按 G 会收起。攀爬点可原路返回；窗边的三件物品是可近看的摆设。

[路线、建模依据与差异](docs/CAMPUS_REBUILD.md) · [游戏实拍、同角度前后对照与复测](proof/campus-rebuild/README.md)

前版窗口标题含 **Island School · Rooftops**。以下是以前各版的记录；里面的方位、入口和截图以本页上方为准。

---

## 历史版本：学校阁楼桌面

在工程目录运行：

```sh
bash run-cape.sh 23
```

一开始是[同一间阁楼里的桌面近景](proof/attic-table/23-table.png)。走动或明显转头后，镜头自动恢复 [65° 普通视野](proof/attic-table/standing.png)。想从屋顶走进去，运行 `bash run-cape.sh 18`，靠近左天窗按 **E**。进来后往右前方看，木桌在两排搁架之间、倒放凳子旁。回到入口旁的另一扇窗按 **E** 看海，原窗可以出去。**H** 隐藏提示。

新增的是左前方带扣记事本、斜放的白布扎木件和带四把锁的圆盖箱。三件都是原地的立体模型，不能拾取或开锁；没有另加剧情。[查看阁楼里的摆法](proof/attic-table/loft.png) · [建模依据、边界与实测](docs/ATTIC_TABLE.md)

以下保留前版记录。当前窗口标题为 **Attic Table**，使用独立配置目录；旧版的 **23-alley.png** 是截图序号，与这版的新入口 `23` 无关。白鸟居仍用 `bash run-cape.sh alley`。

---

# 鸟白岛 · Island Details 试走版

从这里开始：`bash run-cape.sh 17`。按 **Esc** 回到操场，走到泳池菱网旁按 **E**。沿白设备屋、木棚、蓝灰色屋面到瓦顶，左窗进阁楼，旁窗再按 **E**。

- **小卖铺**：`11` 从海堤走过来；`shoproad` 看来路；`eaves` 在檐下看斜邻屋；`12` 看扭蛋机和两屋之间的空位。
- **学校**：`13` 从小卖铺外按 **G** 走到校门；`16` 直接到网边；`18` 入口天窗；`19` 邻窗；`22` 开门后右转下坡。
- **山腰村**：`alley` 看白鸟居，左右都能走；`rooftops` 看栏杆下的房子。`6` 是另一处面海的神社入口。

[本版修正、保留和差异](docs/ISLAND_DETAILS.md) · [学校全景](proof/island-details/views/17-campusview.png) · [檐下](proof/island-details/views/33-eaves.png) · [鸟居巷](proof/island-details/views/23-alley.png)

以下为历次版本记录。当前标题含 **Island Details**，走自己的存档目录。校门坡路沿用 **Pool Grade**。

---


## 上版：鸟白岛 · 校门到坡下民居

**先试 `bash run-cape.sh 22`。** 人在校内面朝大门，按 **E** 开门，沿中间走出，再顺着右边泳池的菱纹墙往下。过一道弯就是第一排屋前；回头可从同一条坡回到学校。本版窗口标题含 **Pool Grade**。

- `20` 从坡道转角向住宅看，`21` 从第二排的低巷回望；`14` 校口望海，`17` 俯视校区。
- `13` 从小卖铺出发，经低处的住宅巷汇入同一条坡。**G** 导向学校，**M** 开关地图，**H** 隐藏提示。
- `15` 操场朝木楼，`16` 从池网旁开始翻越，`18` 灰瓦屋顶，`19` 阁楼内推窗。

[本版断面与实测](docs/SCHOOL_POOL_GRADE.md) · [校门外](proof/pool-grade/07_gate_out.png) · [泳池墙脚](proof/pool-grade/01b_toe.png) · [旧岔路原位置](proof/pool-grade/02_forest_report.png)

---

以下为旧预览的说明、截图或验收记录。学校地面、挡墙和路线以本页上方新版本为准。旧版里的独立灰前坪和穿林上山弯道已经取消。


## 山腰学校 · 总览重建

这版重建体育馆、退到两栋楼之间的连接桥、围池挡墙、校门和前景山林。[试走与变更说明](docs/SCHOOL_OVERVIEW.md)；用 `bash run-cape.sh 17` 先看全校。

### 学校入口与阁楼

从小卖铺外走上山用 `bash run-cape.sh 13`，校门望海用 `14`，进校看操场用 `15`，池畔按 **E** 翻网用 `16`，俯看全校用 `17`，灰瓦上翻窗用 `18`，阁楼内推开邻窗用 `19`。**G** 切换上学路线提示，**M** 看地图。

[历史版实机校区总览](proof/school/17.png) · [上版历史验证](docs/SCHOOL_CLIMB.md) · [校口望海](proof/school/14.png) · [俯看全校](proof/school/17.png) · [从邻窗望出去](proof/school/19.png)

下面是历次预览的记录；旧平地学校已由本版山腰校区取代。

## 海堤小卖铺 · 指定参考图修正版

`bash run-cape.sh eaves` 到你指定照片对应的檐下方向；`bash run-cape.sh 11` 从海堤走，不用走上坡；`bash run-cape.sh 12` 直接看店前。移动或转头后回到普通站姿，**H** 隐藏提示、**M** 打开地图。

这次让小卖铺横着摆，藤墙邻屋斜着摆，低路用独立的小弯接回旧街。前坪留空，店旁白屋之间的窄缝也能实际走进去。

[檐下实机图](proof/shop/eaves.jpg) · [实际平面](proof/shop/photo-layout.png) · [本次调整和测试](docs/PHOTO_REFERENCE.md)

## 山腰村道与下海坡路

运行 `bash run-cape.sh 9`，左手靠海向前走。凸面镜旁右转是鸟居巷；不进巷再直走约 30 米，左转下坡就能到海边。按 **J** 从海面回看，**Esc** 返回步行。也可用 `bash run-cape.sh 10` 直接看水面镜头。

[本版实机图、海边进村路线和复测命令](docs/VILLAGE_ART.md) · [屋顶与海湾](proof/village-art/bay.jpg) · [鸟居巷](proof/village-art/alley.jpg)

这一版在护栏外补了连续的村落。走进鸟居巷，过右墙尽头后向右转才是石门，左侧另有一条缓坡。想直接到巷口可运行 `bash run-cape.sh alley`。

[上一版记录（旧截图）](docs/VILLAGE_SLOPE_FINAL.md)

## 码头和海岬

从普通码头出发：`bash run-cape.sh`。直接看八处参考机位：`bash run-cape.sh 1` 至 `bash run-cape.sh 8`。[八图对应、实机截图和验证命令](docs/CAPE_WALK_FINAL.md)。

**T** 切换白天、日落、星夜；**L** 看灯塔的塔外和塔廊镜头，再切回步行。下面是上一个动画港湾版和沿用区域的说明。

## 先前的动画港湾版

Godot 4.4.1 漫游工程。从码头出发请运行 `bash run-harbor.sh`。从白羽望海的右侧岸地看空泊位请运行 `bash run-lookout.sh`。移动用 WASD，地图按 M，隐藏提示按 H，整岛飞览按 V。

[五处起点、实机照片、改动与重建](docs/ANIME_HARBOR.md) · [导览图](proof/harbor/map.png) · [登船口](proof/harbor/bow.png)

![凹形泊位](proof/harbor/berth.png)

## 原有全岛山形与登山入口

用 **Godot 4.4.1** 打开这个独立的 3D 漫游版本。在解压后的工程 文件夹里运行：

```sh
bash run-island.sh
```

**V** 看整岛，**F** 从高空返回步行，**WASD** 移动，**鼠标** 转向，**Shift** 加速，**空格 / Ctrl** 升降。**M** 步行导览，**H** 隐藏操作栏。普通启动 `bash run-summer-pockets.sh` 仍从港口出发，也能按 V 查看整岛。

![实景俯览](proof/island/island.png)

[看山形变化、对照、验证与重建方法](docs/P1_ISLAND.md)

```sh
bash visit-mainland.sh valley    # 谷口看村屋后的山脚
bash visit-mainland.sh bank      # 看水库对岸的山脊
bash visit-mainland.sh village   # 从高处回望聚落
bash visit-mainland.sh office    # 从镇公所附近走向林坡
```

这是主岛地形和植被的独立预览，不是官方地图。港口和学校保持原位，百米街道仍按原高程行走。要体验完整登山过程，请从下面的登山口起步。

## 林间山径

独立、非商业的原创漫游习作。从环路的林道口开始，可以沿土路上山，越过两个回头弯，走到山顶的大树底下。这里没有任务、战斗或剧情触发，山路的位置与尺寸是为连贯步行设计的，并非原作测绘图。

### 沿原山径走一趟

进入解压后的工程 目录，运行：

```sh
bash run-mountain.sh
```

从 **⑨ 林道登山口** 顺着土路向前走。上第一个长坡时，抬头留意林间的小巢箱；过两道回头弯，找石缝里的水，再去 **⑩ 山顶大树**。按 **M**，山径附近的导览图右上角会显示沿路高程，橙点标出你所在的路段。再按一次 M 收起。按 **H** 可以隐藏操作栏拍照。

[看步行地图](proof/mountain/map.png) · [山行指南、建模源文件与验证方法](docs/P1_MOUNTAIN.md) · [场景对照说明](docs/P1_MOUNTAIN_REFERENCES.md)

```sh
bash visit-mainland.sh climb    # 如果只想看第一段长坡
bash visit-mainland.sh ridge    # 从山顶草地前出发
bash visit-mainland.sh bridge   # 从海边短桥前出发
bash visit-mainland.sh trail    # 从环路鱼形路牌出发，走堤岸小径
bash run-summer-pockets.sh      # 普通启动：保留原来的港口起点
```

即玩版已备好 Godot 4.4.1 模型缓存；源码版第一次打开或改动模型后，会先准备资源再进入漫游。以上入口均为同一个可步行场景，快速入口只改变起步位置和视线，不移动岛上的地点。

M 图的 ⑦ 是鸣濑家外院、⑧ 是岛外缘岩台。临海短桥在 ⑧ 前的转角，不要走到 ⑤ 南滩小堤找它。详见[堤岸和外院步行指南](docs/P1_OUTER_WALK.md)。

## 低地步道与灯塔岬

[旧版低地示意图](proof/offroad/map.png) · [六处漫游指南](docs/P1_WALKS.md) · [校园](docs/VILLAGE.md) · [低地路网](docs/LANDSCAPE.md)

按 **M** 打开导览图。下船后沿石阶或两侧坡巷进入港后路口，左转经过食堂。灯塔岔路沿海延伸约 391 米。继续沿镇公所大道走，经过学校和泳池，抵达加藤家和粗点心店所在的住宅区。回港可走田舍道。

## 用 Godot 4.4.1 运行（桌面端）

在装有 Godot 4.4.1 或更新的兼容 4.x 版本的电脑上，可用以下命令检查引擎和缓存状态。只检查，不打开游戏。也可以从 Godot 编辑器打开 `project.godot` 后按 F5。

```sh
bash run-summer-pockets.sh --check
```

- **WASD / 鼠标**：第一人称行走 / 转视角。
- **Shift**：跑步；**F**：自由飞览 / 回到步行；飞行中 **Space / Ctrl** 升降。
- **H**：隐藏操作提示以拍照；**Esc**：释放鼠标，点击场景重获控制。
- 正常出生在港口。渡轮可步行上船，仅供观览。

## 可重复验证

以下命令假设 `godot` 指向上述引擎、项目已经正常启动过，或使用的是已准备好资源的即玩版。

```sh
godot --headless --fixed-fps 60 --path . --script res://tests/verify_mountain_walk.gd
godot --headless --fixed-fps 60 --path . --script res://tests/verify_mountain_landing.gd
godot --headless --fixed-fps 60 --path . --script res://tests/verify_lowland_roads.gd
godot --headless --fixed-fps 60 --path . --script res://tests/verify_trails.gd
godot --headless --fixed-fps 60 --path . --script res://tests/verify_player_fixture.gd
godot --headless --fixed-fps 60 --path . --script res://tests/verify_round_island_walk.gd
godot --headless --fixed-fps 60 --path . --script res://tests/verify_harbor.gd
godot --headless --fixed-fps 60 --path . --script res://tests/verify_quay_walk.gd
godot --headless --fixed-fps 60 --path . --script res://tests/verify_port3_waiting_walk.gd
godot --headless --path . --script res://tests/verify_port4_terrain.gd
godot --path . --resolution 1280x720 --script res://tests/capture_landscape.gd -- "$PWD/captures"
```

最后一条跑的是同一 Godot 场景的真实相机采图，需要可用的图形环境。它不代替手动走场或硬件性能测量。运行源文件不包含第三方素材、原作的图片、模型、音乐或代码。山径的参考与具体取舍见 `docs/P1_MOUNTAIN_REFERENCES.md`。旧地形的原作对照与几何取舍见 `docs/LANDSCAPE.md`；旧版验证文档作为历史保留，编辑源详见 `source_blender/` 和各生成工具。

## 范围

项目以海岛外景为主。岩台边的两处开口可以走进去，住宅仅为外景。没有地图内的传送、完整音景或浏览器发行。没有将 1080p 60 FPS 作为已经验证的指标。


</details>
