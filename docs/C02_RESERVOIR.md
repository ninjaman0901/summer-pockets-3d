# C02｜水库堤顶与湿岸

这个地标接入现有的 `ReservoirWalk`，不是另一个独立样板间。站在步道约 (−247, −81) 处，面向 −Z，沿两列矮石桩之间的浅色岔道经过「ため池」指示牌，即可走到堤顶。左转是红手轮和进水闸，右转经过救生圈可进入木亭。望向对岸能看到弯曲的林岸和零散石滩。没有新增剧情、开闸互动或传送点。

- 沿用 `assets/village/places.json` 的 C02_Dam 锚点 (−247, 6.65, −98)，偏航 0°。堤顶长 33 m，通行参考线 Z=−102，左右试走 X=−261 至 −233。地面仍由原有地形碰撞负责，步道和堤顶薄面不叠加一层碰撞；轮闸、护栏、路桩、告示、亭柱和长椅各有阻挡体。
- `assets/village/C02_Dam.glb` 由 `tools/build_c02_dam.py` 生成，源模型为 `source_blender/village/C02_Dam.blend`。石岸、鸢尾、芦苇在最终地面三角面上定位。东侧护坡因原岸较缓而逐渐伸长至水下。标牌文字转成几何，未打包字体；重做时若没有 Noto Sans CJK 或思源黑体则退回波纹标识。
- `tools/reservoir_surface.py` 供地形烘焙调用。旧水面是固定椭圆，实际岸线却有凹湾，西侧低鞍还连着洼地。新版本先在该处做低矮草堤，再以同一份地形三角网、同一条对角线，从池心取连通片并延伸到岸下。水位保持 Y=5.50 m。不是整片水域抬高，也没有重画海岸。
- 参考[直岛水库实景与背景比较](https://summer-pockets.main.jp/2026/05/27/naoshima0004/)中的林地环抱、近岸草丛和斜岸入水。手轮、凉亭、坡度、路径是本项目原创取舍，非原作的精确测绘；没有移植原作模型、图片或材质。

## 复验

在项目根目录运行。已随包附带模型，不必重建。若修改过地形，先更新 `assets/village/ground.glb`，再重新生成 C02，避免岸草离地。

```sh
# 可选重建。使用 Blender 4.3.2。
blender -b --factory-startup -t 2 --python-exit-code 1 -P tools/build_c02_dam.py
# Godot 4.4.1，第一次加载先导入。
godot --headless --path . --import
godot --headless --path . --script res://tests/verify_reservoir_rim.gd
# 需要图形显示。取景来自实际主场景，固定相机，不是手动通行记录。
godot --path . --resolution 1280x720 --script res://tests/capture_c02.gd -- "$PWD/proof/c02" walk entry crest waterworks shelter east bank west reservoir
```

边界测试使用导入后实际地形的碰撞射线。样本间距不大于 0.25 m；边界若开口、悬空或余量低于 0.035 m，返回非零。地形 03cd510b 上，Pond0 为 185 段边 / 1,869 个样本，最小埋边 0.0552 m；Pond1、Pond2 分别为 432、454 个样本，无失败。该测试不代替玩家走跑、飞行降落或真机性能检查。

