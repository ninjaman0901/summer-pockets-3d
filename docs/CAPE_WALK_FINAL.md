# 鸟白岛 · 海岬漫游｜八张图交接

这是接续 Codex 海岬工程的独立可玩版。旧的 `Summer-Pockets-3D-P1-CapeWalk` 保留。新旧场景不靠地图传送拼接，见下方的从码头往返线路。

## 怎么玩

```bash
cd ~/Downloads/Summer-Pockets-3D-P1-CapeWalk-Final
bash run-cape.sh
```

从渡轮码头出发，沿正前方石阶进村；到环岛路按 **M** 看图，找灯塔岔口。岬角沿途可走上神社，看见树间远处的灯塔；再回到沿海步道，经沙滩入口走到塔下，也能原路回港。码头右岸的草地、候船廊和小船浮桥可单独逛。

- **WASD / 鼠标** 行走与转向；**Shift** 跑步；**M** 步行导览；**H** 隐藏提示。
- **T** 切换日光、日落、星夜；**L** 切换塔外俯瞰、塔廊望海、回到原位；观景时也可按 **Esc** 返回。观景只换镜头，不移动角色，也不等于能爬上塔廊。
- **V** 整岛俯览；**F** 自由飞行或返回步行，飞行时可用 **空格 / Ctrl** 升降。

## 八张参考图对应什么

在工程目录运行 `bash run-cape.sh 1` 至 `bash run-cape.sh 8`，可直接到对应机位。同一个 3D 场景，不是八个单独的关卡。4、5 号从空泊状态开始，普通入口保留停泊渡轮；本版没有自动航班。

| 图 | 机位 | 本版采用的空间关系 | 实机截图 |
|---|---|---|---|
| 1 | 星夜沿岸弯道 | 灰水泥步道绕坡脚；一边是连续海侧护栏，一边贴高砌石挡墙 | [沿岸弯道](../proof/cape-final/01-coastal-night.png) |
| 2 | 主渡轮码头右边的小船区 | 独立蓝色浮桥、系泊小艇与挡浪墙，可以走下坡道上浮桥 | [小型停泊地](../proof/cape-final/02-fishing-pier.png) |
| 3 | 凹湾右岸向海 | 草地、路灯、人行铺面、海侧矮墙及黄色系泊柱；保留开阔水面 | [右岸草地](../proof/cape-final/03-sea-lawn.png) |
| 4 | 从右岸回望港后 | 看得到白色标志门架、候船廊以及背后的坡屋 | [门架与候船廊](../proof/cape-final/04-terminal.png) |
| 5 | 右岸左望的空泊视角 | 渡轮不遮挡水面；保留排水槽、矮墙缺口及对岸岸线。下船处另有离港护栏 | [空泊海湾](../proof/cape-final/05-empty-bay.png) |
| 6 | 神社入口 | 入口双柱之间穿过树冠看见远处的灯塔；神社不与灯塔挤在同一块平台 | [神社见塔](../proof/cape-final/06-shrine.png) |
| 7 | 沿外侧步道进灯塔岬 | 海侧护岸、贴路树林和转角露出来的塔身、附属建筑 | [岬角转弯](../proof/cape-final/07-headland.png) |
| 8 | 塔外高位日落镜头 | 同时看得到塔身、海岬沙滩、林坡和日落海面；另有塔廊向外看海的镜头 | [灯塔俯瞰](../proof/cape-final/08-lighthouse-sunset.png) |

这次依据参考图重建相对位置、可见关系和连续步行路线。机位、转折距离、海对岸形状、树和屋子用工程内的原创几何近似，不是逐像素复刻或原作测绘。第 2 图小艇造型比原图简化，第 5 图对岸建筑也较少。没有加入参考图中的人物、摩托车、剧情或原片。学校不是这轮修改对象。

## 复测

推荐本次验证用的 Godot 4.4.1；平常试玩不需要 Blender 或 Python。本机复测：普通启动通过；窗口按键 19/19；码头经神社、海滩到灯塔往返 17/17（约 1.15 公里，未出现失去地面支撑的检测帧）；登船与右岸浮桥 11/11；空泊安全 5/5；原有学校和泳池路线 10/10。

以下命令从工程目录运行。连续步行测试驱动第一人称角色行走或跑动，不用飞行或瞬移串联路段。

```bash
(
set -e
bash run-cape.sh --check
for n in 1 2 3 4 5 6 7 8; do
  bash run-cape.sh "$n" --check-start
done
for test in cape_walk harbor_walk quay_walk round_island_walk school_from_port; do
  bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 \
    --script "res://tests/verify_${test}.gd"
done
bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 \
  --script res://tests/verify_vacant.gd -- --vacant
bash run-summer-pockets.sh --engine-args --audio-driver Dummy --resolution 960x540 \
  --fixed-fps 60 --script res://tests/verify_cape_controls.gd
)
```

最后一项要在可用的桌面图形环境运行。如果要重拍某张图，例如第 8 张：

```bash
bash run-cape.sh 8 --proof "$PWD/lighthouse-proof.png"
```

截图在实际 Godot 场景里生成。验证范围是列出的路线、起点与按键，不代表岛上任意位置都经过碰撞排查，也不作为帧率测试。
