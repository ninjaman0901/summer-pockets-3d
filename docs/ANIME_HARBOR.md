# 鸟白岛 · 动画港湾版

这是从 P1-IslandTerrain 复制出来的独立工程。地形主体、学校、山路、蓄水池和既有聚落保留在原来的位置。打开本目录的 `project.godot` 可从码头开始。普通启动用 `bash run-summer-pockets.sh`，看整岛按 V，看地图按 M，隐藏提示按 H。

## 五张图对应的步行起点

| 参照 | 本地启动命令 | 实机预览 |
|---|---|---|
| ① 从岸边向岛内看 | `bash run-harbor.sh arrival` | [港后山村](../proof/harbor/hilltown.png) |
| ② 船头与门架 | `bash run-harbor.sh gate` | [停船](../proof/harbor/quayferry.png) · [凹形泊位俯视](../proof/harbor/berth.png) |
| ③ 绳栏、石阶、小海湾 | `bash run-harbor.sh cove` | [海岸步道](../proof/harbor/beachwalk.png) |
| ④ 浮桥与渔船 | `bash run-harbor.sh boats` | [小船泊位](../proof/harbor/pier.png) |
| ⑤ 从渡轮右舷一侧的草地望海 | `bash run-harbor.sh vacant` | [渡轮离港](../proof/harbor/baygate.png) |

用 `bash run-harbor.sh park` 可在同一草地看停靠的渡轮。两个状态在启动时选择，船不在运行中自动靠岸或驶离。以上位置均使用正常步行角色，预览图用同场景相机另行构图，镜头焦距可能不同。

## 空间关系

- 面朝岛内的渡轮位于两块岸地之间。船头、登船桥和门架都在 Z=5 米的轴线上。背向台阶向门架走，就能从正面上船。离港状态会同时移除船、登船桥和碰撞，并关闭水边开口。
- 从船面向岸，右手边是带路灯的草坪、矮墙、长椅和望海步道，走到尽头可以看三条工作船。小船及其浮桥仅供观赏。
- 沿候船亭旁台阶上行，左转进入港道。靠海一侧的绳栏设有下沙滩的开口。石阶可以往返。岛上的无标线水泥步道为 2.55–3.86 米宽，林间小径保留原先铺面。
- 参考了用户提供的五张图、本地动画第一话约 01:33、01:55 和 03:11 前后的镜头，以及游戏 OP00、OP01。用它们判断船头朝向、陆地位置和屋顶层次。尺寸、岸线细节、36 栋坡屋与望海位置是本版的空间设计。工程不包含参考原片和游戏文件。

## 重建

使用 Godot 4.4.1、Blender 5.3 和 Python 3 + NumPy。建模脚本沿用本机思源黑体 CN Bold 字库生成渡轮铭牌。运行已导出的 GLB 不依赖 Blender 或 Python。

```sh
python tools/footways.py
blender -b --factory-startup -t 3 --python-exit-code 1 -P tools/anime_harbor.py
godot --path . --import
python tests/verify_footways.py
for name in harbor quay_walk port3_waiting_walk round_island_walk trails school_from_port pool reservoir_rim beach headland mountain_walk
do
  godot --headless --fixed-fps 60 --path . --script "res://tests/verify_${name}.gd" || exit 1
done
godot --headless --fixed-fps 60 --path . --script res://tests/verify_vacant.gd -- --vacant
godot --path . --resolution 1280x720 --script res://tests/capture_harbor.gd -- "$PWD/proof/harbor"
godot --path . --resolution 1280x720 --script res://tests/capture_harbor.gd -- "$PWD/proof/harbor" --vacant baygate quaygate frompark
```

`source_blender/harbor/IslandTerrain.glb` 是这次改造前的地形基准。只重建步道时从它读取，避免重复缩窄。不要直接用旧版地形生成器覆盖新山体。港口的可编辑源为 `source_blender/harbor/berth.blend`，运行模型为 `assets/landmarks/berth.glb`。旧版 `port.glb` 和 `verify_port_axial_walk.gd` 只对应之前的侧面接船方案。

## 本版检查

- 港口 17/17，候船亭 22/22，空泊 5/5，新海湾往返 5/5。五个可选起点都检查了初始位置、朝向和地面接触。
- 主线 14/14，支路 31/31，港后街巷 24/24，学校连通 10/10，泳池 17/17，海滩 12/12，海岬 14/14，登山 19/19。三个水面边缘的抽样没有发现缺口。
- 逐条检查了 16 段水泥铺装宽度与顶点色，未保留车道标线。原地形 GLB 其余网格及索引一致。未做固定帧率性能承诺。
