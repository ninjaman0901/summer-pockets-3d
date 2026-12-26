# 鸟白岛山行｜从旧林道到山顶树下

**想从头走，用 `bash run-mountain.sh`。** 这会把你放在原本可走的旧林道上，正对新的土路。若从港口开始，则沿原路上岸，经过食堂和灯塔路的岔口，沿环线往学校方向走，在田间小径 ⑥ 附近拐入山林。按 M 看 ⑨ 的位置：旧林道向上约 79 米后，沿分岔的浅色土路进山。灯塔仍在海边的岬角，不在这座山上。

[![M 步行地图与山径高程](../proof/mountain/map.png)](../proof/mountain/map.png)

## 怎么走

| 路段 | 路线水平里程 | 地面高度约值 | 观察点 |
|---|---:|---:|---|
| 环路转进林道 | 登山口前 79 米 | 4.65 米 | 村落与林地分开，沿弯坡进山 |
| ⑨ 旧林道岔口 | 0 米 | 14.3 米 | 新土路与旧林道接合，前段有短缓台 |
| 山腰长坡 | 51–65 米 | 21–25 米 | 树干分叉，旁边另一株树上有木巢箱 |
| 第一次回头 | 112 米 | 35 米 | 顺土路折回，放慢脚步看坡下 |
| 第二次回头 | 154 米 | 42 米 | 再次转向，往上留意路旁石缝与泉水 |
| ⑩ 山顶树下 | 206 米 | 46 米 | 林木让开，进草坪，在老树与矮石龛前停步 |

- **要看最明显的上坡**：`bash visit-mainland.sh climb`。坡不是镜头特效。到顶后转身看看身后的土路，再一路下山回到同一条环路。
- **要近看山顶**：`bash visit-mainland.sh ridge`。再往前十多米就是空地。
- **要从港口进岛**：`bash run-summer-pockets.sh`。旧入口 `west / shore / court / trail / bridge / shelf` 都在，详情见 `bash visit-mainland.sh --help`。
- **要看上升进度**：M 打开导览图，走到山径附近再看右上角。横轴是沿路线累计的水平路程，纵轴是世界坐标 Y，折线只用于导览。箭头图钉表示人在岛上的位置，圆点表示最近的路线采样点。

新山径水平长约 206.1 米，沿三维中心线约 209 米；从岔口到山顶抬升约 31.7 米，从原环路转入林道算起共抬升约 41.35 米。相对于港口步行地面，山顶高出约 44 米。都是本工程的设计数值，不是原作测量结果。

## 为什么这么做

[游戏片头、背景比对与动画实帧](P1_MOUNTAIN_REFERENCES.md)给出的是林脊、坡脚、巢箱、泉水、橘树和石龛等构图线索。漫游选取其中的地貌和景物重新建模，以一条原创小径连接几个停留点。没有把花田、伙伴室内基地和橘树假定成同一个地点，也没有添加人物、任务或采集事件。本轮不调港口、船位、学校、鸣濑家和海边短桥。

可见山体和步行碰撞由同一网格导出；旧道路及旧地形保留，局部山体边界下收至原土层。山径一带的旧散点先沿用原随机流程，再清除挡路植被和被抬高土层掩埋的旧树。F 离开飞览时以物理地面检测为准，如当前候选点处于新增山体内部，则尝试回到上一个安全站立点。自由飞行本身仍允许越过或穿过山体，不代表这些地方可步行。

## 编辑与重建

- `assets/village/MountainTrail.glb` / `source_blender/village/MountainTrail.blend`：山径与坡面，`assets/village/mountain_route.json` 给出中心线、里程和范围。
- `assets/village/MountainGrove.glb` / `source_blender/village/MountainGrove.blend`：林间树木、泉边石组和山顶地标。`mountain_grove.json` 保存布点记录。
- `tools/mountain_profile.py` / `tools/mountain_sampler.py`：剖面与三角形地面采样；`source_blender/village/mountain_heights.npz` 是重建时供景物接地的局部高度数据。游玩无需 Python、Blender 或该工具链。
- `scripts/mountain_trail.gd`、`scripts/mountain_grove.gd`、`scripts/mountain_access.gd`：载入山体、景物及局部接地处理。地图和角色仍用原岛的 `island_atlas.gd`、`player_controller.gd`，没有第二套角色控制器。

需要从作者脚本重建时，**请在副本中**从项目根目录依序执行。以下会重写对应的模型、作者场景和采样文件；普通游玩不需要执行。依赖 Python 3、NumPy、SciPy、Blender 4.3 系列。

```sh
python3 tools/build_mountain_trail.py
blender -b --factory-startup -t 2 --python-exit-code 1 -P tools/build_mountain_grove.py
```

## 验证

在项目目录执行，Godot 4.4.1。下面用于检查代码/碰撞，不是帧率测试。

```sh
bash run-summer-pockets.sh --check
bash run-mountain.sh --check
for scene in mountain_walk mountain_surface mountain_landing mountain_grove; do
  bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --script "res://tests/verify_${scene}.gd"
done
```

`mountain_walk` 从初始港口出发经环路和旧林道到顶，再下山沿学校一侧回港，只驱动正常前进、加速和转向。`mountain_surface` 检查两侧路肩和往返。`mountain_landing` 单独验证飞览落地；不会把飞行算作步行。固定相机截图则是为了检查构图，在有图形环境的独立新目录中运行：

```sh
bash run-summer-pockets.sh --engine-args --disable-render-loop --resolution 1280x720 \
  --rendering-method gl_compatibility --audio-driver Dummy --fixed-fps 60 \
  --script res://tests/eye.gd -- "$PWD/hill-views" mountain climb grove_nest hairpin grove_spring ridge map_climb
```

固定视点先在实际地面落脚，再用同一角色的视角采图，不是实走录像。若输出目录有同名图像，请换一个目录。
