#!/usr/bin/env python3
"""Equal-coordinate QA chart. Optional: requires matplotlib. No game writes.
python -B west_headland_map.py H_PROJECT /path/to/latest/ground.glb /tmp/NEW
"""
from pathlib import Path
import sys,os
sys.dont_write_bytecode=True
import numpy as np
from west_headland_i import load_json,GROUND,digest
H=Path(sys.argv[1]).resolve(strict=True)
SRC=Path(sys.argv[2]).resolve(strict=True)
OUT=Path(sys.argv[3]).resolve(strict=True)
assert OUT.is_relative_to('/tmp') and not OUT.is_relative_to(H) and OUT!=SRC.parent
report=load_json(OUT/'west_headland_audit.json')
assert digest(SRC)==report['source_sha256']['ground']
assert digest(OUT/'ground.glb')==report['ground_sha256']
if 'MPLCONFIGDIR' not in os.environ:os.environ['MPLCONFIGDIR']=str(OUT/'.mpl')
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.tri import Triangulation
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.collections import PolyCollection
from matplotlib import font_manager
import matplotlib.patheffects as pe
sys.path.insert(0,str(H/'tools'))
from ground_sampler import GLB
font=Path('/usr/share/fonts/adobe-source-han-sans/SourceHanSansCN-Regular.otf')
if font.exists():font_manager.fontManager.addfont(font);family=font_manager.FontProperties(fname=font).get_name()
else:family='Noto Sans CJK SC'
mpl.rcParams.update({'font.family':family,'font.size':10.,'axes.unicode_minus':False,'axes.linewidth':.52})
land=['#eeddb2','#e4dcb5','#d2d9ac','#bfd19e','#9dc494','#89b989','#76ab84','#679b79','#629879','#4b876c','#42765b']
levels=[0,.64,1.65,3.,4.5,6.,7.5,9.,11.,12.5,15.,32.]
sea='#c6e1ec';ink='#193845';base='#f8f7f1';pe_mid=[pe.withStroke(linewidth=2.25,foreground='#f7f3e5')]
route=load_json(OUT/'west_headland_routes.json')
qa=load_json(OUT/'west_headland_qa.json')
r=route['routes'];xy=route['points']
age=load_json(OUT/'terrain_contract.json')
w=np.array(age['trails']['WestRoad'])
old=GLB(SRC);new=GLB(OUT/'ground.glb');cave=GLB(H/'assets/village/KamomeCove.glb')
def triobj(obj):
    p=obj.read(GROUND).astype(float);idx=obj.read(GROUND,'indices').astype(int)
    v=p[idx]
    keep=(v[:,:,0].min(1)<-325.)&(v[:,:,0].max(1)>-435.)&(v[:,:,2].max(1)>96.)&(v[:,:,2].min(1)<238.)
    v=v[keep];used,local=np.unique(idx[keep],return_inverse=True)
    q=p[used]
    return Triangulation(q[:,0],q[:,2],local.reshape(-1,3)[:,::-1]),q[:,1]
g0,y0=triobj(old);g1,y1=triobj(new)
cc=cave.read('KamomeSolids-colonly')[cave.read('KamomeSolids-colonly','indices')]
cc=cc[(cc[:,:,0].min(1)<-325.)&(cc[:,:,2].max(1)>110.)&(cc[:,:,1].max(1)>0)]
M=np.load(OUT/'west_dem.npz')
t=M['tri_xyz'];flood=M['full_dry_connected_32']
mask=(M['net_dry_m2']>1.e-8)&(t[:,:,1].min(1)>.25)
colors=['#984526','#493787','#007882','#93306a']
fig=plt.figure(figsize=(18.8,10.45),facecolor=base)
def stamp(x,y,t,size=10,c=ink,**kw):
    fig.text(x,y,t,fontsize=size,color=c,va='center',**kw)
stamp(.040,.948,'西果园外岬   /   主岛边界与可走面核验',22)
stamp(.962,.951,'I 地形候选     ·     同坐标，同尺度     ·     2 m 原生网格',11,'#526974',ha='right')
stamp(.041,.898,'向南扩至 Z = 224.43 m，向西至 X = −419.23 m。原海堤开口、果园坡和西村接点不动。图中线条是核验轨迹，不是新铺的道路。',11.4)
def label(ax,x,z,caption,off=(4,3),size=8.4,align='left',c=ink):
    ax.annotate(caption,(x,z),xytext=off,textcoords='offset points',ha=align,va='bottom',fontsize=size,color=c,path_effects=pe_mid,zorder=12)
def trace(ax,xyz,colour,width=1.8,style='-',halo=True):
    q=np.array(xyz);line=ax.plot(q[:,0],q[:,-1],lw=width,color=colour,ls=style,solid_capstyle='round',zorder=8)[0]
    if halo:line.set_path_effects([pe.withStroke(linewidth=width+1.6,foreground='#faf8ec')])
def pin(ax,k,caption,off):
    x,y,z=xy[k];ax.scatter(x,z,s=22,marker='o',c=ink,lw=1,edgecolor='#fff',zorder=11)
    label(ax,x,z,caption,off)
