# 校门右转：一条实地缓降到民居的坡

## 画面与地面

[校内出门](../proof/pool-grade/07_gate_out.png) · [池墙转角](../proof/pool-grade/01_pool_report.png) · [转角近看](../proof/pool-grade/01b_toe.png) · [回望校门、林坡](../proof/pool-grade/02_forest_report.png) · [前排住宅](../proof/pool-grade/03_wall_and_houses.png) · [沿坡回看](../proof/pool-grade/05_long_wall.png)

[从校口望向海边](../proof/pool-grade/14.png) · [全校](../proof/pool-grade/17.png) · [第一户看回校门](../proof/pool-grade/08_first_door_return.png) · [住宅低巷](../proof/pool-grade/21.png)

校口远望和全校参考图，可用于判断泳池顶面、池网与斜切挡墙的比例。图里出门时墙面露得少，从校门向斜角走，露出的菱纹增多；池坪和操场基本平整，下面的屋顶与树丛分成几层。这里保留的是这种相对关系。动画没有给连续测绘，房屋平面、坡率和米数是项目的衔接设计，不是原作实测值。

池坪顶在操场上方约 0.15 米，台面没有随坡倾斜。**校门口的地面是基准**，以下读数是外面实际可走的地面，不是门楼或屋脊：

| 地点 | 相对校门下降 |
|---|---:|
| 门外约 1.7 米 | 0.24 米 |
| 入弯，门外约 3.6 米 | 0.72 米 |
| 右转弧中间 | 1.97 米 |
| 顺池墙直行的起点 | 3.24 米 |
| 第一户路边 / 门外 | 4.07 / 4.09 米 |
| 第一排第二户门前 | 5.03 米 |
| 第二排屋前 | 6.30–9.20 米 |
| 最低一排屋前 | 8.31–10.00 米 |

横切挡墙近端露出约 2.24 米，到另一端露出约 3.65 米，长边再逐渐加高。这个差值来自路面在降，不是抬升池面。

站在门口，眼高约 1.65 米，最近一栋屋顶约比视线低 1.53 米。沿路走到一楼前，会看到整段挡墙露在脚边以上，不靠压低镜头或暗色贴图模拟落差。

## 结构更改

- 拆除旧平板、贯穿草坡的折返路、旧沟沿、拦杆及其碰撞体；不是把路涂绿或把树挡在镜头前。小卖铺位置、店旁小路与原环岛路保留。
- 原生岛地面中穿出新坡的局部三角面已裁去，裁切区域由连续地面覆盖。校门口、转弯、路肩、住宅门外共用一张实际三角网；路肩和脚边浅排水沟没有独立碰撞层。
- 池台上沿、墙身、斜角和埋入地面的下沿闭合；接触地面的结构面与碰撞面相同。墙上菱形凸纹为几何细部，不是让角色脚底反复磕碰的台阶。上层池水、池畔翻网、设备屋、两段屋面和阁楼入口保留。
- 地图和 G 引导通过低处民居后沿池墙回大门，不再指向废路。门外走到住宅门前不代表每间屋有可进入的室内。


## 实测依据

门外主行线以及距墙脚 40 厘米的内缘线按水平弧长每 5 厘米采样，共 700 点。主行线每前进 5、10、15、19 米分别下降约 1.06、2.01、3.14、4.07 米，随后略收坡接到首户门外。过弯时内缘距离较短，比中间陡。无论哪一条都不必跨台阶。每段的数字见 `proof/pool-grade/sections.txt`。

校门外三面及靠体育馆的回墙，沿墙约每 4 厘米测一次。1,133 处分别从地表略上和略下横向验碰，2,266 次都打中实体挡墙。路面在墙体内外约 15 厘米范围的最大高差为 1.39 厘米。旧路所在的林地和出入口检查 2,447 个网格点，路面材质覆盖为零，旧道路网格和碰撞体已从导入场景中移除。

从门内开门沿坡到屋前，再经中间住宅巷回校。实走与取景使用原本角色、正常眼高、正常视场角及碰撞；14 校口望海使用入口自带镜头，17 是观景镜头，不作通行证据。

