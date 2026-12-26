> 历史记录：这里描述的是旧版房间。新校舍保留了原桌面三件模型，重新安排了整间阁楼和窗位。现版桌面中心为学校局部坐标 (9.550, 8.779, -11.490)，请参阅[校舍与屋顶](CAMPUS_REBUILD.md)。

# 学校阁楼｜桌上的三件物品

从 18 号左天窗翻入后，沿两窗之间的主通道前进，向放计分牌和倒凳的东侧看。也可直接用 23 号入口。它只是同一玩家的初始望向和焦距，不会把人换到单独的陈列室。桌面在学校局部坐标 (9.395, 8.169, -5.490)；与原木地板高差约 75 厘米。

- **左前方**：棕色磨旧软皮、卷起的书脊、成束纸页、扣带和绿色书签。
- **中间**：长木件斜搭在桌面，白布有宽窄变化、折边及近端双尾布结。长端按参考略微探出桌沿，布卷仍全部在桌面上。没有给物件另取剧情名称。
- **右边**：深棕弧盖、黄铜包边、绕过箱盖和底部的三股铁链、四把带钥匙孔的盾形挂锁。链节和锁是几何形状，而不是一张图片。

新近景用于推断物件左右、比例和方向。此前的阁楼图能看到倒凳旁另有一张空桌；旧版本只做了带倒凳的部分。因此补出相邻的课桌，未挪原来的家具、窗扇或地板。尺寸、光向和桌子在房间里的具体位置是建模取值，并非原作提供的测量。木纹、磨损和局部接触阴影由模型与材质生成，未把参考图或字幕放进游戏。没有添加人物、音乐、剧情、拾取或解锁行为。

## 复查

在项目目录运行，退出每次试玩后再进行下一项：

```sh
bash run-cape.sh --check
bash run-cape.sh 23 --check-start
bash run-cape.sh 23 --proof "$PWD/attic-check.png"
bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --script res://tests/verify_attic_table.gd -- --harbor=dormer
bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --script res://tests/verify_school_ascent.gd -- --harbor=poolside
```

[桌沿、进窗及往返](../proof/attic-table/qa/table.log)走的是正常按键和碰撞路线，包括向桌沿前进、停住、退回通道、在邻窗开合后原窗离开。[泳池往返](../proof/attic-table/qa/ascent.log)从池侧翻网上屋顶再走回操场。[桌面与普通视野](../proof/attic-table/qa/render.log)取自 Godot 4.4.1 同一玩家镜头；为避免后台窗口占用鼠标，取景测试走控制器原有的无焦点输入分支。按键和通行另测，不用截图代替。

[几何检查](../proof/attic-table/qa/geometry.log)随 `tools/build_attic_table.py` 执行。仅检查现成模型与旧阁楼之间的空隙可运行 `python3 -B tools/check_attic_table.py`，需要 NumPy；试玩不需要 Python。用无画面编辑器重新导入 GLB 时，Godot 4.4.1 可能在生成预览纹理时提示 `texture_2d_get`，与游戏运行分开记录。已附导入缓存。
