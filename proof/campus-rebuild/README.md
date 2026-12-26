# 校舍与屋顶 · 实拍与复查

所有图由 Godot 4.4.1 在同一场景实际渲染，1280 × 720，没有原片截图、角色或绘制的对照底图。图号仅指所对照的画面，不表示和参考逐像素相同。运行时按 H 可收起提示。

## 先看这些角度

- [本版 17 高处全校](views/17-start.png)；另保留同机位比较：[旧版](../island-details/views/17-campusview.png) → [本版同焦距同位置](views/17-previous-axis.png)。新 17 按全景图的构图调整，**不是**旧版同机位。两种俯视都只用于观察，Esc 回到实际站位。
- [设备屋顶回看木棚](views/A10-cover.png) → [体育馆前檐](views/R1-white-annex.png) → [外梯](views/R1-gym-ladder.png) → [金属顶](views/R1-blue-gym.png) → [屋脊上看后连廊](views/R1-rear-bridge.png) → [连廊尽头](views/A14-metal.png) → [灰瓦屋脊](views/A15-gray-tile.png) → [入口窗](views/A17-left-sash.png)。
- [站在过道看向尽头](views/B04-room.png) · [再往里看](views/B04-aisle.png) · [转头看入口地板](views/B05-entry.png) · [全室](views/24-loft.png) · [白布与木台](views/24-return.png)。沿入口方向看，左边的三件东西在 [桌面特写](views/23-table.png) 和 [恢复普通站姿](views/standing.png) 都可见。
- [走到邻窗，关着时](views/B10-closed.png) → [开启后](views/B11-bay.png) → [左转看村子](views/B12-village.png) / [稍向右转](views/B12-wide.png)。这三张开窗图由 16 起步后的同一人眼转向拍摄，名称里的 wide 不改变 65° 视角。另有 [19 号启动后只按 E](views/19-open.png)。
- [操场仰看钟楼](views/A12-clock.png) · [大门朝外](views/A01-gate.png)。看坡度可从 22 号开门后顺右侧池墙下行。

## 哪些是步行，哪些是观景

| 记录 | 内容 |
|---|---|
| [完整路线，87/87](qa/route-gpu.log) | 从正式 16 起步，W 行走，E 在五处攀爬或过窗，邻窗开、关、再开；退回同一入窗，原路折返，随后看木楼、开大门。普通走动 236.94 米，另有 52.65 米攀爬轨迹；普通移动最长离地 0 帧。含 19 张实拍，其中两张是回到操场后才切换的高处观景，其余使用正常脚下站位和 65° 人眼 |
| [只按方向提示，13/13](qa/campus_guide-poolside.log) | 单独从 16 起步，只取界面八向提示，不给行走目标坐标。每五个物理帧按当前箭头转向，方向触发点按 E，一直到邻窗推开 |
| [18 号与桌沿，42/42](qa/attic_table-dormer.log) | 走入左窗、接近桌子、后退、到不同的邻窗三次开合、从原窗退出，检查胶囊、脚下和视点 |
| [桌面与阁楼，26/26](qa/table-camera.log) | 单独从 23 拍桌面，初始焦距为 17.7°。走动恢复 65° 后在同一房间行走、转头拍 B04、B05 和 24 方位。并非把 23 镜头用于窗景 |
| [16](qa/16.log) · [17](qa/17.log) · [19](qa/19.log) · [24](qa/24.log) · [25](qa/25.log) | 检测真实启动入口。19 单独负责验证玩家脚没动，按 E 就能在正常视角看到海 |
| [几何与旧文件对照](qa/geometry.log) | 从 GLB 的真实索引三角面读回：10 个动作端点、四个窗洞、窗脚处 136 条竖直断面、前方不存在第二座桥的 36 个位置、后连廊 50 个剖面、木棚上没有突入的树干、原桌面与新屋体的互穿检查。在 assets、scenes、source_blender 中，除校舍、校舍数据及局部枝叶数据外，另 202 份文件不变，含 48 份二进制模型 |
| [门到坡下 17/17](qa/singlegrade-gateexit.log) · [坡面 16/16](qa/grade_profile-gateexit.log) · [封边 9/9](qa/seal-campus.log) | 实际走到第一户约低 4.07 米，几何采样约 4.09 米；沿墙脚 1,133 站、2,266 支射线，抽测没有接缝失接。旧林道及岔口没有复现 |
| [小卖铺到学校 6/6](qa/singlegrade-schoolwalk.log) · [码头到学校往返 11/11](qa/from-port.log) · [池边 20/20](qa/pool-campus.log) | 另三次独立回归，分别约 319.31 米、1,834.29 米、252.53 米。坡道、村屋、船和港口沿用旧版。这里不把不同测试的里程拼在一起 |

白堤的 6 条射线均首先碰到原 C04 护栏，略去玩家自身和透明防坠体。B11 中投影端点约是 (652,416) 与 (601,412)，在图正中偏下。**无遮挡不等于在画面上足够醒目**，这段小堤实际只露出较细的白线。详见[建模差异](../../docs/CAMPUS_REBUILD.md)。

## 复跑

在工程根目录逐项运行，每次先关闭前一个实例。下列命令用全新文件夹保存截图，不替换现成实拍。脚本在后台使用已存在的无焦点输入路径以免抢用鼠标，仍跑真实物理、步行动作和 OpenGL 渲染。不是性能测试，也不代表人工首玩一定不会迷路。

```sh
bash run-cape.sh --check
bash run-cape.sh 16 --check-start
shots="$(mktemp -d)"
bash run-cape.sh 19 --proof "$shots/19-open.png"
CAMPUS_SHOTS="$shots" bash run-summer-pockets.sh --engine-args --audio-driver Dummy --resolution 1280x720 --single-window --disable-render-loop --fixed-fps 60 --script res://tests/verify_campus_route.gd -- --harbor=poolside
TABLE_PROOF="$shots" bash run-summer-pockets.sh --engine-args --audio-driver Dummy --resolution 1280x720 --single-window --disable-render-loop --fixed-fps 60 --script res://tests/verify_attic_camera.gd -- --harbor=table
bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --script res://tests/verify_campus_guide.gd -- --harbor=poolside
python3 -B tools/check_campus_rebuild.py
python3 -B tools/check_attic_table.py
printf '%s\n' "$shots"
```

两项几何复查需要 NumPy，正常试玩不需要 Python。若仍保留前版，可将其目录作为单独参数传给 `tools/check_campus_rebuild.py` 再做字节比对。校舍模型的生成入口为 `tools/build_school_rebuild.py`，室内物件在 `tools/campus_interior.py`，不要用旧版本的独立生成脚本回写本版模型。
