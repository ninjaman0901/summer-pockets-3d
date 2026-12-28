# 西岬青柑与海松｜I 版原生静态候选

原创夏季海岛植被。植物、株位、摆设和尺寸是游览设计，不是游戏或动画原素材，也不代表这些位置有原作依据。地形和行走网络由主工程提供；没有增加道路、台阶、垫高、地形、围挡、房屋、路口、引导或任何播放逻辑。

**接入。** 将构建输出的以下三个文件对位放入独立 I 版，先让编辑器导入 GLB（图集嵌在文件中，默认导入器可在旁边生成纹理），在主场景 landmark_root 已建立后、装载 cape_light.gd 之前调用 preload("res://scripts/west_orchard.gd").mount(landmark_root)。根节点用世界恒等变换。

- assets/village/WestOrchard.glb
- scripts/west_orchard.gd
- lighting/west_orchard.gdshader

传入用户参数 --no-west-orchard 可不安装整组节点，包括树干碰撞。地面单独的磨痕和遮光由整合方处理，此开关不会改写地面。遮光取 west_orchard_roots.json 的 roots[].xyz 与 shadow_radius_m，而 radius_m 是包住全部顶点的投影半径，不能作为树干碰撞。capsule 是胶囊中轴两端和半径，米。地表草石、枝托、树叶和果实没有碰撞体。

**离线重建。** Python 3、NumPy、OpenCV。命令中的 PROJECT 指带 assets/village 的本地工程副本，用于核对住宅、原树和海环线；GROUND 指当前 I 版的 ground.glb；TRACE 为 west_headland_routes.json 和 west_headland_qa.json 所在的目录。输出目录必须是 /tmp 下的新路径。

    OUT="$(mktemp -d /tmp/west-orchard-check.XXXXXXXX)/out"
    python -B tools/west_orchard/build_orchard.py "$PROJECT" "$GROUND" "$TRACE" "$OUT"
    python -B tools/west_orchard/orchard_qa.py "$PROJECT" "$GROUND" "$TRACE" "$OUT"

生成器只读输入，直接对 IslandGround-col 的实际三角形做重心插值，输出三件运行文件和三份 JSON。west_orchard_geometry.json 含每组覆盖的网格下标，用来回读检验；west_orchard_qa.json 记录各路线保守距离、地面、树枝连接、地被入土、命名、三角形、支持面和六组构图建议。views_floor_plus_11cm 每项的首坐标为原地面加 0.11 米的落脚点，第二坐标为目视目标，末项是视野角，不是已验证的玩家测试起点。

**净空口径。** 逐株、逐丛、逐石计算 GLB 顶点的平面凸包，按每段折线向各个凸包的分离轴求保守下界，只会低估通行余量。叶片透明区、高枝、斜干都纳入；碰撞下界另扣 0.29 米人物半径和树干胶囊的最远投影。两种口径不可相加。旧植株用原树高 40% 的半径作额外参考，房屋距离为到地块中心而非檐口。海岸旧路已扣轨迹记录道路半宽。此检查不是引擎运行、角色实际连续通行或视觉验收。GLB 内嵌透明裁边植物纹理由 herbarium.py 矢量定义生成；没有下载或采样外部图像。NorthPaint 用于跟随项目光照预设。

**一条命令。** 从工程根目录运行：

    bash tools/west_orchard/rebuild.sh "$PROJECT" "$TRACE" "$GROUND"

如用当前整合版的地形，可省略第三项，自动读 PROJECT/assets/village/ground.glb。运行目录并不影响生成；从外部使用脚本的绝对路径也可以。实测环境 Python 3.14.10、NumPy 2.5.5、OpenCV 5.1.0，普通 python 即可，无需编辑器、GPU、Blender、网络或额外模型。态势对照地形必须是已含西岬的 I 版，不能用旧 H 版地形。H 工程可作为 PROJECT 提供住宅和海路台账，传入单独的 I 地形。读取的工程文件为 assets/village 下的 coast_walk.json、groves.json、hamlets.json、sites.json、places.json。请保留同一批巡行轨迹。主区外的局部抬地不应改变此候选模型，但地形来源哈希及原树、建筑对照记录会随整合版本变化。