titles=['01   H 原岸与西村入口','02   I 山脊、海肩与两侧回游','03   I 离开磨痕，核对整片坡地']
def make_panel(i):
    left=.038+i*.3155
    ax=fig.add_axes([left,.195,.295,.64])
    ax.set_facecolor(sea)
    ax.set_aspect('equal');ax.set_xlim(-432,-326);ax.set_ylim(232,100)
    ax.set_title(titles[i],fontsize=13.1,color=ink,loc='left',pad=10.)
    ax.set_xticks([-420,-400,-380,-360,-340]);ax.set_yticks([100,120,140,160,180,200,220])
    ax.tick_params(axis='both',length=2,pad=3,colors='#415f6b',labelsize=8.5)
    for s in ax.spines.values():s.set_color('#8cafbb')
    g,y=(g0,y0) if i==0 else (g1,y1)
    ax.tricontourf(g,y,levels=levels,colors=land if i!=2 else ['#e0d4bc']*len(land),extend='max',zorder=1)
    if i==2:
        ax.add_collection(PolyCollection(t[(flood&mask)][:,:,::2],linewidths=.14,edgecolors='#9bca99',facecolors='#9bca99',zorder=2))
        ax.add_collection(PolyCollection(t[((~flood)&mask)][:,:,::2],linewidths=.14,edgecolors='#d19c70',facecolors='#d19c70',zorder=2))
    ax.tricontour(g,y,levels=[2,4,6,8,10,12,14],linewidths=.44,colors='#3c705e',alpha=.58,zorder=3)
    ax.tricontour(g,y,levels=[0],linewidths=1.0,colors='#287888',zorder=4)
    ax.add_collection(PolyCollection(cc[:,:,::2],linewidths=.15,edgecolors='#8f937b',facecolors='#8f937b',zorder=5))
    if i==1:ax.tricontour(g0,y0,levels=[0],linewidths=1.1,linestyles='--',colors='#355763',zorder=6)
    trace(ax,w[:151],'#566c67',1.25)
    # Plot the preserved actual orchard fork and the existing west quay.
    sp=load_json(H/'assets/village/coast_walk.json')['loop']
    for tag in ['orchards','homecoast']:
        row=next((r for r in sp if r['key']==tag),None)
        if row:trace(ax,row['points'],'#647079',2.2)
    if i==0:
        trace(ax,route['c452_beach']['gentle'],'#a44f31',1.85)
        label(ax,-390.,136.1,'下滩缓线 18.8 m',(-6,-13),align='right')
        for t0 in ('C452+0','C452+9','C452+20'):
            pt=report['retained_coast']['lookouts'][t0];origin=np.array(pt['pos'])[::2];v=np.array(pt['normal_xz'])
            ax.annotate('',xy=origin+v*19.9,xytext=origin+v*3,arrowprops=dict(arrowstyle='->',color='#2f7c92',lw=1.1))
        label(ax,-420,144,'保留向海视线',(0,0))
        label(ax,-379,182,'扩岛前为海面',(0,0),size=13.,align='center',c='#37677b')
    if i==1:
        for k,col in zip(r,colors):trace(ax,r[k]['points'],col,2.13)
        pin(ax,'high','山脊 13.4 m',(-5,8))
        pin(ax,'west','西岩肩',(-33,12))
        pin(ax,'east','东侧林缘',(-41,4))
        pin(ax,'south','南岩肩',(-50,-8))
        label(ax,-356,155.3,'旧岸线',(-34,1))
    if i==2:
        for k in r:trace(ax,r[k]['points'],'#668172',.7,':',False)
        trace(ax,qa['free_loop'],'#7f3663',1.92)
        label(ax,-370.3,186.6,'自由试走线',(-52,16))
        label(ax,-402.,204.,'潮崖',(-18,-10))
        label(ax,-383.,220.3,'岩岸',(-7,-19))
    pin(ax,'orchard','W108 西果园',(-4,8))
    if i<2:
        ax.scatter(-391.985,128.699,s=17,c=ink,edgecolor='white',lw=.7,zorder=10)
        label(ax,-391.985,128.699,'C452',(-8,5),align='right')
    label(ax,-334.2,151.2,'洞壁',(-1,6),align='center')
    label(ax,-342.9,184.9,'水道',(1,-6))
    ax.plot([-428,-408],[226,226],color=ink,lw=1.7,zorder=10)
    for xx in [-428,-418,-408]:ax.plot([xx,xx],[225.4,226.6],color=ink,lw=1.0,zorder=10)
    label(ax,-418,225,'20 m',(0,2),align='center',size=8.2)
    ax.annotate('',xy=(-427,104),xytext=(-427,115),arrowprops=dict(arrowstyle='-|>',color=ink,lw=1.2))
    label(ax,-427,119,'北',(0,0),align='center',size=8.5)
    ax.set_axisbelow(False);ax.grid(color='#f7f5e8',lw=.47,alpha=.50,zorder=6)
for i in range(3):make_panel(i)
def metric(x,a,b):
    stamp(x,.131,a,13.3);stamp(x,.096,b,9.7,'#4c6871')
metric(.041,'净增干陆  +%.1f m²'%report['dry_delta_m2'],'阴影越深，海拔越高。细等高线每 2 m 一条。')
metric(.356,'山脊 121 m    西回 95 m    东回 122 m    横穿 56 m','四条中心线两侧各 1.5 m 范围，原生三角坡度均小于 32°。')
metric(.669,'连通新增面  %.1f m²   /   %.1f%%'%(report['under_32_from_W108_delta_m2'],report['connected_percent']),'绿：连通缓坡    棕：陡岸或孤立面    紫：自由试走轨迹')
stamp(.041,.043,'坐标：横轴 X 向东，纵轴 Z 向南，单位 m。面积按海平面 Y = 0 裁切、XZ 投影；连通按真实三角共用干边，从 W108 起算。此图为地形静态核验，不代表引擎实走。',9.,'#4c6871')
fig.savefig(OUT/'west_headland_comparison.png',dpi=148,facecolor=base)
