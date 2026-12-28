"""A single old shade tree, its exposed roots and broken leaf clusters.
Everything here is an original local mesh grown inside the N *pond* asset.
Requires the geometry helpers from build_pond.py, injected once at build time.
"""
import numpy as np
from math import sin,cos,tau,pi
def plant(env):
    globals().update({k:env[k] for k in ['R','U','v3','Y','normalized','Batch','pigment','mix','bands','pin','level','basin','leaf','twig','flourish']})
    wood=Batch('PoolRootwood')
    leaves=Batch('PoolCrown')
    cap=Batch('PoolTrunk-colonly')
    x,z=basin.MAIN_ROOT
    origin=pin(x,z)
    def branch(points,radii,group=wood,n=9,base=False,root=False,coarse=False):
        # Successive directions use parallel-transported frames; roots broaden
        # at ground contact. Cross sections vary in diameter along each scar.
        cs=[];vs=[];faces=[]
        count=len(points)
        radii=np.asarray(radii)
        mod=np.array([U(.88,1.09) for _ in range(n)])
        tones=np.array([U(.76,1.15) for _ in range(n)])
        face=normalized(np.asarray(points[1])-points[0])
        flat=normalized(np.cross(face,v3(.037,.05,1.))) if abs(face[2])<.92 else normalized(np.cross(face,v3(1.,.04,.1)))
        for i,(p,r) in enumerate(zip(points,radii)):
            axis=normalized(np.asarray(points[min(i+1,count-1)])-points[max(0,i-1)])
            flat=normalized(flat-axis*np.dot(axis,flat))
            width=np.cross(flat,axis)
            for j in range(n):
                angle=tau*j/n+i*.045
                dim=mod[j]*(.97+.05*sin(angle*3.1+i*1.33)) if not coarse else .972
                d=r*dim*(flat*cos(angle)+width*sin(angle))
                if root:d[1]*=.67
                vs.append(p+d)
                if base:
                    c=mix(pigment('5d5d41'),pigment('a99874'),min(1.,max(0.,(p[1]-origin[1])*.81)))
                    c=mix(c,pigment('a9a188'),.33*max(0.,d[2]/r))
                elif root:c=pigment('746b4b')
                else:c=pigment('817253')
                cs.append(c*tones[j]*U(.95,1.04))
        vs.extend((points[0],points[-1]));cs.extend([pigment('4d5134')]*2)
        group.add(vs,bands(n,count),cs)
    def traced(coords):return [origin+np.asarray(w) for w in coords]
    spine=traced([(0.,-.29,0.),(.0,.015,0.),(-.04,.285,.019),(-.063,.684,.02),(.023,1.53,.041),(.076,2.39,.055),(.307,3.43,.07),(.389,4.31,-.019),(.296,5.39,.14),(-.11,6.68,.30),(-.01,7.96,.44),(.10,8.32,.62)])
    branch(spine,[.71,.615,.472,.376,.346,.319,.285,.249,.209,.14,.087,.032],n=17,base=True)
    branch(spine[:7],[.50,.455,.424,.35,.324,.293,.257],group=cap,n=10,coarse=True)
    # Exposed roots disappear below actual support height. The two front
    # runners bend off the bare landing; none rises as a blocking doorstep.
    for index,(angle,reach,r) in enumerate([(.24,1.42,.235),(.87,1.13,.203),(1.62,.91,.17),(2.43,1.72,.238),(2.92,1.03,.152),(3.66,1.56,.184),(4.21,1.12,.24),(4.97,1.51,.187),(5.57,1.06,.144)]):
        d=v3(cos(angle),0,sin(angle));lat=v3(-sin(angle),0,cos(angle))
        offset=U(-.23,.23)
        def root_point(a,b,h):
            q=origin+d*a*reach+lat*b
            q[1]=level(q[0],q[2])+h
            return q
        a=root_point(.17,0,.32);b=root_point(.41,offset*.21,.105);c=root_point(.69,offset,.026);d0=root_point(.87,offset*.66,.004);e=root_point(1.,offset*.29,-.064)
        branch([a,b,c,d0,e],[r,r*.798,r*.526,r*.33,.024],root=True)
        if index%2==1:
            side=root_point(.88,offset+.217,.018)
            tip=root_point(1.10,offset+.276,-.051)
            branch([c,side,tip],[r*.374,r*.24,.018],n=6,root=True)
    # Long uneven leaders. Only the trunk is within reach of a walker's head.
    fans=[
      (5,[(-.48,3.21,.17),(-1.49,3.85,.82),(-2.44,4.72,1.53),(-3.04,5.49,2.24)],.182),
      (6,[(1.22,3.97,.51),(2.08,4.57,1.66),(2.82,5.17,2.08),(3.52,5.95,2.29)],.167),
      (7,[(-.37,4.89,-.69),(-.81,5.9,-1.62),(-1.53,6.59,-2.54)],.148),
      (7,[(.16,5.02,.71),(-.27,5.54,1.59),(-1.03,6.35,2.52),(-1.19,7.02,3.27)],.140),
      (8,[(1.21,5.72,-.74),(1.94,6.65,-1.38),(2.52,7.31,-1.58)],.130),
      (8,[(-.65,6.08,.26),(-1.78,6.75,-.23),(-2.29,7.39,-.72)],.121),
      (9,[(.69,7.37,1.51),(1.15,8.13,1.92)],.098)]
    tips=[(spine[-1],1.33,1.16)]
    for j,(k,coords,r) in enumerate(fans):
        pts=[spine[k]]+traced(coords)
        branch(pts,np.linspace(r,.032,len(pts)),n=9)
        tips.append((pts[-1],1.14 if j<2 else 1.33,1.03))
        for m in [1,2]:
            mid=pts[min(m,len(pts)-2)]
            d=normalized(pts[-1]-pts[0])
            lat=normalized(np.cross(Y,d))*(-1 if m%2 else 1)
            mid2=mid+.19*d+.58*lat+Y*U(.29,.69)
            top=mid2+.48*d+lat*U(.20,.61)+Y*U(.28,.72)
            branch([mid,mid2,top],[r*.51,.043,.016],n=6)
            tips.append((top,U(.79,1.09),U(.81,1.02)))
    for j,(c,rad,h) in enumerate(tips):
        # A broken canopy: many interlocked scoops, darker skirts, bright
        # upturned sprays and a few open shafts between the high branches.
        for k in range(5):
            a=tau*k/5+U(-.4,.27)
            reach=0. if k==4 else rad*U(.46,.76)
            offset=v3(cos(a)*reach,U(-.11,.31)+(.26 if k==4 else 0.),sin(a)*reach)
            center=c+offset
            r0=U(.56,.90)*rad
            h0=U(.40,.72)*h
            n=8;pts=[];colors=[];chroma=R.choice(['619637','7ca938','528338','4b863c','6ca436'])
            tint=U(.88,1.12)*(.90+.11*offset[1])*(1.13 if c[1]>6.8 else .98)
            lo=pigment('1e4c31')*tint; hi=pigment(chroma)*tint
            for y,radius in [(-.89,.47),(-.28,.94),(.39,.86),(.79,.53)]:
                for l in range(n):
                    angle=tau*l/n+U(-.14,.14)
                    d=r0*radius*U(.47,.94)
                    pt=center+v3(d*cos(angle),h0*(y*.63+U(-.21,.21)),d*sin(angle))
                    pts.append(pt);colors.append(mix(lo,hi,(y+1.)*.5)*U(.83,1.14))
            pts.extend((center-Y*h0*.68,center+Y*h0*.77));colors.extend((lo,hi))
            leaves.add(pts,bands(n,4),colors)
            flourish(leaves,center,r0,h0,lo,hi,14)
            for l in range(3):
                az=l*tau/3+U(-.35,.35)
                tip=center+v3(cos(az)*r0*.99,h0*U(-.50,.25),sin(az)*r0*.99)
                stem=center+v3(cos(az)*r0*.45,-.04,sin(az)*r0*.45)
                twig(stem,tip,.011,.004,leaves)
                green=mix(lo,hi,U(.64,1.04))
                for p,delta in [(.53,-.88),(.8,.96),(.92,-.72),(1.,.23)]:
                    length=U(.18,.31)
                    leaf(mix(stem,tip,p),az+delta,length*.20,length,U(.09,.25),U(.17,.34),green*U(.81,1.24),leaves)
    return {'tree_foot':origin.tolist(),'top':np.max(np.vstack(leaves.coords),axis=0).tolist(),'leaders':len(fans),'woody_clearance':2.39}
