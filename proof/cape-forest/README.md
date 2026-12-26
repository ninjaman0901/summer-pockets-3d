# 海岬、港口和林路 · 同机位复查

**先看反馈里的泊位**：[原来](views/port-before.png) / [现在](views/port-after.png)。前景仍是原浮桥、小艇和蓝门架。背后的 17 段墙帽按高低两排单独收边，移开了穿出墙体的树、草坡和艇旁的旧散石。要在游戏里自己走过去，运行 `bash run-cape.sh 31`，按 **Esc** 回到岸上。

**灯塔没有被环岛路包住。** [海上看前版](views/shore-before.png) / [海上看本版](views/shore-after.png)。原本弯栏、沙坡和塔屋边的矮墙还在；撤掉后来加的长栏、连续硬路和碰撞。环岛步行在岬角往内侧穿过林地，最后约 25.7 米是依照地势补的连接，并非原作标定的线路。[去林下](views/32.png) / [从西堤走回来](views/34.png)。

[候船廊花槽近景](views/walkgarden.png)：移到长凳一侧，给沿墙散步的人让出空间。

## 固定视点

两版均为游戏直接渲染。下图不是参考原图，也不是一镜到底的实走录像。每一对都复用了同一世界坐标、注视点和垂直视角。坐标见 [机位表](qa/cameras.txt)，原始输入见 [poses.json](views/poses.json)。

|位置|改前|改后|可以对照的地方|
|---|---|---|---|
|小艇泊位|[前](views/port-before.png)|[后](views/port-after.png)|白色旧挡墙后面的漏土、散石和高低交界|
|海岬远景|[前](views/shore-before.png)|[后](views/shore-after.png)|塔脚原岸线和沙石|
|灯塔坡口|[前](views/from-before.png)|[后](views/from-after.png)|白栏止于转角，沙地与旧矮墙接回原坡|
|鸟居回望|[前](views/shrine-before.png)|[后](views/shrine-after.png)|隔着林冠能看到塔身|
|灯塔后山|[前](views/ridge-before.png)|[后](views/ridge-after.png)|天气、地形相同，林下不再是一团实心树球|
|去灯塔的林道|[前](views/wood-before.png)|[后](views/wood-after.png)|树冠层次、分枝、树根和道路净空|
|村口上坡|[前](views/island-before.png)|[后](views/island-after.png)|路面正中的树干|
|渔道入口|[前](views/jetty-before.png)|[后](views/jetty-after.png)|近景遮住整个路口的树干和枝叶|
|渔道石台|[前](views/shell-before.png)|[后](views/shell-after.png)|旧灌丛和莎草、铺装边缘露绿线|
|白鸟居巷|[前](views/hedgeB-before.png)|[后](views/hedgeB-after.png)|花池转角和行走宽度|
|小卖铺旁盲坡|[前](views/ramp-before.png)|[后](views/ramp-after.png)|上方原来的尽头护栏没有拆|
|浅蓝住宅|[前](views/blue-before.png)|[后](views/blue-after.png)|草地原先挡到二楼窗|
|屋间电杆|[前](views/tile-before.png)|[后](views/tile-after.png)|地形尖峰遮住了半条巷子|
|屋间近看|[前](views/pass-before.png)|[后](views/pass-after.png)|实际留出的纵深，不靠挪房子|
|瓦房背角|[前](views/rearhome-before.png)|[后](views/rearhome-after.png)|坡脚和房屋地台的收口|
|旧港南巷|[前](views/southlane-before.png)|[后](views/southlane-after.png)|左边挤进混凝土路面的草皮尖角|
|海岬弯道|[前](views/cutside-before.png)|[后](views/cutside-after.png)|白栏旁露草和交叉过来的旧长堤|
|候船廊口|[前](views/portico-before.png)|[后](views/portico-after.png)|花槽连盆退回长凳旁，没挪长凳和港边矮墙|

**不同高度看同一面墙**：[从浮桥回头](views/boat.png)、[墙根](views/toe.png)、[贴水面](views/under.png)、[连接转角](views/lower.png)、[高低相交](views/cross.png)、[俯视泊位](views/over.png)。另有 [沙口](views/sand.png)、[塔前](views/light.png)、[林地](views/woods.png) 和 [石台接缝](views/coastshell.png)。

