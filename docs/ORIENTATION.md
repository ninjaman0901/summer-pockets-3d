# 小卖铺街角：朝向修正

上一版小卖铺的门并不朝路，门的正向几乎撞在藤墙屋的门上：相距 7.13 米，两者水平朝向只差 4.41°。木廊虽能单独取景，但偏离店门法线 97°，不是入口真正的反打面。

用本机第 3 集晚些时候 16:13–17 的镜头反向核对：玻璃窗外有一块前坪，另一边是低灰墙和黑竖栏；藤屋木门在侧翼，旗檐在左上折止，右方留天。木廊是路上另一栋建筑，不要将它、藤门、围栏当成同一处，也不能为了一个镜头把它们排成正对门。

修正以主路为固定基准，从低路沿原方向走，绕过矮栏端头转入前坪。店门、檐架、胶囊机和相邻白屋作为整体斜转，冰柜标签转回来路方向。藤门和店门错开，玻璃正向先遇坪边短栏；木廊移到路另一边靠来路的一侧，木廊和店门各自朝街但错位。上山支路、海堤、原港口、原村和外部地图没有按参照挪动。角度与米数是此 3D 布置的取值，不是原作量出来的数字。

## 怎样核对

- `bash run-cape.sh 11` 从原堤起步；`bash run-cape.sh 12` 直接到店前。**H** 隐藏操作栏。旧坡、红棚岔口、支路接法未移动。
- [实体俯视](../proof/shop/orientation-overhead.jpg) · [修正前后平面](../proof/shop/orientation-plan.png)
- 这五张图由同一角色行走后拍摄，正常视场 65°，其中第 2、3 张脚点完全一样，转头未换场：
  [低路进场](../proof/shop/orientation-walk/01_approach.png) · [看玻璃](../proof/shop/orientation-walk/02_actual_glass.png) · [同脚位转身](../proof/shop/orientation-walk/03_turn_out_same_feet.png) · [侧身看藤门](../proof/shop/orientation-walk/04_ivy_side.png) · [过街看木廊](../proof/shop/orientation-walk/05_offset_balcony.png)。
- 独立输入实走从堤岸至前坪，绕过矮栏、进屋间窄缝、回到街对面，共 114.42 米，未悬空或飞行。走拍验证 21/21。自动校验不能代替真人试玩。另把路延至旧支坡并返回海堤，22/22、244.80 米，实际物理射线确认店门正向命中黑栏下的矮墙。实机机位及地图 10/10。

## 仍不同的地方

这次针对朝向和相互位置。店檐可看见真正边缘，藤墙不再正对店门；第 6 个机位仍会见到坡面，旗与栏的取景不等同于动画。第 4 张木廊左边有树遮挡，第 3 张天际与路幅也未作逐帧还原。店内、角色和剧情不在本版范围。

## 重建

在工程副本根目录运行；只生成新布局地表及模型。走廊、海堤和高支路保持已安装旧版的原始资源。

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B tools/build_shop_route.py "$HOME/Downloads/Summer-Pockets-3D-P1-VillageArt-Final" --orientation-ground-only
python3 -B tools/build_little_shop.py
```

图中的屋体平面由位置与角度常量 `tools/shop_orientation.py` 及对应建筑模型计算。上方旧区未知路线并未改成任何已知地点。
