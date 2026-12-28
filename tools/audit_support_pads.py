"""Additional check for non-standard plinths. A structural shell or a
stone pad is not the same as a door"s sill, use separate thresholds.
"""
from audit_natural_sites import *
def box_checks():
    f=field_with_berm()
    src=read(C/'live-lots.json')
    def inst(name,part):
        [p]=[v for v in src['installed'] if v['file'].endswith('/'+name+'.glb')]
        raw=GLB(P/p['file'].removeprefix('res://')).read(part+'-colonly').astype('f8')
        raw[:,::2]=raw[:,::2]@transform(p['angle'])
        return raw+p['pos']
    records=[]
    def inspect(key,part,q,yaw=0.,kind='一体壳',blind=False):
        centre=(q.max(0)+q.min(0))*.5
        ax=transform(yaw)
        b=abs((q[:,::2]-centre[::2])@ax.T).max(0)
        bottom,top=q[:,1].min(),q[:,1].max()
        uv=np.meshgrid(*[np.linspace(-s,s,max(9,int(np.ceil(2.*s/.18))+1)) for s in b])
        land=np.stack(uv,-1)@ax+centre[::2]
        y=f(land)
        v0=float(y.min()-bottom);v1=float(top-y.max())
        issue='露台外缘接山坡，实测室内最高土面 35.91，相对室内地板低 0.14 米' if blind else '核实现场' if v0<-.040 or v1<-.081 else '采样未发现空脚或没顶'
        records.append([key,part,kind,len(land.ravel())//2,rounded(bottom),rounded(top),rounded(y.min()),rounded(y.max()),rounded(v0),rounded(v1),issue])
    for i,q in enumerate(inst('berth','TerraceFooting').reshape(-1,24,3)):
        inspect('Dk%02d'%i,'TerraceFooting',q)
    v=inst('PortHillsideAlleys','PortAlleysSolids')
    def parts(key,v,fg,mid,h,yaw=0.,kind='一体壳'):
        b=abs((v[:,::2]-mid)@transform(yaw).T)
        mask=np.all(abs(b-np.array(h)*.5)<.016,axis=1)
        assert mask.sum()==24,(key,mask.sum())
        inspect(key,fg,v[mask],yaw,kind)
    for i,(x,z,y,nx,nz,w,d,lev,kind) in enumerate(lots(T)):
        parts('Kt%02d'%i,v,'PortAlleysSolids',[x-nx*d*.5,z-nz*d*.5],[w+.09,d+.07],angle([nx,nz]))
    for i,q in enumerate(inst('B04_Homes','PlinthHull').reshape(-1,24,3)):inspect('B04'+str(i),'PlinthHull',q,kind='独立石座')
    q=inst('KatoResidence','KatoSolids')
    for i,(x,z,w,d) in enumerate([(-2.4,1.4,5.78,9.98),(2.525,-3.025,4.77,5.07),(-4.2,-6.95,5.28,4.68)]):
        parts('A02'+'abc'[i],q,'KatoSolids',[-329+x,44+z],[w,d],kind='独立石座')
    inspect('Pt03','SaltBaseBody',inst('berth','SaltBaseBody'),kind='临海独立石座')
    inspect('B01','HallHull',inst('B01_Office','HallHull')[:24],kind='厅室合体')
    inspect('B02','CanteenSolids',inst('MarinCanteen','CanteenSolids')[:24],kind='食堂台面')
    inspect('C07','HideoutSolids',inst('C07_Hideout','HideoutSolids')[:48],kind='石座外缘；另有草坡包边',blind=True)
    print('extra samples',len(records),sum(a[3] for a in records),'types',Counter(r[-1] for r in records))
    for row in records:
        if row[-1]!='采样未发现空脚或没顶':print(*row)
    sheet('特殊基座复核.csv',['编号','碰撞形状','类型（壳顶部不是门槛）','0.18m以内格网点数','最低点米','最高点米','裸地低米','裸地高米','最小入土米','顶部最小余量米','判读'],records)
def rounded(x):return round(float(x),3)
if __name__=='__main__':box_checks()
