"""Lay out review panels from unedited Godot captures. No source animation is bundled."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
from PySide6.QtGui import QColor,QGuiApplication,QPainter,QFont,QFontMetrics,QImage,QPdfWriter,QPageSize
from PySide6.QtCore import Qt,QSizeF,QMarginsF,QRectF,QPointF
B=Path(__file__).resolve().parents[1]/'proof/natural-walk'
book=[
 ('港口与后山','从码头上来，先看两山之间',
  '保留开场的港口石阶。降低山顶，原来切断两座山的直路留成两条分别有去处的支巷。',
  [('before/headup','B 版实机 · 港口上望'),('mat-B/headup','本次实机 · 屋顶后露出低山肩'),('before/bench','原来 · 光滑的截面和孤立岩块'),('mat-B/bench','现在 · 沿连续山脊往坡下走')],
  [('高度和面积','最高点从 76.5 米降到 59.9 米，海拔 25 米以上的占地从 4,303 增至 5,096 平方米。'),('新走法','原有 61.76 米的直切段取消。经田边和校下村绕行 249.15 米，多走约 187 米。'),('对照条件','沿用相同平面坐标、方向和视角，人眼随新地面升降。山腰预留宅地，未搬加藤家。')],
  'ridgeview   /   ridgewest'),
 ('坡面与土径','把路面接回山坡',
  '这两组只比较材质。机位、眼高、视角和地形都不变，能直接看出草坡上的竖纹和路边过渡。',
  [('after/shoulder','调整前 · 陡坡上的颜色被拉长'),('mat-B/shoulder','调整后 · 草地纹理随坡向转折'),('after/country','调整前 · 田边有成排斜纹'),('mat-B/country','调整后 · 山脚草色与林下衔接')],
  [('近看','山坡改为从不同方向取样。草地和踩实土路共用底色，路肩不再另盖一层砖面。'),('远看','保留大块层次，限制近处颗粒在远处的跳动。没有靠加石块、树墙或更多台阶遮缝。'),('验证','9 个视点同机位对照，112 份既有模型与数据的校验值未变。未测实体手机帧率。')],
  'ridgepass   /   ridgebench'),
 ('港口至加藤家','经过侧巷，不穿过鸟居',
  '参考第 1 集，先经过沿海白栏杆和港后民居。鸟居通往旁边小巷，主路贴着建筑继续往上。',
  [('walkbook/alley','港口上坡 · 沿着民居分层上行'),('walkbook/torii','朝支巷内看 · 鸟居不在去加藤家的主路上'),('walkbook/homehill','上行 · 经过石基、墙面与边沟'),('walkbook/bend','最后的转角 · 由窄巷接到宅前')],
  [('主路','从下船点一直走到加藤家原址再返回，步行 877.37 米、跑步 877.61 米，途中没有重置位置。'),('支巷','17 对支路分组往返约 2,093 米。鸟居、住宅和坡道有动画局部依据，巷与巷之间是岛内补接。'),('住宅','院门进入起居室再返回、院门经侧院到土藏再返回，分别实走。没有用室内出生点替代。')],
  'portalleys   /   sidealley   /   homehill   /   oldhouse'),
 ('学校与蓄水池','学校后面，留出一整片山林',
  '校内泳池和校外蓄水池是两处不同的水面。只移动校外蓄水池，校门、泳池和村口坡道保留。',
  [('water-final/gate','校门下方 · 右转下坡仍能看见村子'),('water-final/school_corner','校后 · 林地顺坡包住校舍'),('water-final/across','从水面对岸回望 · 山坡隔开校舍'),('water-final/weir','堤岸 · 两岸都能接回原步道')],
  [('位置','水库在本岛坐标中东移 46 米、北移 8 米。这里是空间调整，不是动画给出的距离。'),('间隔','校后边界到水边约 34.97 米，东侧边约 31.44 米。按包住校园的外框保守计，最近约 27.89 米。'),('通行','新地形最高约 32.53 米，新增 252 处树木。堤路与两端的往返合计 803 米，未离地。')],
  'gateexit   /   schoolwood   /   reservoir'),
 ('旧轨与洞湾','沿着旧轨走，也能离开路面',
  '岔轨、止冲挡、营地和洞口仍是原来的顺序。林下改出可走的缓坡，不只是把轨道旁的树挪远。',
  [('world-final/fork','旧轨岔道 · 入林前确认方向'),('mat-B/woodland','轨旁缓地 · 可以横向走入林间'),('world-final/bow','洞湾 · 登船后朝船首看'),('site-now/cabin','船长室 · 由甲板继续进入')],
  [('空间','林地新增 4 条侧向走法，重点整理的林下区域合计约 1,097 平方米，不含整片山体。'),('通行','穿林、洞窟、登船和进舱往返，步行约 759 米、跑步约 755 米。两组都未出现腾空帧。'),('依据','第 5、6 集可见旧轨、林地、洞窟和船。林地边界与坡度是为了能游玩而补接，并非原图测绘。')],
  'railfork   /   railmeadow   /   piratecabin'),
 ('绕岛与灯塔','沿海绕一圈，不必处处筑堤',
  '内村环路和外海周线不是一条路。保留有实际去处的海堤，重复路段改用已经存在的岸边小径。',
  [('walkbook/heritage','既有海堤 · 在临水路段保留三道横栏'),('walkbook/spur_60','港后借道 · 沿坡脚接到旧径'),('walkbook/coppice','岬边林下 · 保留土径和树影'),('walkbook/beach','灯塔附近 · 沿缓坡下到沙滩')],
  [('取舍','撤去 225.62 米重复堤面，改走 207.79 米既有小径。其余没有依据的切角未直接落地。'),('环线','内村环线约 1.17 公里；外海 14 段连成一圈，双向各走约 3.17 公里。灯塔仍是独立岔路。'),('灯塔','从塔下沿旋梯登顶再下行，往返约 36.75 米。没有把海堤和护栏延伸到塔脚。')],
  'seawallview   /   tidelink   /   coppice   /   strand'),
 ('建筑与基脚','先从门前走，再绕到屋后',
  '建筑正面能看到门，不一定走得进去。把地面支持、进出路线和外墙朝向拆开核查。',
  [('world-final/shop','小卖铺 · 右侧铺面横向，邻屋略斜'),('berm-view/shed_step','加藤家 · 土藏门外新增过渡踏步'),('corners/hut_berm','修复前 · 绕到秘密基地背面会落到壳下'),('berm-view/hut_berm','修复后 · 同一平面位置落在真实草坡上')],
  [('邻屋','小卖铺保持水平，邻屋偏转 9 度。修正屋檐交叠，保留约 1.15 米墙间距，不把两栋粘在一起。'),('接地','秘密基地背面补上可承重的坡面，828 处接地检测无漏点。真实落脚高度变化，两图眼高随地面。'),('门前','116 处台阶、门前与田埂往返，以及 15 组重点场所进出通过。装饰性门面未改造成可入户。')],
  'shopdoor   /   oldhouse   /   hideout'),
 ('核查范围','哪些已经走过，哪些仍是推定',
  '全部图片取自这份工程的桌面实机。画面参照用户提供的动画；位置关系、距离和坡度另行标注。',
  [('world-final/shrine','岬角神社 · 沿石阶穿过鸟居'),('world-final/cape','灯塔 · 从附屋一侧接入旋梯'),('walkbook/music','学校 · 步行上二楼进音乐室后原路返回'),('world-final/kato','加藤家 · 门内看向街巷')],
  [('路段','79 项路段沿实际线路做 32,450 次胶囊检测；这不是 79 次独立通关。外环另做双向实走，各约 3.17 公里。'),('点位','30 区共 350 项：285 个建筑、附属或分层结构，65 个地标。26 项另列复核，不代表全岛均有动画定位。'),('未改','加藤家仍在原址。玄关、实心侧翼和整屋比例没有重做。未更新线上版本，也没有发布到仓库。')],
  'shrinesteps   /   towerfoot   /   schoolmusic   /   gateinside')]
app=QGuiApplication([])
pdf=QPdfWriter(str(B/'鸟白岛实机核查.pdf'))
pdf.setTitle('鸟白岛 · 自然步行与建筑位置实机核查')
pdf.setCreator('鸟白岛｜本地桌面版')
pdf.setResolution(72)
pdf.setPageSize(QPageSize(QSizeF(940,1032),QPageSize.Unit.Point,'Walk review',QPageSize.SizeMatchPolicy.ExactMatch))
pdf.setPageMargins(QMarginsF(0,0,0,0))
p=QPainter(pdf);p.setRenderHint(QPainter.RenderHint.Antialiasing);p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
p.scale(pdf.width()/940.,pdf.height()/1032.)
ink='#163e3d'; sea='#197667'; muted='#435c5b'; sub='#587574'
def line(x,y,text,size=16,col=ink,bold=False,mw=840):
    font=QFont('Source Han Sans CN');font.setWeight(QFont.Weight.Bold if bold else QFont.Weight.Normal)
    while size>=12:
        font.setPixelSize(size)
        if QFontMetrics(font).horizontalAdvance(text)<=mw: break
        size-=1
    if QFontMetrics(font).horizontalAdvance(text)>mw:print('CHECK',text)
    p.setFont(font);p.setPen(QColor(col));p.drawText(QPointF(x,y),text)
def bar(x,y,w,h,color):p.fillRect(QRectF(x,y,w,h),QColor(color))
for i,(zone,title,subtitle,pics,notes,cmd) in enumerate(book):
    if i:pdf.newPage()
    bar(0,0,940,1032,'#faf9f3')
    bar(0,0,940,7,sea)
    line(44,49,'鸟白岛    /    自然步行版      •      '+zone,17,sea,True)
    line(802,48,f'0{i+1}   /   0{len(book)}',17,sub,True)
    line(42,107,title,36,ink,True);line(44,147,subtitle,17,muted)
    for j,(fname,caption) in enumerate(pics):
        x=44+(j%2)*436;y=174+(j//2)*282
        photo=QImage(str(B/(fname+'.png')))
        if photo.isNull():raise ValueError(fname)
        p.drawImage(QRectF(x,y,416,234),photo)
        bar(x,y+245,4,17,'#cd844a' if (i in (0,1) and j%2==0) or (i==4 and j==2) else sea)
        line(x+12,y+260,caption,16,ink,True,404)
    bar(44,744,852,165,'#e8f0eb')
    for j,(badge,body) in enumerate(notes):
        y=782+j*50
        line(65,y,badge,16,sea,True,94)
        line(177,y,body,16,ink,False,698)
    bar(44,935,852,1,'#b0c4bc')
    line(44,965,'试玩定位',15,sea,True);line(152,965,cmd,16,ink,True,739)
    line(44,1001,'启动脚本后追加   -- --harbor=定位名      ·      Godot 4.4.1    /    本地独立预览    /    2026.12.28',14,sub)
p.end()
