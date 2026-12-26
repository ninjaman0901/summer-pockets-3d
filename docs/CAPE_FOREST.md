# 海岬与林下：制作与复测

## 哪些来自画面

- 最近反馈图是小艇浮桥，不是灯塔。先用蓝色门架、桅杆、栈桥分格、近岸矮墙配准反馈机位。旧版和新版均在同一 65° 垂直视野下拍摄。31 号入口可在游戏中复查；高机位只改变镜头，不把角色放到空中。原来蓝色门架、渡船、小艇、泊位踏步的网格没有改动。
- 较早的第 2 张参考里有浅色分层挡墙，植物在后方；不支持草土穿过墙背。新做的混凝土收口逐段贴合泊位后沿，按高低分别接回堤岸。在水下收住原先穿出来的土坡，并把半埋在墙里的树移回岸上。
- 较早的第 6 张能从鸟居方向透过树看到灯塔。第 7 张是转角，能见左边一截白栏、坡口、通往塔屋的矮墙、右手树荫。第 8 张从上往下看，塔脚有草地、沙口和短坡。这些画面不足以支持把新海堤或护栏沿塔脚绕一整圈。保留原先转角的短弯栏、老矮墙、塔屋、通往沙地的旧坡，撤掉后加的通长铺装、填坡、栏杆及相应碰撞。
- 从林下穿回西堤的约 25.7 米是为连续步行推定的连接，顺原生地形走，地上只有疏密变化的草木和落叶。没有挖隧道、加桥或放一层透明承重板。线路、尺寸、镜头位置是本项目内的设计与测量，不是作品设定数据。参考图不进入游戏或验收目录。

## 地台、旧路面和枝叶

- **港口前排民居**：从村巷和房侧看，旧地形有两块突起，挡住整扇窗和电线杆。只整平两间屋之间的庭地，保留周围坡度和屋基。瓦房背侧地台落差大，在原环路下按原坡面切出一小段实体石托。原环路、房子和电杆位置没动。十栋房逐一按原来的基座轮廓和窗框包络验算。
- **旧的可见路面**：有些路面顶点都在草地之上，但跨过地形三角面的中间仍被顶破。对两条港巷、灯塔山路与林间小径，仅在穿出的折点处分割旧面，新增点沿原来的地势落下。保留原顶点、颜色、法线、路宽和全部行走碰撞，不给灯塔再铺路。旧地基和踏步内侧本来就会埋入土里，不当作道路顶破来计数。
- **庭园和港边**：保留廊柱、长凳、栏杆；泊位候船廊旁一整槽花连盆移到长凳另一侧，把门廊外沿的盆栽收回人行净宽以外。候船廊的绿锥替换为逐片展开的小叶、花茎与白花。灌木与低枝按实际横向通道留空，转角处保留树荫和远处林冠。树的分枝和叶簇有远近细节层级，不把所有树缩成一个球。

## 怎么看证据

[对照与验收索引](../proof/cape-forest/README.md)。固定机位图检查视觉关系；真实角色行走另测，不拿传送拍照冒充实走。网格检查也不代表每个角度都不存在遮挡：

1. **墙体与坡脚**：直接读取 GLB，逐断面比对外沿与墙顶、内沿与坡肩两排坐标。再把行走面投影到原有地形，对平面交叠多边形的每个顶点比较高度，检查落在网格点之间的凸起。后一个检查针对九段新增路面、泊位背衬和旧沙坡的表皮，忽略无面积贴边及垂直面，不是对一切室内外模型的碰撞证明。
2. **树、灌丛和石块**：在实际图形设备上展开可见模型与 MultiMesh 实例，保留近景多边形及变换。与实景地面采样的中线和左右各一线比较，取四个人体高度（0.511、0.946、1.356、1.579 米），采样球半径 0.292 米。整张叶片几何卡都视为不透明，会比实际显示更严格。这里只验证选中的植被、树干、近路石块等组，不判断行人是否应该能穿过门、固定护栏、柱子和住宅。
3. **实景碰撞**：沿路线再查真实胶囊与物理场景，单独检查岸墙背后的实体。原有路线标记的高度偶有偏差，短射线没找到时才在同一水平位置扩大上下搜索范围，并记录恢复数量。守门的护栏、柱子、侧墙等接触另留记录，不算作树木；保留小卖铺上方盲坡末端原有横栏。它不是一条通往海面的路。
4. **实走**：环线从码头用正常输入连续出发，方向分别测。林坡只使用既有地面。分区测试可以从预设入口或各段起点开始，不能等同于一人一镜从头走过每一条岔路。所有图均为游戏本身的渲染，不包含动漫原帧。