- **校门到坡下再回校**：22 号入口从学校内出门，走过住宅再折回，实走约 137.73 米，记录的 2,174 个移动帧均在地面。到第一户前约走了 21.24 米，角色脚底低了约 4.07 米；和固定标记的 4.09 米有两厘米差别，是角色停在门槛稍前的位置。
- **两处原问题**：从 20 号入口不飞行，徒步经过同一段墙脚和旧岔路原位，走了约 25.43 米；照片 01 和 02 由行走中的角色转头取得。
- **住宅**：14 户门前均可步行到达，一路约 200.33 米。另对 14 栋房屋、14 块上层门廊和 15 级下沿进行 103,372 次基础接地抽样，底面至少埋入实际地面约 17.8 厘米。
- **小卖铺到学校**：从店外经原有道路上来到校门，按 E 开门入校，全程约 319.31 米，记录的 3,759 个移动帧均在地面。M 的里程不再沿用旧版数字，按 G 的同一条三维线计算，显示约 319 米（到外侧门把手）。
- **屋顶和阁楼**：从池边铁网经过设备屋上屋面，从左窗入阁楼，再从邻窗向外看，返回校内。10 段攀爬和退回动作均完成。

## 可在本目录复核

使用 Godot 4.4.1；从项目根目录运行，脚本逐个退出后再跑下一个。步行使用原角色、物理碰撞、W、Shift 和 E；不是把相机摆到一批坐标上。

```bash
bash run-cape.sh --check
bash run-cape.sh 22 --check-start
bash run-summer-pockets.sh --engine-args --audio-driver Dummy --headless --fixed-fps 60 --script res://tests/verify_singlegrade.gd -- --harbor=gateexit
bash run-summer-pockets.sh --engine-args --audio-driver Dummy --headless --fixed-fps 60 --script res://tests/verify_seal.gd -- --harbor=campus
bash run-summer-pockets.sh --engine-args --audio-driver Dummy --headless --fixed-fps 60 --script res://tests/verify_grade_profile.gd -- --harbor=gateexit
bash run-summer-pockets.sh --engine-args --audio-driver Dummy --headless --fixed-fps 60 --script res://tests/verify_equal_stations.gd -- --harbor=gateexit
bash run-summer-pockets.sh --engine-args --audio-driver Dummy --headless --fixed-fps 60 --script res://tests/verify_homes.gd -- --harbor=pooldescent
bash run-summer-pockets.sh --engine-args --audio-driver Dummy --headless --fixed-fps 60 --script res://tests/verify_singlegrade.gd -- --harbor=schoolwalk
bash run-summer-pockets.sh --engine-args --audio-driver Dummy --headless --fixed-fps 60 --script res://tests/verify_grade_atlas.gd -- --harbor=gateexit
bash run-summer-pockets.sh --engine-args --audio-driver Dummy --headless --fixed-fps 60 --script res://tests/verify_school_ascent.gd -- --harbor=poolside
bash run-summer-pockets.sh --engine-args --audio-driver Dummy --headless --fixed-fps 60 --script res://tests/verify_gate_attic.gd -- --harbor=dormer
```

有图形界面时可从原角色视线复拍问题位置，截图保存到自己选的文件夹：

```bash
GRADE_PHOTOS="$HOME/PoolGrade-review" bash run-summer-pockets.sh --engine-args --audio-driver Dummy --resolution 1280x720 --single-window --fixed-fps 60 --script res://tests/verify_singlegrade.gd -- --harbor=pooldescent --time=day
```

构建工具以原 RightDown 目录为只读输入。要核对源网格和保护项，运行 `python3 tools/verify_campus_singlegrade.py /原版路径 "$PWD"`，并可用 `python3 tools/verify_foundations.py "$PWD"` 复核墙基与门阶，两者依赖 NumPy。项目内 `tools/pool_grade/apply.py` 是对旧构建步骤的最后一次几何替换，不能单独重跑更早的学校地形生成脚本来代替它。
