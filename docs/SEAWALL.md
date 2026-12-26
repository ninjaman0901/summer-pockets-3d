# 海堤环行：建模依据与复跑

## 四个画面

前三张是旧版的实际画面。以每张原画与旧场景的六个机位作特征匹配，三角定位后估算 65° 相机。用于核对的有效重投影点分别为 81、287、516 个。存下的是相机坐标 `tests/seawall_eyes.json`，没有把参考画面带进模型或贴图。新旧实机图均用同一组坐标拍摄。高处的机位是观察用的，不能用它证明角色走到了某处。

1. **阁楼木箱。** 是邻窗前面叠着小灰箱的深色木箱，不是桌上的宝箱。旧木箱的可见芯板与箱盖争夺同一深度。拆开可见表皮和碰撞体，芯板顶面比木盖面低 25 mm，木板、压条、斜撑和钉件分层。相同构造的 5 个箱子一起重建。之前的桌面、三件陈设和相邻的窗户保留。
2. **下村住家 Sc02。** 房屋中心约为世界坐标 (−294.45, 7.56, −224.55)。旧楼梯受级数上限约束，末级离坡面约 2.1585 m；看到的整面直板不是能走的台阶。新梯从门槛往下先走 9 级，在平台转向后再走 10 级，沿右侧短道接回村路。门槛至梯脚高差 3.316 m。阶面分开建模，梯侧下穿实际地形，步行碰撞按同一高程做成连续坡面。抽查不是只看正立面：低处看梯脚、侧向看挡土，再从道路走上门阶并原路返回。
   - 用校外、海湾、池下三批共 68 处门前的现状剖面，重做其中 26 处梯脚、平台或转向。按坡度选直跑、转角或临水短桥。保留其余能衔接的短门槛。另处理两栋挡墙与 5 条住宅横巷的贴坡，挪掉占用梯道的旧布局。
   - `assets/village/settled.json` 逐户记录。before 是旧末级离地量；新梯用带横坡的连续碰撞贴合中心，toe 是末端横截面 13 点最不利的横向高差，不是几何底部漏缝。Sc02 该差为 0；另几处边缘有横坡，最大约 15.4 cm（Sc28）。不是无障碍道；门扇本身没有改为可交互室内。
3. **西湾岔口。** 两条路都要留。左上从约 4.74 m 升至 21.59 m，经白鸟居巷口、海坡和店铺支线；右边是原本较低的 CapeRoad。旧版沿早期坡面撒植被，按枝叶逐个排除，出现草木进路、树长在砌块坡上、部分树干或树冠单独留下等穿插。两块地表的绿色还沿旧分块直线截断。重新按实际三角面采样，垂直于地面投影，沿每株周边 14 方向检查路缘；全岛程序种植按树根整株排除，贴墙的陡面另按坡度过滤。新旧坡面用相同世界坐标渐变与细节。路牌背面单独分层。没有证据可以将旧场景问题归因于同时运行几个代理。
4. **海堤。** 参考镜头能支持的是一段浅色旧混凝土墙、窄台面、深色立柱与横索、林石坡和间隔出现的电杆。将这种做法延伸到主岛是按需求进行的场景设计，并非原片给出了整圈道路、长度或坡度。海岛轮廓取自现有主岛连续干地的外边界，不连接装饰性远岛。没有更改原渡轮、凹泊位或其进出朝向。西端只剪开堵住新接口的横向护栏；小卖铺旁退掉冲突的旧护栏，保留店铺朝向和屋隙。灯塔沙滩仅局部重铺旧连接，保留原灯塔、神社、沙地与通行方向。

## 沿岸路线

主环按实际路面中线水平长度约 3,280.28 m，新接约 2,925.17 m，沿用约 355.11 m。新段路面宽约 2.67–3.05 m；三条接村短道宽约 2.32 m，合计 72.2 m，不计入一圈。游戏 M 图以港口在左的方向绘制，浅橙色是海堤，三条细线通向内陆。[实走图](../proof/seawall/views/coast-atlas.png)另将复用段着黄、新段着橙。

| 区域 | 段名 | 类型 | 水平距离 | 接口 |
|---|---|---|---:|---|
| 北 | wharf | 沿用 | 113.3 m | 北岸 · 旧码头及店前海墙 |
| 北 | shopcut | 新接 | 270.5 m | 北岸 · 松坡外墙至钓场岬 |
| 北 | jetty | 沿用 | 3.7 m | 钓场岬 · 保留原石台入口 |
| 东北 | northbay | 新接 | 151.2 m | 东北岸 · 望潮坡至沙滩西口 |
| 东北 | shore | 沿用 | 54.1 m | 海之家 · 沙滩步道和防波堤入口 |
| 东 | culvert | 新接 | 624.5 m | 东岸 · 海岬石崖到候船室背面 |
| 东 | port | 沿用 | 25.6 m | 码头 · 候船室、登船口后方原铺地 |
| 东 | pierout | 新接 | 51.7 m | 港湾 · 候船室至盐仓内侧 |
| 东 | headland | 沿用 | 42.8 m | 盐仓 · 原岬角港道 |
| 东南 | outlook | 新接 | 225.6 m | 东南岸 · 听松端眺望台 |
| 南 | cliff | 沿用 | 112.6 m | 神社 · 原挡墙及岬角护栏段 |
| 南 | lowlight | 新接 | 87.6 m | 灯塔 · 东侧潮堤 |
| 南 | sand | 沿用 | 3.1 m | 灯塔 · 原沙滩缓坡 |
| 南、西、北 | wharfwest | 新接 | 1514.1 m | 南岸 · 西湾 · 西外岬 · 北岸旧堤西口 |
| 西 | orchards | 支线 | 23.4 m | 西村 · 旧环线入口 |
| 西 | fishing | 支线 | 9.6 m | 西湾 · 渔村入口 |
| 西 | outercape | 支线 | 39.2 m | 西外岬 · 山路尽头 |

