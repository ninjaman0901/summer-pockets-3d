# P1 · 走出街道

在解压后的新目录运行 `bash run-summer-pockets.sh`；第一次会导入模型，请等窗口打开。**M** 打开或收起[导览图](../proof/offroad/map.png)，橙色箭头代表你，六个金色编号是新的漫游点。这里只做步行观景，未加入故事、人物、游泳、商店或室内玩法。

- **1 临海草岬**　从[下船处](../proof/offroad/arrival.png)沿石阶上岸，到沿海道路转弯处，顺着青草间的踏石走到[松树和石凳](../proof/offroad/return.png)，回头看清[港湾](../proof/offroad/outlook.png)。草岬是按海边氛围创作的独立落脚点，未确认与任何特定原作场景一一对应。
- **2 学校泳池**　沿镇公所方向进村，在[校园入口](../proof/offroad/entrance.png)往操场边走。四条泳道、[池畔遮阳棚](../proof/offroad/poolside.png)、围墙和长椅都有实际尺度。可绕池一周，从校门返回。
- **3 蓄水池堤顶**　从村后沿湖步道走到开阔处，朝[堤顶](../proof/offroad/entry.png)上坡，经过[水闸和护岸](../proof/offroad/waterworks.png)。水库与海、学校泳池分离。
- **4 海之家**　沿南面的沙滩走近[条纹遮篷](../proof/offroad/porch.png)，从[刨冰摊](../proof/offroad/ice.png)一侧穿过木廊。房子可走外廊，不开放室内。
- **5 南滩小堤**　从海之家沿沙地走到[蓝栏杆小堤](../proof/offroad/shoreline.png)，走到尽头看海，再原路折返。
- **6 田间小径**　从田舍道拐入[浅色土路](../proof/offroad/farm_gate.png)，沿[草坡和低灌木间的小径](../proof/offroad/farm_close.png)走，横向可穿过草地，向前可从屋间通往林道。这里是普通的乡间空地。

## 范围与验证

这份工程接续同一座大岛的 P1 源码，保留原有环路与灯塔支路，未使用旧的短环线原型。未完成的两处预留地没有在导览图标注。图集中有原始出生镜头、场景定点机位与分区验收图，不是照片或美术概念图。部分小路急弯外缘可见很小的路面标线交叠；自由飞行落在封闭护岸外侧或闸口上方可能看到石坡与碰撞高度不完全一致，建议从堤顶正常步行。

首次启动完成后，在工程目录下使用 Godot 4.4.1 复核；如本机使用独立二进制，将下方 godot 替换为它的路径。

```bash
godot --headless --path . --fixed-fps 60 --script res://tests/verify_p1_continuous_coast.gd
godot --headless --path . --fixed-fps 60 --script res://tests/verify_school_from_port.gd
godot --path . --resolution 1280x720 --script res://tests/capture_offroad.gd -- "$PWD/captures" arrival porch shoreline
```

[低地路网与背景参考](LANDSCAPE.md) · [学校](VILLAGE.md) · [临海草岬](C01_HEADLAND.md) · [水库](C02_RESERVOIR.md)。南滩取材方向还参考了[女木岛当地海水浴场及海之家](https://www.onigasima.jp/play)和[香川县海滩活动记录](https://ameblo.jp/kagawa-ikeda/entry-12867049740.html)。仅借鉴建筑、遮阳、沙滩与小堤的空间关系；现场照片和游戏画面不作为工程素材。
