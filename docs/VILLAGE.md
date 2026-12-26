# P1 村落外景与学校泳池

场景采用[山谷和海岬路网](LANDSCAPE.md)，沿用原有玩家控制。位置为 Godot 米制坐标，建筑局部 +Z 朝向道路。街区方位、体量、配色与“潮风食堂”店名均为本项目设计。建筑仅开放外部。校园内可以沿池边走一圈，水面有波纹，不可下水。

| 地点 | 中心 (X, Y, Z) | 朝向 | 外景与实机截图 |
|---|---|---|---|
| B01 役场 | -40, 4.05, 81 | 北 | 入口与公告栏 |
| B02 食堂 | -20, 4.25, 49 | 东 | 檐下与售货机 |
| B03 学校 | -254, 4.2, 39 | 南 | [校门](../proof/offroad/entrance.png) · [钟楼](../proof/offroad/school.png) · [泳池全景](../proof/offroad/pool.png) · [池畔](../proof/offroad/poolside.png) |
| B04 民宅 | -351, 4.1, 55 | 北 | 三户石阶 |

[动画第一话取景对照](https://summer-pockets.main.jp/2025/04/12/anime01/)提供男木岛街巷、学校与石井商店的背景资料。[Reflection Blue 舞台探访](https://www.thun-techblog.com/index.php/blog/summer-pockets-reflection-blue-model-photo/)用于核对岛上役场等现实参照。只取地标类型与环境线索，所有几何和材质均在项目中生成。技术参考包括[屋面出檐与瓦片阵列](https://3dtudor.com/products/japanese-roof-generator-blender)、[Blender 网格接口](https://docs.blender.org/api/current/bpy.types.Mesh.html)和 [Three.js 模型加载示例](https://github.com/mrdoob/three.js/blob/dev/manual/examples/load-gltf-car-path.html)。

## 学校与泳池

沿镇公所大道往住宅区走，学校在去加藤家的途中。穿过刻有「鳥白島」的校门，正面是钟楼和校舍。进门右转，沿绣球花坛走到写着「プール」的门，顺坡上池岸。不必飞行就能从一端走到另一端，经过遮阳棚后沿另一侧折返。

- 参考[泳池背景对照](https://summer-pockets.main.jp/2024/07/29/pool/)中的长泳道、浮标、矮墙与遮阳棚。水面 25 × 8.2 米，四条泳道；两条长边外的铺地分别宽约 1.75 米和 2.18 米，短边留出约 5.35 米和 6 米。尺寸是本工程的设计值，并非原作或现实学校的测绘数据。
- 庭院沿用两层校舍与钟楼，新增花坛、树荫、球场线、自行车停放架和旗杆。泳池有护网、排水格栅、跳台、扶梯、救生圈、计时钟与遮阳座椅。泳池入口约在 (-248.3, 4.34, 57.5)，池心约在 (-244.8, 4.28, 39)。
- 水面在 Godot 中以端点和泳道线为参照做波纹与折射近似，不需要二次渲染场景。Blender 与静态 GLB 中保留简化水面和标线。学校的水体碰撞单独标记为禁止降落；在水面上方按 F，会恢复到上一个安全站立点。这条规则不改变水库或海面。
- 定向重建只需 Blender 4.3.2 与思源黑体 CN Bold 或 Noto Sans CJK Bold。不要对其他建筑运行全量生成命令来更新这一个地点。工程根目录下执行：

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/build_village.py -- --school
godot --path . --import
godot --headless --fixed-fps 60 --path . --script res://tests/verify_pool.gd
godot --path . --resolution 1280x720 --script res://tests/capture_village.gd -- "$PWD/proof/offroad" school pool poolside entrance
```

Godot 4.4.1 的独立校园验证从最近的环岛路点起步，走至教学楼门口、入泳池门、验证水边及上空降落，再步行和反向跑步绕池、原路出门回环岛路。共 17/17 项，路测位置沿路线累计约 250 米。图中泳池全景为高处取景，其余三张为步行视高；均为桌面引擎截图，不是移动设备性能报告。

## 港后街区

- 港口保留两条台阶旁的坡巷和一条连接上街与主路的住宅巷。台阶入口原先的横墙在村落版打开，原港口和轮渡模型不变。
- 港后台阶两侧与上街共三店七宅，粗点心店已迁至加藤家附近。店名、顺序和巷路走向由项目设计。[动画 PV 取景记录](https://summer-pockets.main.jp/2024/09/18/anime_pv/)与[直岛取景资料](https://summer-pockets.main.jp/naoshima/)用于区分港口、坡巷和加藤家附近的街道，无法确定游戏内每段距离。
- `assets/village/harbor.json` 的 lots 为米制 XYZ，lanes 沿用地形工具的 XZ 加高度。修改后重建地面，若移动整条街也需同步调整 `build_village.py` 的 lines 电杆坐标。路面按地形网格采样，碰撞由下方地形提供。
- 生成街区模型用 `blender -b --python-exit-code 1 -P tools/build_village.py -- --street`。重建地面、导入与图册的命令见下。港后测试和采图分别用 `tests/verify_street.gd` 和 `tests/capture_street.gd`，输出到 `proof/street`。

## 修改与重建

- 在 `assets/village/sites.json` 调位置、Y 轴角度和地块半宽半深。改动后需重新生成地形与建筑。原版地形保存在 `assets/terrain`，主场景优先加载独立的 `assets/village/ground.glb`。
- `tools/build_village.py` 中的 cottage、roof、civic 控制民宅、屋面和公共建筑。使用思源黑体 CN Bold 或 Noto Sans CJK Bold 生成招牌网格。建筑 GLB 含 Godot 的 -colonly 碰撞代理，民宅石阶采用斜面碰撞。
- `source_blender/village` 按建筑提供可编辑的 Blender 文件、OBJ 与配套 MTL、无色 STL。后两种格式只含可见构件，STL 用于外形交流，未做打印封闭性处理。
- 如需离线图册，请执行后面两条 npm 与 Python 命令重新生成 `proof/village/index.html`。旧图册嵌有旧模型，不会随 GLB 自动更新。新图册可直接打开，支持拖动、缩放、分解与点选。尺寸含院坪，顺序为宽、深、高。

以下为全村重建与图册自制流程，须在工程根目录运行；会重写多处模型。

```sh
blender -b --python-exit-code 1 -P tools/build_village_ground.py
python lighting/build_maps.py --coast-only
blender -b --python-exit-code 1 -P tools/build_village.py
godot --path . --import
godot --headless --fixed-fps 60 --path . --script res://tests/verify_village.gd
godot --path . --resolution 1280x720 --script res://tests/capture_village.gd -- "$PWD/proof/village"
mkdir -p proof/village
npm install --prefix /tmp/p4view three@0.170.0 esbuild@0.25.5
python3 tools/village_preview.py /tmp/p4view
```

## 早期村落版验证记录（不作为 P1 全岛验收）

港后街区测试从码头出发，走北坡、南坡和住宅巷，中途不重置角色。随后分别从最近的巷口走到 10 个店宅门前并返回，共 24/24。旧版另有全岛顶视图与港后斜俯视图，未随此修订包提供。

六个入口分别从最近的环岛路点出发，走到门前再返回，共 12/12。主场景双向环岛 14/14，港口轴线 26/26，候船区 22/22。Godot 无头导入时 dummy 渲染器报告 texture_2d_get 空参数，图形模式实拍五个视角均成功。

当前地形测试和重建方式见 [地形说明](LANDSCAPE.md)。
