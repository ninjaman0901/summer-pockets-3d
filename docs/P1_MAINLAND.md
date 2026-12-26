# 鸟白岛 P1 · 西侧旧街与南滩

这是原 P1 的单独试玩副本，不是港口预览工程。两处都在同一座岛，原有的学校、泳池、田间空地和港口继续保留。没有新增故事、任务、人物或室内交互。

## 从哪里开始

在这一版的工程文件夹里运行以下任一条命令。首次启动先导入资产。无需打开编辑器。

- `bash visit-mainland.sh west`：面朝西侧旧街的转弯处。先走进两排灰瓦房，留意一侧的晾衣架、排水管和电线，再近看另一侧石砌花台和门槛。可以走到九户门前，从石板路跨过路沟，不能进屋。
- `bash visit-mainland.sh shore`：从南滩绳栏旁朝海之家走。前方有通往木廊的小路和栏绳间的沙地开口；转身能走到蓝色小堤看海，沿路返回海滨公路。
- `bash run-summer-pockets.sh`：如之前一样从港口下船。西侧旧街是岛内 WestRoad 通往 MarketStreet 的岔路，在加藤家以南，两排住宅之间。南滩在导览的 **4 海之家** 与 **5 南滩小堤** 之间。两条直达命令只改本次起步位置，仍是这同一个场景、玩家和碰撞。

WASD 行走，Shift 跑，鼠标转向。M 打开地图，H 隐藏界面，F 切换飞行。推荐先步行看近景。

## 本次设计

- 房屋按原有地块和朝向逐户改外观。保留墙体与门柱原有碰撞，补花台和檐下顶面的小范围阻挡。手作浅灰瓦脊、深檐、格门、百叶、阳台、石积与树形。电线杆托架附着于廊柱，不在行人中间再立杆。调整过的是 MarketStreet 两排共九户，不是全岛批量替换。
- 两侧路沟、格栅、玄关石板、绣球和草丛按原地形高度排布。平缓饰面沿用脚下路基碰撞，排水沟不是可跌入的深坑。
- 南滩的弯路以海风草、低桩三道绳和分段开口区分散步道与沙面。原有进滩土色覆面横过沥青，现局部隐藏该覆面，以贴地步道收口。地形、主公路、白线网格和环线数据没有改写。围绳与桌椅局部有实体阻挡。
- 视觉线索：第 1 话约 03:10 的海边步道、03:49–04:17 的村巷；[街巷取景对照 §15](https://note.com/petal_of_lily/n/n1b8e5de30873) 和 [海边步道对照 §8](https://note.com/petal_of_lily/n/nc7fd7c57655b)。只研究空间尺度、建材和层次。位置、房屋、步道均为本工程自制设计，未把镜头前后剪接当作官方连续路线。工程不含原作视频、背景图或提取模型。

## 复核

```bash
bash run-summer-pockets.sh --check
bash visit-mainland.sh west --check
bash visit-mainland.sh shore --check
for test in verify_mainland verify_hill_hamlets verify_shore_edge verify_p1_continuous_coast verify_school_from_port verify_pool; do
  bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --script "res://tests/$test.gd" || break
done
bash run-summer-pockets.sh --engine-args --resolution 1024x576 --rendering-method gl_compatibility --audio-driver Dummy --fixed-fps 60 --script res://tests/capture_mainland.gd -- "$PWD/mainland-captures" lane_in lane_gate beach porch
```

前两条直达测试是真实控制器落地并向前走一秒。固定机位验图只作视觉比较，不代表每个机位都能站人。旧版文档的旧图不作为本版画面。Godot 4.4.1 在无图形的首次模型导入时可能报告来自 dummy texture_storage 的空纹理提示；本包在完成导入后再做运行和图形测试。遇到启动错误请保留完整日志，不要把加载失败当成相同提示。

## 工程入口

- `scripts/village.gd` 为唯一改动的原工程源文件；原启动器、主场景、控制器、碰撞地面及旧模型均可单独比对。
- `scripts/hill_hamlets.gd`、`scripts/shore_edge.gd` 负责两片区的局部组合；`lighting/lane_details.gdshader` 负责局部石料纹理与色彩。
- `source_blender/village/` 内有三个新增 Blender 源文件。导出物在 `assets/village/`：HillHamlets、LaneDetails、C034_ShoreEdge。生成器见 `tools/build_hill_hamlets.py`、`tools/build_lane_details.py`、`tools/build_shore_edge.py`。游玩无需 Blender。
