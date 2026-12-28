# 学校外坡：重放与静态检查

**对象。** 田边看向泳池下方十四户的坡面在 `CampusEntryGround.glb` 的 `GateRoad-col` 上，显示与碰撞共用。不是 `SchoolEastBank-col`，也不是 `LowerPoolLane` 的石脚。地形坐标转换为 `[-x-297, y+26.4, -z-146]`。仅编辑这张网格的临环路部分，不写 `ground.glb`、房屋、台阶、树、门前路线、田地和西岛。住宅地坪没有降高；这里的“层次”是坡面上不等高、会消失的岩肩，不是住宅搬迁。

**输入。** H 或仍使用 H 原始入口地形的副本。原 `CampusEntryGround.glb` SHA-256 为 `87bc0e4212ab9f81e6ea60b60885139342fd1d7cf1c3ca1f531ad0eb09e936ac`。**不要将已经重塑过的入口地形再次送入生成器。** 原始资产、项目内 `tools`、测试数据保留原路径。工具目录 D 只需 `bank.py`、`verify_east_bank.py`、`east_views.json`。生成需要 Python 3 和 NumPy；验证另需 C++17 编译器，使用项目原有三角形采样器。可从任何工作目录执行，脚本不依赖旧临时目录。不要加 `python -O`，检查使用断言。

```bash
set -eu
H="/path/to/pristine-project"
D="/path/to/east-bank-tools"
S="$(mktemp -d /tmp/east-bank-replay.XXXXXX)"
python3 -B "$D/bank.py" --source "$H/assets/village/ground.glb" --output "$S"
export SEAWALL_FIELD_MODULE="$S/field.so"
g++ -std=c++17 -O3 -shared -fPIC "$H/tools/seawall_surface.cc" -o "$SEAWALL_FIELD_MODULE"
python3 -B "$D/verify_east_bank.py" --source "$H/assets/village/ground.glb" \
   --candidate "$S/CampusEntryGround.glb" --views "$D/east_views.json"
```

重放输出只有 `$S/CampusEntryGround.glb`。a6 SHA-256：`f5b50084d24af6dcf820d36d506de3e909f3196582528d9ca92be0f26bf7288c`。不同 NumPy 或平台的浮点末位可能不同，以检查和画面为准。要只读检查已经集成的 I 版本，用同一采样器运行：

```bash
I="/path/to/integrated-project"
python3 -B "$D/verify_east_bank.py" --source "$H/assets/village/ground.glb" \
   --candidate "$I/assets/village/CampusEntryGround.glb" \
   --context "$I" --views "$D/east_views.json"
```

`--context` 使前后两次都使用 I 的周边资产，只替换 H/I 的入口地形，因此不会把不同工作区的其他地形修改归因于本坡。若要核对整个 I 版本的不同资产，仍需整体验收。

**生成方法。** 按原环路靠山一侧顶点取得底标高和趾脚边界。由宅基和两棵已落地树的位置约束高处轮廓。空隙处后切坡肩，西侧可用位置向环路方向展开原埋边，坡身按高度求逆生成断续岩肩；共享边一致细分、压制局部过陡离群值并重新计算法线。模型从 95,350 顶点、189,297 面增到 136,487 顶点、271,571 面，仍只有一个 GateRoad 面组。运行时不执行生成器。

**可选材质。** `east_shader.patch` 是针对 H 的 `lighting/campus_entry.gdshader` 的独立 diff；`campus_entry.gdshader` 是对应完整版本，二选一即可。凹凸来自变形后坡面的两种空间尺度回归残差，写入顶点 R/G；B 标记适用区域，原地形 B 不到 0.10。只在该坡增加岩色、苔色及凹缘明暗，不新增砖纹、植物、挡墙或路面。仅替换几何而不使用该补丁仍受原地形材质控制。着色器与运行时帧率需在实际游戏中复核。

**a6 静态结果。** 详见 `verified.log`。用已有面索引和最高命中身份核对，不以房屋中心点或数学高度函数代替碰撞表面。比较覆盖原环路横截插值 25,938 点、入口路面及邻接区 23,968 点、下村路线 3,806 点、门阶 308 点、学校主/支路线记录 686 点、里巷记录 711 点、住宅巡回记录 1,203 点。14 户四边每边 501 点，原轮廓、外扩 7 cm 和 22 cm 这三组各 28,056 次采样（含重复角点）；树根 30,816 次采样；可见石脚 7,348、碰撞点 5,784。所有命中身份不变，差值均小于 0.01 mm；树根最浅埋深 5.65 cm。1,401 条边界边的连接关系不变，沿边 12,609 次采样无超过 1 mm 的外露，所有三角形平面投影方向为正。

**量纲和限制。** 在 X=-284.5 至 -232 每隔 0.125 m，沿世界 Z 以 0.085 m 步长插值，找 4.65 与 14.95 m 的首个等高线交点。418 个有效配对的平均横向展开 3.210→4.164 m，最窄 1.188→1.299 m。这不是垂直路缘的净空，也不意味可从坡面步行上山。主坡统计窗口为 -285.7<X<-230.6、环路内缘至其 Z+9 m、4.75<Y<16.6 m。该窗口 >80° 的三角形水平投影面积 13.220→11.526 m²，最大坡角 84.286°→84.308°，最窄处仍是岩坎。全部变动涉及 103,393 个三角形；窗口外西端埋边有 1 个 85.67° 的极小三角形，投影面积 0.003648 m²，中心低于原土，最高角约露出 3.6 cm，非路面。不可声称全体坡角都降低或整个模型没有 >85° 的面。

**画面。** `east_views.json` 包含 H 既有东侧远景、Lo10–13 近景与另外八个斜角，共 13 站，可交给项目的 `tests/capture_continuity.gd` 的 `--poses=` 参数。核对站位地面和归属并不等于真机渲染或角色走测。本静态检查不启动引擎，不包含材质编译、帧率、角色胶囊或导航保证。