## 角色实走

采用正式游戏的角色控制与碰撞，不用相机轨迹代替行走。每个独立测试从自己的入口开始，不将多组里程相加冒充地图大小。顺逆两次路程差约 1.6 米，来自转弯和到点判定。

|路线|结果|日志|
|---|---|---|
|码头出发，正向一圈|3,185.87 米，35,622 步进，最长离地 0 帧|[19/19](qa/perimeter-front.log) · [轨迹](qa/forward.csv)|
|同起点反向一圈|3,187.46 米，35,654 步进，最长离地 0 帧|[19/19](qa/perimeter-back.log) · [轨迹](qa/reverse.csv)|
|旧路网双向|18 条，分段实走 6,479.05 米，零飞行、零离地|[37/37](qa/lane_network.log)|
|从码头连续行走|42 段，2,764.97 米，未离地|[54/54](qa/p1_continuous_coast.log)|
|灯塔、沙坡、神社往返|1,151.37 米，未失去地面支撑|[17/17](qa/cape_walk.log)|
|码头、蓝门架、浮桥、小艇|停船 268.64 米，空泊 231.16 米|[停船](qa/harbor_walk.log) · [空泊](qa/harbor_walk-vacant.log)|
|穿过两块旧地形尖峰的位置|从港口出发往返 173.41 米，保留电杆和房屋|[5/5](qa/port_gardens.log)|
|渔道石台|31,104 个表面取样，2,240 个胶囊位置|[8/8](qa/fishing_track.log)|
|校门到首屋|落差 4.088 米，沿泳池方向往返 137.73 米|[坡度](qa/singlegrade-gateexit.log) · [墙和坡脚](qa/seal-campus.log)|
|其他|[沿海接口](qa/coast_links.log)、[栏杆](qa/seawall_contacts.log)、[小卖铺](qa/shop_walk-shopwalk.log)、[鸟居巷](qa/lane_fork-alley.log)、[阁楼窗](qa/gate_attic-dormer.log)、[桌边](qa/attic_table-dormer.log)|[逐项结果](qa/runs.txt) · [六个入口](qa/entrances.log)|

## 三种不同的“碰到”

1. **看得见的几何**：在新旧一致的 41 组路线、72,450 个位置，用高精度树叶、枝干、草丛、近路石块等实际三角面检查小腿至眼高。命中从 249 个位置降到 0，原先有 74 个在中线。是取样点数量，不是 249 棵树。扩大到 55 组、97,374 个位置，选中模型组仍是零命中。整张透明叶片卡也按实心计算。[同轨复查](qa/matched-paths.log) · [前版命中](qa/matched-before.log) · [本版扩查](qa/forest-triangles.log)。
2. **实体碰撞**：4,211 株新树检查根部均落地；17 段泊位背衬共 935 条实景射线，未漏掉墙面。中线和两侧的角色胶囊没有撞到树干或这次新做的墙。**不代表沿途所有障碍都被清空**。左右探到的门柱、栈桥栏杆和学校侧墙保留；中线的 3 条固定接触位于小卖铺盲坡终点的同一根栏杆，不是穿行通道。[实景检查](qa/forest-runtime.log) · [实体接触说明](qa/solid-contacts.txt) · [接触位置](qa/solid-contacts.csv)。
3. **表面穿插**：9 段新铺面检查 3,291 个断面、6,582 处边界；检查 90,669 个堤面、泊位背衬和坡口三角面，未发现大于 1 毫米的底层地面穿出。另查 21 条原有路面，只在四条旧路面上补 131 个折点。最后 435,453 个原路面三角面也没有大于 1 毫米的露土。这个检查不把墙基埋进土里当故障，也不把非道路的水面、台阶侧立面混进去。[几何检验记录](qa/geometry-and-grade.log)。

复测方法和画面依据见 [制作说明](../../docs/CAPE_FOREST.md)。[前两版完整性](qa/originals.log) · [本版文件清单](qa/release.sha256)。在项目根目录运行 `sha256sum --quiet -c proof/cape-forest/qa/release.sha256` 可核对本版，不包含 Godot 自动缓存和校验表本身。
