# 鸟白岛低地路网

按 **M** 查看或收起导览图。橙色箭头随玩家位置和朝向更新，金色是灯塔路。导览图和鸟瞰图都从工程的 −Z 一侧看向 +Z，港口在左，住宅区在右。

[导览图](../proof/offroad/map.png) · [新增步行点](P1_WALKS.md)

## 参考与设计

对照 [Reflection Blue 选点画面](https://www.4gamer.net/games/567/G056786/20210701008/SS/011.jpg)、[无印版玩家标注图](https://storage.moegirl.org.cn/moegirl/commons/c/c6/%E9%B8%9F%E7%99%BD%E5%B2%9B%E9%B8%9F%E7%9E%B0.png)、[编号及地点说明](https://moegirl.icu/%E9%B8%9F%E7%99%BD%E5%B2%9B)和[动画第一话港湾](https://summer-pockets.main.jp/wp-content/uploads/2025/04/a004.jpg)。编号是玩家整理的无印版索引，不能作为 RB 新增地点的官方坐标。项目没有使用原作图像或网格。

| 场景线索 | 本版安排 |
|---|---|
| 1、13、14 | 港口、镇公所和食堂在同一个低地街区 |
| 2、3、4、5 | 沿海港道、田舍道、连接镇公所和住宅区的大道、村内街巷 |
| 6–12 | 加藤家和粗点心店在同一住宅区，离港有一段路 |
| 19 | 学校和泳池靠住宅区一侧，镇公所大道经过校前 |
| 20–22 | 海滩、堤岸方向和内陆蓄水池各有通路，堤岸端仍为自然岸线 |
| 27–30 | 灯塔在伸向外海的独立岬角，海边缓坡过后才上山 |

岸线、坡度、长度和具体交叉口是为漫游设计的近似值。主路仍可双向走回港口。未完成所有编号地点，神社、洞窟和秘密基地等没有在图中冒充已建地标。

## 从港口出发

- 出候船亭沿石阶登顶，到日用品店前左转。经过食堂，在灯塔路口继续沿镇公所大道走，经过学校与泳池，进入加藤家和粗点心店所在的村落。回港也可沿平行的田舍道走。
- 在灯塔路口转进 灯塔路，沿海湾到林坡，最后一段上到 灯塔院前。从路口到院前约 391 米，按默认 3.2 米/秒连续步行约两分钟。
- 往海滩可以走学校路、谷底步道和海滩步道。港道在镇公所附近接回灯塔路的滨海段，村道和市场街共同连到西侧沿岸。

## 数据和重建

- `tools/lowlands.py` 定义道路、海岸、山脊及水面。道路控制点用 X、Z、高程，导出的 Godot 路线为 X、Y、Z。当前运行版本的步道宽度由 `assets/village/footways.json` 定义，主线 3.52 米，田舍道 2.74 米，灯塔路 2.71 米。旧版 `road_widths_m` 只保留作地形基准。
- `tools/island_grid.py` 为港区保留一米网格，外围采用两米网格。`tools/landscape.py` 生成地形、林地、水面和行走中心线。`tools/street_surface.py` 让路面贴合碰撞网格。
- 运行时加载 `assets/village/ground.glb` 和同目录的 `terrain_contract.json`。旧版 `assets/terrain/` 供港口数据继承及基准测试。调整地形后同步海面距离图。
- 位置表见 `assets/village/sites.json`、`hamlets.json` 和 `harbor.json`。更改地标时同步入口测试、路牌和 `scripts/island_atlas.gd` 的标注。

```sh
python tools/footways.py
blender -b --factory-startup --python-exit-code 1 -P tools/anime_harbor.py
godot --path . --import
for test in port4_terrain lowland_roads round_island_walk trails village street harbor quay_walk port3_waiting_walk
do
  godot --headless --fixed-fps 60 --path . --script "res://tests/verify_${test}.gd" || exit 1
done
godot --path . --resolution 1280x720 --script res://tests/capture_landscape.gd -- "$PWD/proof/landscape"
godot --path . --resolution 1280x720 --script res://tests/capture_atlas.gd
```

主路从出生点连续走两圈并往返加藤家和灯塔。15 条支路分别从入口开始往返。低地测试按道路中心线段长度加权，采样实际碰撞高程。原主线及九条低地步道共 3375 米，约 3316 米在海拔 6 米以内。长度以水平距离计，不含港口小巷、灯塔路和步道。水面和树林属于景观，未加入游泳或逐树碰撞，未做硬件帧率验收。
