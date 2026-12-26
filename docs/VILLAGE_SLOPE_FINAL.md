> 上一版记录。下方图集和测试结果属于先前版本；请参阅[新版实机图和路线](VILLAGE_ART.md)。

# 鸟白岛 · 从山腰村道走到海边

[实机图集：山腰村道与鸟居巷](../proof/village-slope/01-village.jpg) · [从坡顶到海边](../proof/village-slope/02-slope.jpg)

在工程目录打开终端，运行 `bash run-cape.sh 9`。开场面朝东，左边是能看见海的护栏，右边是木屋和围墙。不带编号启动仍从码头出发。

## 沿着两组图走

1. 顺着[山腰村道](../proof/village-slope/lane.jpg)走，隔着左侧护栏看[屋顶和海湾](../proof/village-slope/bay.jpg)。走到[凸面镜](../proof/village-slope/mirror.jpg)时，路右边是[围墙夹着的窄巷](../proof/village-slope/alley.jpg)。进巷后可以走上缓坡，穿过白色鸟居。看完回到镜子旁，恢复左手靠海的朝向。
2. **不进巷，继续直走约 30 米，左边才是[下海坡口](../proof/village-slope/junction.jpg)。** 在这里不下坡，也可以[继续直走](../proof/village-slope/straight.jpg)，经过树木、电线杆和几户人家，沿东口下山。
3. 左转下坡，回身能看见[坡顶横街和挡墙](../proof/village-slope/uphill.jpg)。再面朝下坡方向，刚下第一段就向右看，[灰瓦屋顶](../proof/village-slope/roof.jpg)在护栏下方。沿双侧护栏前行，越过[贴地看海的位置](../proof/village-slope/low.jpg)，顺着[右弯](../proof/village-slope/bend.jpg)走到海岸。从村道到岸边，实际高差约 20 米。
4. 坡脚是横向的[沿海步道](../proof/village-slope/quay.jpg)，两边都可以走。想看最后一张图的构图，按 **J**，从[海面回望坡路](../proof/village-slope/water.jpg)。再按依次切到[弯道上方](../proof/village-slope/pan.jpg)、贴地、返回原位。**Esc** 可提前退出观景。镜头在海上时，人仍在原地，不需要越过护栏落水。

**WASD** 走路，鼠标转向，**Shift** 跑步。**M** 打开[地图](../proof/village-slope/map.jpg)，村道附近右上角有局部路线；再按一次收起。**H** 隐藏提示，**T** 切换日光、日落和星夜。灯塔观景仍用 **L**。

## 快速看某一段

把地点名接在 `bash run-cape.sh` 后面，例如 `bash run-cape.sh roof`。这些入口都在同一张地图上，`mirror` 是回头看镜子，`uphill` 是回头看坡顶。

| 区域 | 可用地点名 |
|---|---|
| 村道 | `lane`（9）、`rooftops`、`bay`、`mirror`、`alley`、`junction`、`straight` |
| 海坡与岸边 | `slope`、`uphill`、`roof`、`descent`、`green`、`bend`、`quay` |
| 固定镜头 | `water`（10）、`pan`、`low` |

两组共 20 张图对应本地动画第 3 集约 08:26 至 09:44、09:58 至 10:58。按你指出的岔路关系连接场景，后一组第 7 至 9 张是同一弯道的连续摇镜。图中的孩子用来辨认巷口，没有加入人物或剧情；巷里的鸟居也没有与灯塔旁的神社合并。路长、高差和连接段是为步行设计的，远处村屋与树木比参考画面简化。这里的图片均为工程内 3D 场景截图。

## 复测命令

在工程目录运行。最后一项用角色实际走跑，从码头经村道、窄巷和沿海步道返回码头，包含往返与护栏检查。

```bash
bash run-cape.sh --check
bash run-cape.sh 9 --check-start
bash run-cape.sh 10 --check-start
bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --script res://tests/verify_lane_walk.gd
```

若要自己留图，使用图形桌面执行 `bash run-cape.sh water --proof "$HOME/Downloads/海面回望.png"`，可将 `water` 换成上表任一地点名，并指定新的 PNG 绝对路径。

## 本机验证

Godot 4.4.1：从码头出发，经过村道、鸟居巷及下海坡，走完分支并返回码头。连续走跑测试 49/49（约 3.24 公里；无飞行、传送或脚下悬空）；额外双向检查 40/40，岸边护栏和镜头返回 19/19，旧码头到灯塔 17/17，环岛双向 14/14。海岬漫游旧版独立保留。
