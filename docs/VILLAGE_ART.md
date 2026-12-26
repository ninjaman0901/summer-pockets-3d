# 山腰村道 · 从瓦屋到海边

在工程目录运行 `bash run-cape.sh 9`。不带编号仍从码头出发。以下画面均来自同一张可步行的 3D 地图。

[村道、鸟居和俯视对比](../proof/village-art/compare-path.jpg) · [近屋、海湾和坡下屋顶对比](../proof/village-art/compare-key.jpg)

对比图左边是上一版，右边是本版，拍摄位置和视角保持一致。[村中横巷四个角度](../proof/village-art/compare-street.jpg)则全部是本版。

通过启动脚本直接进入的实机原图：[起点 9](../proof/village-art/9.png) · [鸟居巷](../proof/village-art/alley.png) · [灰瓦屋](../proof/village-art/roof.png) · [海湾](../proof/village-art/bay.png)

## 先看这三处

1. [村道开场](../proof/village-art/lane.jpg)：出发不用转身，左侧护栏外就能看见高低不同的瓦檐。稍向海侧转头看[近屋](../proof/village-art/rooftops.jpg)，再看[坡下的村落和海湾](../proof/village-art/bay.jpg)。电线、围墙、窗格、竹帘、排水沟和瓦脊都是场景中的几何细节。
2. [鸟居巷](../proof/village-art/alley.jpg)：在凸面镜前往右转，穿过水泥围墙夹着的窄巷。过右墙尽头再向右拐，才是白色石鸟居；也可以走左边那条缓坡。[过墙后看两条路](../proof/village-art/court.jpg)。两边都能步行折返。此处只做了巷口、石门和后面的一小片林坡，没有推定这里就是灯塔旁的神社，也没有补造神殿。
3. [灰瓦屋和坡后的邻居](../proof/village-art/roof.jpg)：从镜前沿原方向直行约 30 米，左转下海坡，再往右看。屋檐后面有错开的院落，屋顶之间还能望见海。沿坡转弯下到[岸边](../proof/village-art/quay.jpg)，往西沿绳栏走，房子之间的坡巷可以回到村子中段。

## 看清各层怎么连接

- [整片村落俯视](../proof/village-art/above.jpg) · [M 地图与局部图](../proof/village-art/map.jpg) · [沿海一排院子](../proof/village-art/westwards.jpg)
- [从海边进村](../proof/village-art/quayIn.jpg) · [在村中回看海面](../proof/village-art/upHomes.jpg) · [横巷向东](../proof/village-art/eastStreet.jpg) · [横巷向西](../proof/village-art/westStreet.jpg) · [东侧小路回到海边](../proof/village-art/eastReturn.jpg)
- [从下方向上坡看](../proof/village-art/uphill.jpg) · [沿路右弯](../proof/village-art/pan.jpg) · [在海面回看](../proof/village-art/water.jpg)
- 地图右上角小图按村道行走方向画，和全岛图的朝向相反。小图和全岛图的房屋轮廓来自同一份实际建筑坐标。橙线是村道，浅色细线是巷路。
- **WASD** 行走，鼠标转向，**Shift** 跑步，**M** 地图，**H** 隐藏提示，**T** 切换白天、日落、星夜。**J** 依次看海面、弯道上方、贴地镜头；**Esc** 回到原来步行的位置。**J** 只切换镜头，不会让人落水。室内和剧情不在本次范围内。

要直达某一处，运行 `bash run-cape.sh 地点名`。例如 `bash run-cape.sh alley`。

| 地方 | 地点名 |
| --- | --- |
| 村道 | `lane`（9）、`rooftops`、`bay`、`mirror`、`alley`、`junction`、`straight` |
| 海坡和岸边 | `slope`、`uphill`、`roof`、`descent`、`green`、`bend`、`quay` |
| 观景镜头 | `water`（10）、`pan`、`low` |

## 参考与自行设计的部分

- 对照两组共 20 张图和本机动画第 3 集约 08:26–09:44、09:58–10:58。第一组第 2–5 张能看到栏外的灰瓦、村落层次和开阔的蓝色海面；第 10 张的浅色石门偏在巷子右侧，左边仍有路。第二组第 3 张能看到坡下的灰瓦屋顶。
- 同一岸坡上的街巷如何连通、各户位置、檐口高度、村屋后面的小院和石门后的折返点，都属于步行场景的设计，不是动画证实的地籍图。没有在远岛上贴一排房子，也没有把海湾改成新的内陆湖。
- 这次新增中段与东侧 22 栋、沿岸 13 栋和 4 间附属小屋。局部图共记录 62 处建筑轮廓，含原有和调整过的住宅、工具棚；不代表 62 户可入内的家庭。地面、护栏、院落和巷道采用 3D 模型，树丛用固定在枝叶位置的笔触，材料采用原地生成的颜色和表面纹理。图集不含动画画面、游戏原图或人物。

## 复测

在工程目录内逐条运行。后四项均在实际主场景中驱动行走，不使用飞行或传送通过检查。

```bash
bash run-cape.sh --check
bash run-cape.sh 9 --check-start
bash run-cape.sh 10 --check-start
bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --script res://tests/verify_lane_walk.gd
bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --script res://tests/verify_lane_fork.gd -- --harbor=alley
bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --script res://tests/verify_shore_lane.gd -- --harbor=quay
bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --script res://tests/verify_hamlet_walk.gd -- --harbor=quay
```

第一条步行测试保留原有路线和标高，巷内走左支。第二条单独验证从巷口转入右支、穿过鸟居、回头，再走左支。后两条检查从海边进村、沿横巷往返及从另一个出口回到海边。

## 本版实测

用同一份 Godot 4.4.1 工程和实际角色碰撞体，在图中位置行走：

| 路线 | 通过 | 累计水平路程 | 物理帧 |
| --- | ---: | ---: | ---: |
| 原码头出发，经原有村道、左支和海岸后返回码头 | 49/49 | 3,239.72 米 | 43,896 |
| 从鸟居巷口进、右穿石门、回头再走左支 | 9/9 | 50.05 米 | 1,028 |
| 从海边入村、走西段、从东口回海边 | 11/11 | 236.54 米 | 4,543 |
| 从海边走上坡间的两条横巷再返回 | 13/13 | 349.89 米 | 5,386 |

每一项都包含往返或重叠路段，不能相加当作新路总长。这四组检查均没有飞行帧或离地帧。穿门与绕行两次通过门前位置时，沿横向相隔约 2.6 米。沿海东口的地基和矮墙已经让出巷道，树冠也移出了行走视线。

另测了村道 2,460 个落脚点、海边视角切换与防落水（19/19）、海岬操作（19/19）和步行（17/17）。旧码头有船（11/11）、无船（10/10）、离港保护（5/5）及正反向环岛（14/14）也通过了复测。

## 重建本次模型

正常游玩不用生成资源。若要修改模型，在工程目录用带 NumPy 的 Python 依次运行下列命令。生成器只读取本工程已附的高程场、种植底稿和模型，不读取影视文件。

```bash
python tools/build_lane_upper.py
python tools/build_lane_hamlet.py
python tools/build_lane_wharf.py
python tools/build_lane_bowers.py
```

下一次运行启动脚本会按需导入更新的模型。如需另存一张实机图，可在图形桌面运行 `bash run-cape.sh lane --proof "$HOME/Downloads/山腰村道.png"`，使用一个尚未存在的绝对路径。