环线以北岸旧码头为起终点，因此 wharf 在物理日志里分为 quay_depart 和 quay_finish。地图实际外圈和 `verify_perimeter.gd` 使用同一份 `coast_walk.json`。低路、穿村巷、登山折返和全岛旧内圈依然是不同路线。

- 海边墙体按岸线曲率放样，不用平板盖住原码头。挡水面、堤顶、岸肩、索栏、脚座和接口有各自几何。按地形变化布置深色柱的混凝土锚块、吊索、电杆、林石与草丛。新路的连续挡边碰撞与美术细柱分开。
- 钓场台面保持原有石路，退让至两侧路肩；港口背面穿过原有铺地，而不覆盖登船区或跨水铺一条直线。候船室后与盐仓之间重用更长的原港道，避免岸肩挡住港道。
- 正反向完整外圈使用正常物理帧、W / Shift 和转向，不传送、不切飞行、不覆盖玩家坐标。路线检查与额外的地面探测分开：每 ≤0.49 m 一组，中心与两侧各一条碰撞射线，偏移取半宽以内、最多 0.76 m。中心至估计高程最大差约 5.5 cm。按约 1.53 m 水平长度测得最大局部坡约 25.6%，在北湾弯内侧。不是全路平均坡度，也不是逐帧抬脚的瞬时变化。部分接口仍然偏陡。七段挡边各抽一点慢走、跑撞、回退，三条支路各自从原道进出。
- 审查旧路线时，旧连续回港测试在校门前固定写了 26.4 m，而目前这段已是下坡。按现行 `school_grade.json` 相邻测点插值得约 25.94 m。只校正测试目标高度，不移关卡，不动 XZ 或放宽 0.11 m 限差。
- 用到的来源是用户给的截图、现有游戏与游戏内实际地形。没有对识别不了的其他角落做逐像素还原承诺，也没有加入原片、原曲、角色或额外剧情。

## 在项目目录复跑

运行直接使用现有 Godot 4.4.1 与随附资源，不必重建。测试输出放在自己新建的空目录。以下各命令依次执行，不要与另一个游戏实例并跑。

```bash
bash run-cape.sh --check
OUT="$(mktemp -d)"
walk() {
  local item="$1"; shift
  bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 \
    --script "res://tests/verify_${item}.gd" -- "$@"
}
walk perimeter --harbor=quay --trace="$OUT/forward.csv"
walk perimeter --harbor=quay --reverse --trace="$OUT/reverse.csv"
walk coast_links
walk seawall_contacts
walk thresholds
walk east_lanes
walk bay_split --harbor=bayfork --trace="$OUT/fork.csv"
walk lane_network --trace="$OUT/old-lanes.csv"
walk p1_continuous_coast
walk coast_atlas --harbor=seawall
walk seal --harbor=campus
walk singlegrade --harbor=gateexit
```

木箱测试需真实图形显示，非 headless。相机依次做小幅横移和前后移动，取 18 帧，再在同一位置取 4 帧；逐帧投影同一批可见箱盖点。画面粒度与抗锯齿会影响读数。另有各机位 PNG。学校上屋顶通过正常移动和 E 键，按原攀爬机制衔接。

```bash
OUT="$(mktemp -d)"
mkdir -p "$OUT/campus"
capture() {
  local item="$1"; shift
  bash run-summer-pockets.sh --engine-args --audio-driver Dummy --resolution 1280x720 \
    --single-window --disable-render-loop --fixed-fps 60 --script "res://tests/verify_${item}.gd" -- "$@"
}
WALL_PROOF="$OUT/box" capture crate_motion --harbor=crate
WALL_MAP="$OUT/map.png" capture coast_atlas --harbor=seawall
CAMPUS_SHOTS="$OUT/campus" capture campus_route --harbor=poolside
for i in 26 27 28 29 30; do bash run-cape.sh "$i" --proof "$OUT/$i.png"; done
```

## 仅供美术开发：重建资源

仅在新版的独立工作副本中执行，不能在旧版里跑，也不用于正常启动。BASE 指向未改过的 CampusRebuild；密集采样使用本项目的 C++ 三角面索引，动态库放在新的私有目录，不依赖系统临时目录中同名文件。需 numpy、OpenCV、C++17 以及此前生成工具所用的 Python 依赖。海堤模型依赖已修整的住宅地形，顺序不能倒过来。

```bash
BASE="$HOME/Downloads/Summer-Pockets-3D-P1-CampusRebuild-Preview"
export SEAWALL_FIELD_MODULE="$(mktemp -d)/seawall_field.so"
g++ -std=c++17 -fPIC -O3 -shared tools/seawall_surface.cc -o "$SEAWALL_FIELD_MODULE"
python tools/build_school_rebuild.py
python tools/build_house_settlement.py "$BASE"
python tools/build_settlement_plants.py "$BASE"
python tools/trace_inner_coast.py "$BASE"
python tools/build_seawall.py "$BASE"
python tools/seawall_finish.py "$BASE"
```

完成后以 Godot 4.4.1 重新导入，再按上面的路线复测。
