# 鸟白岛 v0.4｜从食堂到灯塔岬

[在线漫游](https://kamome.eu.cc/) · [桌面启动](../README.md) · [移动端操作和构建](../web/README.md) · [上一个版本](release-0.3.md)

这是非官方 3D 环境漫游。场景采用独立建模；没有附带原作剧情、游戏文件、动画画面或音频。建筑朝向、室内通行净距、看不见的后厨布局及地形衔接包含漫游设计，不等于原作测绘。

## 四处变化

**[まりん食堂](https://kamome.eu.cc/?start=canteen)**

从暖帘前靠近入口，两扇门会自动滑开。先走到靠窗一侧，查看格窗、灰色下墙、窗桌和中央四人桌。再走到双层柜台另一端，比较柜后陈设、挂历、厨房方扇和门旁圆扇。可以绕进厨道，再回到街面。

**[鸣濑神社](https://kamome.eu.cc/?start=shrine)**

网页的旧入口面向海，回身看主瓦顶、弧形挑檐、梁架和格扇。左右绕过狛犬和石座，从拜箱旁靠近殿门。保留石阶、鸟居和参道六盏灯，移去挡住狛犬的四盏旧灯。

**[灯塔](https://kamome.eu.cc/?start=tower)与[沙滩](https://kamome.eu.cc/?start=strand)**

网页可分别从塔下和沙口起步。顺草肩旁的窄灰路走，U 形管位于路边，防护墙仍挡住崖侧。沿独立下滩坡走到沙面，再回头看弧形上墙、斜砌下墙和近岸石群。桌面 7 号入口改为沿路起步，不再朝白矮墙。塔芯、灯室和守塔人房屋本体不是本次重建范围。

**[学校泳池](https://kamome.eu.cc/?start=poolside)与操场**

原有池边小屋增加洗手间图标、通风口和排风箱，短水槽补齐第三个龙头。操场侧补了黄色阶梯攀爬架和蓝色双拱架。洗手间只补外观，不是新增可进入的室内。保留学校主体、泳池、阁楼高度和原有通路。

## 导入与复测

使用 Godot 4.4.1 和 Bash，在项目根目录运行。仓库已包含模型，无须再运行建模工具。第一次启动需要等资源导入结束。

```sh
bash run-summer-pockets.sh --check
bash run-cape.sh 38     # 食堂门前
bash run-cape.sh 40     # 神社石阶；39 是院前
bash run-cape.sh 7      # 灯塔岔路；33 是沙口
bash run-cape.sh 16     # 泳池旁；15 是操场
```

桌面版的 `trail` 和 `ridge` 等入口重新贴合地面。用 `L` 或 `J` 切换取景，再按 `Esc` 回到步行；初始镜头会在走动时恢复常规视高和视野。部分山体、屋顶及石作改用更适合远景的网格细节等级。此调整不是对所有设备帧率的保证。

网页使用 WebGL 2 单线程导出。准备同版本 Web 模板，按照 [构建说明](../web/README.md) 使用干净的暂存区，依次核对输入指纹、导出包和地图落点：

```sh
export GODOT_BIN=godot
python3 web/source_id.py
bash web/build.sh
python3 web/verify_package.py exports/pages.zip exports/engine/export
"$GODOT_BIN" --headless --audio-driver Dummy --path "$PWD/exports/engine/stage" --fixed-fps 60 --script "$PWD/web/check_anchors.gd"
python3 -m http.server 8080 --bind 127.0.0.1 --directory exports/pages
```

在浏览器打开 [本地食堂入口](http://127.0.0.1:8080/?start=canteen)，验证地图跳转、进门与回街。落点测试只确认能站稳；不替代完整路线、手机浏览器渲染或实体机性能检查。旧版的图册和脚本可能对应改造前的地形。
