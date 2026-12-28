#!/usr/bin/env bash
# One production scene. The reference keys select a real spawn + initial lens.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
launch="$here/run-summer-pockets.sh"
usage() {
  cat <<'GUIDE'
鸟白岛 · 海岬漫游  |  bash run-cape.sh [编号或地点] [day|sunset|night]
  不带参数        正常从码头出发                  T 切换日光、日落与星夜
  1 coastal       岸边弯道 · 星夜                2 boats     小艇浮桥
  3 inlet         右岸朝海                       4 return    空泊回望候船廊与门架
  5 across        渡轮离港后的海湾               6 shrine    神社入口
  7 light         岬角拐弯处                     8 lookout   塔外俯瞰 · 日落
  9 lane          山腰村道 · 由岬口向海坡          10 water    水面回望 · J 切换，Esc 回岸
  11 shopwalk    顺堤右行 · 下路到小卖铺     12 shop     小卖铺正面与屋隙
  13 schoolwalk 从北岸上学路出发（G 引路，校门按 E） 14 schoolgate 校口望海
  15 campus   操场朝木楼    16 poolside 池边铁网（靠近按 E，G 开关路线提示）
  17 campusview  高处看全校（Esc 回操场）
  18 dormer   灰瓦上靠左天窗   19 attic 阁楼邻窗，E 推开
  20 pooldescent  校门外右手坡，沿泳池挡墙下行    21 lowerlane  短坡下的住宅巷
  22 gateexit   校内朝外，E 开门；出校右转沿泳池下坡到住宅
  23 table      学校阁楼 · 桌上三件物品（转身或走动后恢复普通视角）
  24 loft       阁楼 · 全景   25 gymroof 体育馆蓝屋顶 · 往连廊
  26 seawall   西湾海堤 · 面朝外岬，沿海走可绕回原地
  27 crate     阁楼 · 邻窗前的木箱             28 steps   下村民宅 · 两段台阶
  29 bayfork   草岬岔口 · 上坡进村，沿岸走低路   30 seawallview 海上侧望海堤，Esc 回岸
  31 marinaview 小艇泊位 · 反馈同机位，Esc 回草地     32 coppice 林下岔口 · 往西堤
  33 strand     灯塔沙口 · 回看原缓坡         34 westwood 西堤尽头回望林坡
  35 hideout    伙伴秘密基地 · 林间小路入口   36 hideoutin 秘密基地室内 · 乒乓桌与榻榻米
  37 kato       加藤家正门 · 冠木门石垣与仓库 38 canteen  まりん食堂 · 暖帘与门前机车
  39 naruseshrine 鸣濑神社 · 石鸟居狛犬与唐破风拝殿 40 shrinesteps 鸣濑神社石阶入口
  海堤小卖铺：seaboard（水侧看堤，Esc 回岸）、split（高坡）、lower（低路）、shoproad（藤墙路口）、reverse（回看二楼）、flag、eaves
  东南村道：rooftops、bay、mirror、alley、junction、straight
  海坡步道：slope、uphill、roof、descent、green、bend、quay
  固定视角：water 水面 / pan 坡弯俯看 / low 贴地
  另有：arrival、gate、cove、park、tower（塔下）、gallery（塔廊）。
  L 塔外 → 塔廊 → 原位；Esc 结束观景；WASD 行走，F 飞行，V 全岛，M 地图，H 隐藏提示。
  --check 检查项目；编号后可加 --check-start 检查落脚点，或 --proof /完整路径.png 生成实机截图。
GUIDE
}
point="${1:-arrival}"
if (($#)); then shift; fi
sky=day
extra=()
case "$point" in
  --check) exec bash "$launch" --check ;;
  --help|-h|help) usage; exit 0 ;;
  1|coastal) key=coastal; sky=night ;;
  2|boats) key=boats ;;
  3|inlet) key=inlet ;;
  4|return) key=return; extra+=(--vacant) ;;
  5|across|vacant) key=across; extra+=(--vacant) ;;
  6|shrine) key=shrine ;;
  7|light) key=light ;;
  8|lookout) key=tower; sky=sunset; extra+=(--lookout) ;;
  9|lane) key=lane ;;
  10|water) key=water ;;
  11|shopwalk) key=shopwalk ;;
  12|shop) key=shop ;;
  13|schoolwalk) key=schoolwalk ;;
  14|schoolgate) key=schoolgate ;;
  15|campus) key=campus ;;
  16|poolside) key=poolside ;;
  17|campusview) key=campusview ;;
  18|dormer) key=dormer ;;
  19|attic) key=attic ;;
  20|pooldescent) key=pooldescent ;;
  21|lowerlane) key=lowerlane ;;
  22|gateexit) key=gateexit ;;
  23|table) key=table ;;
  24|loft) key=loft ;;
  25|gymroof) key=gymroof ;;
  26|seawall) key=seawall ;;
  27|crate) key=crate ;;
  28|steps) key=steps ;;
  29|bayfork) key=bayfork ;;
  30|seawallview) key=seawallview ;;
  31|marinaview) key=marinaview ;;
  32|coppice) key=coppice ;;
  33|strand) key=strand ;;
  34|westwood) key=westwood ;;
  35|hideout) key=hideout ;;
  36|hideoutin) key=hideoutin ;;
  37|kato) key=kato ;;
  38|canteen) key=canteen ;;
  39|naruseshrine) key=naruseshrine ;;
  40|shrinesteps) key=shrinesteps ;;
  seaboard|split|lower|shoproad|reverse|flag|eaves) key="$point" ;;
  rooftops|bay|mirror|alley|junction|straight|slope|uphill|roof|descent|green|bend|quay|pan|low) key="$point" ;;
  gallery) key=tower; extra+=(--gallery) ;;
  arrival|gate|cove|park|tower) key="$point" ;;
  *) usage >&2; exit 2 ;;
esac
case "${1:-}" in
  day|sunset|night) sky="$1"; shift ;;
esac
args=("--harbor=$key" "--time=$sky" "${extra[@]}")
if [[ "${1:-}" == --check-start && $# == 1 ]]; then
  exec bash "$launch" --engine-args --headless --fixed-fps 60 --script res://tests/verify_cape_start.gd -- "${args[@]}"
elif [[ "${1:-}" == --proof && $# == 2 && "$2" == /*.png ]]; then
  exec bash "$launch" --engine-args --audio-driver Dummy --resolution 1280x720 --disable-render-loop --fixed-fps 60 --single-window --script res://tests/verify_cape_start.gd -- "${args[@]}" "--proof=$2"
elif (($#)); then
  usage >&2; exit 2
fi
exec bash "$launch" -- "${args[@]}"
