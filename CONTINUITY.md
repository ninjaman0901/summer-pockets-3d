# F · 校坡、草鞍和灯塔林

独立 Linux 桌面试玩，基于 E，保留此前港后坡巷、加藤家侧门和院内动线。不是发布版，不覆盖前版；旧文档描述的是当时状态。

## 直接去看

在本目录运行 `bash run-summer-pockets.sh` 从码头出发，也可以加下面的定位参数：

- `bash run-summer-pockets.sh -- --harbor=poolbank`：泳池下坡。向上看路侧，再沿白墙走到弯角。检查挡墙下方、坡脚、树根与墙顶。
- `bash run-summer-pockets.sh -- --harbor=saddlewest`：西口。斜着进草地，尝试绕开原来那条笔直的路。另一个起点 `saddlehigh` 在草坡中部。
- `bash run-summer-pockets.sh -- --harbor=capewood`：紬线的海岬林。走入林间，先看树冠间的塔顶，再沿亮处走到海边。从 `capegrove` 或 `capelightedge` 可直达林内和林缘。
- `bash run-summer-pockets.sh -- --harbor=towerfoot`：灯塔门前。沿既有旋梯上到灯室，再步行下来。

[八页同机位对照](proof/continuity/校坡、草鞍与灯塔林_F版实机对照.pdf)。实机图在 `proof/continuity/before` 和 `after`；相同 XZ、俯仰、朝向和垂直视角，离实测地面 1.65 米。地面本身修复后，相机绝对高度也会变化。带 -bare 的是隐藏树木与建筑的独立查漏图，而非普通游玩画面。截图脚本不是实走测试。

## 这版到底动了什么

1. 校坡。学校东侧旧壳与地表分开，游玩时能看到背面。重合并场地和碰撞、校坡与主地表接边，保留独立菱纹挡墙。六个局部地表点及相邻法线一起更新。1,788 个接缝采样最大差 0.2111 毫米；1,504 条墙脚剖面落在土内；13,082 个道路及邻近路线点标高未变。433 组树根按中心和根周复核，19 株近路树和 14 株山肩树增加锥形树皮、树根过渡，树冠并未被用来挡洞。
2. 草鞍。撤掉的是旧 SchoolRoad 最后一段 S222→390（147.725 米，12,800 个旧路三角面），不是去校门的巷道，也不是更早已经撤掉的约 62 米 ValleyRoad。保留 S222 作为与 ValleyNorth 的连接，原东口接 IslandRingRoad。可以从旧西口直接走过草地到东口，测试中心轨迹 160.844 米，也可经北路和内环绕行 387.63 米。新旧相差至少 5 厘米的区域约 4,647 平方米；按南北剖面统计，横坡不超过 25° 的连续带中值约 30.75 米，这是地形指标，不是清空树木后的无障碍通道宽度。去掉交界处两套树影与天空反光，主地面与肩坡共用一张标高梯度图和实际树根图。
3. 海岬林。保留神社、海滩和灯塔支路，在林下让出能偏离旧路的空间，重新分布部分树冠，让光线和海面逐段出现。五条穿林检查轨迹是测试路径，不是五条铺出来的新路。总往返约 450 米，包含走回原支路，非动画里测出的距离。**这片不是久岛鸥的旧轨森林。** 本版不含下一阶段鸣濑外庭和旧轨岔道。

## 验证与重建

游戏画面均来自本地 Godot 实机；未打入动画截帧、音乐或原游戏素材。动画只用作构图和空间关系参考。地形高度、方位、宽度和连续走法是试玩设计，不声称与动画完全一致。近处分枝仍有少数偏直，草坡不代表山地全岛已重排。文档区间、米数只对应这里的物理模型。

- `bash run-summer-pockets.sh --check` 检查资源。运行 `bash tools/check_continuity.sh` 使用角色控制器复跑各组测试，详细新日志写入独立临时目录；入口选择检查会更新本地 optional-starts.json。
- F 原始日志、分项轨迹、接边与墙脚审计保存于 `proof/continuity/logs/`。个别门槛为分段测试，不能视为岛上每栋住宅都有室内。环岛海岸和内环是两条不同线路。
- 重建只在 F 的额外副本操作。把只读 E 路径赋给 E，使用系统 Python、NumPy、C++17；在副本根目录运行：
```sh
W=$(mktemp -d)
g++ -O3 -fPIC -shared -std=c++17 tools/seawall_surface.cc -o "$W/terrain.so"
export SEAWALL_FIELD_MODULE="$W/terrain.so" OPENBLAS_NUM_THREADS=1
python3 -B tools/continuity_school.py "$E" "$W/school"
python3 -B tools/continuity_saddle.py "$E" "$W/saddle"
python3 -B tools/build_continuity.py "$E" "$W/school" "$W/saddle"
python3 -B tools/cape_woods.py
python3 -B tools/soft_saddle_light.py
python3 -B tools/check_continuity_school.py . "$E"
```
- 重新导入 GLB 后测试新副本。如果改变了树木、坡度或树林，需重新测量 `scripts/living_collars.gd` 的根座轮廓，不可直接套回旧数据。照相相机列表在 poses.json 与 bare.json，PDF 脚本使用 PySide6。
