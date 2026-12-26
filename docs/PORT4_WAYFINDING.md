# Port4 · 环岛路与灯塔路口的标示

标示是原创、实体、不依赖交互的浅色路缘小牌，采用可控摆放和单柱薄碰撞。场景 `res://scenes/wayfinding/island_road_signs.tscn` 用世界坐标；主场景实例化，无需位置覆盖或修改按键。

- 港后环路路口在 X−4.6、Z9.15，实测脚下 Y6.419；路牌埋入 .025 米。靠港一侧只标 NORTH LOOP / COAST LOOP，不提前把渡口指成灯塔直达通道。
- 灯塔唯一分岔旁在 X9.9、Z−40.3，实测地面 Y12.055；路牌埋入 .025 米。只有一个 LIGHTHOUSE 柱牌，前后两面镜像箭头，分别从环路两个方向指向同一东侧坡支路。
- [高松市官方男木岛介绍](https://www.art-takamatsu.com/summerpockets/ogijima/)和[香川县官方步行线路](https://www.my-kagawa.jp/feature/setogei/ogijima)提供窄路、坡道、石阶和徒步灯塔的实地参考；这两处牌子、道路循环和可玩路径是原创布局，并非官方路线复原。
- Port3 码头、渡船、白色门架、登船桥与候船棚的模型及骨架未改动；GLB SHA-256 `194999be0a2244899eb5c5094288c822576f02c99f24be9ec6704f986008eac4`。整套港区仅作刚性旋转平移。
