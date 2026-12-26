# 鸟白岛港口 · 陆侧候船广场

这次只把格栅遮阳候船亭、凳子和时刻牌连同碰撞一起向内陆挪动。候船棚现在落在原有的陆侧平台上，周边是连续铺地；从棚里可以横向回到中央登岛石阶，不用经过靠海的护栏边缘。保留原本有间隙的遮阳格栅，不是封闭雨棚。没有加宽岸线、填新地块或改变岛屿主路线。

白色双柱门架不是候船棚，是船边登船设施，保留在红白渡船与真实登船坡桥旁。海岸、泊位长度、渡轮、登船坡桥、中央台阶、地形、光照和游戏启动方式都不变。双柱门架的形制和近船布置参考[动画抵港帧](https://summer-pockets.main.jp/wp-content/uploads/2025/04/a003.jpg)、[游戏港口背景](https://summer-pockets.main.jp/wp-content/uploads/2024/07/minato-2.jpg)；不把当前 3D 坐标说成官方地图。

候船棚屋顶投影范围 X10.11–14.52、Z59.50–69.18，地面标高 Y2，与 X18 中央道路分开。屋顶最靠海的一边距离岸上平台和伸海泊位的接缝 3.82 米。以场景实际机位验证顶部、候船广场与中央石阶的关系。

```sh
godot --headless --path . --import
godot --headless --fixed-fps 60 --path . --script res://tests/verify_port3_waiting_walk.gd
godot --headless --fixed-fps 60 --path . --script res://tests/verify_port_axial_walk.gd
godot --headless --fixed-fps 60 --path . --script res://tests/verify_island_walk.gd
godot --path . --audio-driver Dummy --resolution 1280x720 --script res://tests/capture_inland_waiting_plaza.gd -- "$PWD/pavilion-captures"
```