## 本地复跑

Godot 4.4.1、Linux，先在本目录运行 `bash run-summer-pockets.sh --check`。以下按需逐项运行；有别的游戏窗口或机器温度较高时，先结束本轮再做下一组。在项目以外设定可写的 OUT 路径：

```bash
OUT="$(mktemp -d)"
walk() {
  local name="$1"; shift
  bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 \
    --script "res://tests/verify_${name}.gd" -- "$@"
}
walk seawall_contacts
walk perimeter --harbor=quay --trace="$OUT/forward.csv"
walk perimeter --harbor=quay --reverse --trace="$OUT/reverse.csv"
walk coast_links
walk cape_walk
walk harbor_walk
walk harbor_walk --vacant
walk port_gardens
walk fishing_track
walk lane_fork --harbor=alley
walk shop_walk --harbor=shopwalk
walk singlegrade --harbor=gateexit
walk seal --harbor=campus
walk gate_attic --harbor=dormer
walk attic_table --harbor=dormer
walk lane_network
walk p1_continuous_coast
```

植被实景检查需要真正的图形设备，不能改为 headless（空渲染器不保留有效的实例变换）。另外需 Python、NumPy、C++17；中间文件只存在 OUT 中。

```bash
c++ -O2 -std=c++17 tools/forest_scan.cc -o "$OUT/forest_scan"
FOREST_SCAN="$OUT/current" bash run-summer-pockets.sh --engine-args \
  --audio-driver Dummy --resolution 640x360 --disable-render-loop --fixed-fps 60 \
  --single-window --script res://tests/verify_forest_fit.gd --
"$OUT/forest_scan" "$OUT/current.mesh"
python tools/verify_cape_geometry.py
c++ -std=c++17 -O3 -fPIC -shared tools/cape_intersections.cc -o "$OUT/field.so"
SEAWALL_FIELD_MODULE="$OUT/field.so" python tools/verify_cape_depth.py
SEAWALL_FIELD_MODULE="$OUT/field.so" python tools/cape_ribbons.py
SHOT="$OUT/poses" bash run-summer-pockets.sh --engine-args \
  --audio-driver Dummy --resolution 1280x720 --single-window \
  --disable-render-loop --fixed-fps 60 --script res://tests/capture_cape_forest.gd --
```

## 仅供制作：离线资源

在独立副本中操作，不要在老版本里运行重建工具。继承校园版的旧地形生成步骤见 [前版制作笔记](SEAWALL.md)。本轮使用 C++ 接触检查采样器、校园版原始地形和未改动的海堤版。以下只用于重新制作，不需要为游玩而执行。

```bash
BASE="$HOME/Downloads/Summer-Pockets-3D-P1-CampusRebuild-Preview"
BEFORE="$HOME/Downloads/Summer-Pockets-3D-P1-Seawall-Preview"
export SEAWALL_FIELD_MODULE="$OUT/field.so" SEAWALL_BASE="$BASE"
python tools/build_seawall.py "$BASE"
python tools/cape_ribbons.py --fit
python tools/seawall_finish.py "$BASE"
python tools/cape_nature.py
python tools/cape_estuary.py
python tools/cape_fork.py "$BEFORE"
python tools/verify_cape_geometry.py "$BEFORE"
python tools/verify_cape_depth.py
```

重建后让 Godot 重新导入再核对。树种轮廓、枝条层级、就地回避和种植运行在 `botanical_tree.gd`、`walk_exclusion.gd`、`roadside_dressing.gd` 和 `lane_bowers.gd`。学校方向的独立树移回原渔道外侧；只移动该树和相应枝叶，不挪教学楼、校门、泳池或道路。小卖铺仅处理突出到坡口的一处垂藤，店面和隔壁房子方位不变。
