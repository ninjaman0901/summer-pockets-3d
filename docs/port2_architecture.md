# A01 港口 V2 · 建模交接

- `assets/landmarks/port.glb` 替换旧窄码头和小艇；源文件 `source_blender/port.blend`，生成器 `tools/build_port2.py`（依赖同目录的基础建模函数 `build_landmarks.py`，不运行旧工程生成器）。
- 场景坐标原点 `(18,2,67)`，混凝土伸出段主体顶面 Y2，宽约 8.7 m，范围 Z71.8–95。临水边按需加低石檐、栏杆与碰撞，仅东侧真登船口留开口。船身包络约 X23.1–27.9、Z81.7–95.15，红色船腹下部最低约 Y−0.76，避免与岸体重合。
- 登船开口的 Z 为 85.36–88.34，坡桥自 X22.28 至 X24.10，连续由 Y2 下到有碰撞的 Y1.63 水平甲板。门架顶部护栏不进入走路净空。渡船为静态；船上上层不可登，主台阶在地形工程内另做。
- 原版与动画画面直接支持白色船楼、红色下船身、双柱钢结构、浅混凝土和长薄雨棚。对照《REFLECTION BLUE》实际对白画面亦可见相同船与码头背景：[游戏内画面转载](https://truth.bahamut.com.tw/s01/202304/166dec548f9d27989276d82cc96c3593.JPG)，[注明版本的巡礼帖](https://home.gamer.com.tw/artwork.php?sn=5704047)，[动画第 1 话抵港帧转载](https://summer-pockets.main.jp/wp-content/uploads/2025/04/a003.jpg)。这些图不在交付美术资产内。具体长距离走路路线、侧登船坡度、整体尺度与中央山阶是针对 3D 实玩创作，不声称有原作全景平面图。
- 可见网格 36 组、物理代理 58 组、可见合计 12,392 个三角形。每个代理会在正常 Godot 导入时转换为不可见静态碰撞。三张 `proof/port2_*.png` 是 Blender 资产审阅图，和 Godot 实际试玩截图区分。

```sh
# 在项目根目录；仅跑 Blender 核对相机，不会覆盖 GLB
blender -b --python-exit-code 2 -t 3 -P tools/build_port2.py -- --preview-only
# 按需重建此港口资产（不会触碰其他地标）
blender -b --python-exit-code 2 -t 3 -P tools/build_port2.py --
# 含场景无关的资产加载 / 实体碰撞走查
godot --headless --path . --editor --import
godot --headless --path . --script res://tests/test_landmarks_import.gd
godot --headless --fixed-fps 60 --path . --script res://tests/verify_port2_model.gd
```
