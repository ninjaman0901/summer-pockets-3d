"""Detail overlay for the ridge. Call after upper frontage() and below().
All fixings use the elevation and axes of the main upper generator. Existing
solid walls carry their own collision. No files or contextual global edits.
"""
def street_trim(m):
    box,tube,beam=m.box,m.tube,m.beam
    y=m.H
    metal='SheetZinc';timber='Homesteads';stone='VillageWalls'
    def b(c,x,h,z,w,a,d,g=timber):
        box(g,c,(x,y+h,z),(w,a,d))
    def line(c,p,q,r,g=metal):
        tube(g,c,(p[0],y+p[1],p[2]),(q[0],y+q[1],q[2]),r,8)
    # Galvanized fold and angled gutter over the steel toolshed. Narrow
    # screened vent; conduit runs from the wall relay to the corner riser.
    b('4c4747',17.103,2.457,-3.46,.121,.484,1.33,metal)
    b('6b757c',17.032,2.457,-3.46,.032,.394,1.206,metal)
    for i in range(6):
        b('969b99',17.004,2.285+i*.069,-3.46,.081,.026,1.223,metal)
    b('544a46',17.007,2.729,-3.46,.348,.055,1.47)
    b('9ca5a7',17.002,2.769,-3.46,.363,.035,1.5,metal)
    for z in (-4.102,-2.818):
        b('74726f',17.016,2.456,z,.085,.482,.058,metal)
    b('5e5f60',17.139,.254,-3.38,.128,.087,2.64,metal)
    b('9b7264',17.139,1.532,-4.64,.108,2.764,.089,metal)
    b('80594e',17.139,1.536,-2.13,.108,2.756,.092,metal)
    b('575962',17.038,1.436,-2.6,.213,.44,.314,metal)
    b('a2a8a9',16.957,1.463,-2.6,.068,.398,.331,metal)
    b('646563',16.913,1.534,-2.6,.032,.078,.155,metal)
    b('414047',16.892,1.535,-2.6,.026,.051,.118,metal)
    for a,u in ((.249,1.25),(1.62,3.052)):
        line('6c706c',(17.068,a,-2.60),(17.068,u,-2.60),.025)
    line('555557',(16.986,2.897,-1.784),(20.988,2.917,-1.784),.069)
    for a,q in zip([(16.987,2.897,-1.784),(17.027,2.518,-2.073),(17.027,.378,-2.073)],
                   [(17.027,2.518,-2.073),(17.027,.378,-2.073),(17.027,.195,-2.226)]):
        line('9e9b93',a,q,.046)
    for h in (.616,1.87,2.325):
        b('685247',17.043,h,-2.079,.148,.044,.125,metal)
    # Enamel letter boxes on selected gate piers, small nameplates with
    # a blank ceramic insert. No invented household names.
    for x,h,shade in [(13.985,1.53,'b6503f'),(27.93,1.37,'6a8284'),(51.40,1.64,'9f4937'),(70.251,1.174,'846656'),(86.172,1.15,'73828b')]:
        a=1.123 if h>1.24 else .918
        b('654944',x,a,2.018,.329,.379,.118)
        b(shade,x,a,1.993,.318,.362,.123)
        b('553b36',x,a+.101,1.925,.255,.041,.035)
        b('d8d1b8',x,a+.126,1.914,.284,.019,.073)
        b(shade,x,a+.194,1.984,.371,.046,.18)
        b('d6cbbb',x,a-.083,1.927,.132,.053,.012)
        b('84705a',x,a+.374,2.053,.228,.137,.03)
        b('e4dec9',x,a+.375,2.033,.198,.101,.021)
    for x,h in ((16.31,1.39),(33.486,1.643),(59.922,1.36),(78.7865,1.36)):
        b('65574e',x,h+.406,2.227,.19,.078,.199)
        b('e8d9bb',x,h+.513,2.227,.154,.145,.154)
        b('574940',x,h+.603,2.227,.235,.048,.228)
        for s in (-1,1):
            b('5b5552',x+s*.064,h+.506,2.148,.015,.148,.024)
    # Traditional recessed ceramic ventilator blocks along the upper course
    # of the long concrete banks. Backing is an unbroken stone collision wall.
    for x,w,h in [(10.73,6.51,1.53),(24.87,6.12,1.37),(46.183,5.38,1.85),(54.55,6.3,1.64),(66.93,6.642,1.174),(75.63,6.313,1.36),(89.642,6.94,1.15)]:
        n=round(w/.52); pitch=w/n
        a=h-1.5*h/round(h/.237)
        for i in range(1,n-1,3):
            u=x-w*.5+pitch*(i+.5)
            b('a6a19d',u,a,2.119,pitch-.027,.199,.033,stone)
            for k in (-1,0,1):
                center=u+k*(pitch*.274)
                b('666760',center,a+.009,2.101,.097,.106,.019,stone)
                b('bdb9ae',center,a-.055,2.09,.111,.017,.026,stone)
    # Fine battens below the west windows. Woven sudare on one side;
    # narrow vented head and projecting sill remain visible against plaster.
    for X,h,z,L,drop in [(13.181,2.402,3.704,1.273,.68),(19.8585,2.406,7.639,1.82,1.02),
        (28.6655,2.39,4.852,1.561,.477),(46.741,2.626,6.225,1.471,.74),
        (53.6445,2.393,5.753,1.819,.62),(81.1825,2.397,6.677,1.831,.996)]:
        x=X-.32
        b('97744d',x,h-drop/2,z,.03,drop,L)
        for i in range(int(drop/.048)):
            b('c39c69',x-.024,h-.021-.048*i,z,.022,.019,L)
        for offset in (-.44,-.385,.385,.44):
            b('76553d',x-.04,h-drop/2,z+offset*L,.014,drop,.018)
        line('ac8757',(x-.021,h-drop,z-L*.51),(x-.021,h-drop,z+L*.51),.041,timber)
        for s in (-1,1):
            b('584338',x+.121,h+.031,z+s*L*.412,.365,.059,.059)
    # Verge rafters, boxed eave undersides and water conductors on the
    # road-facing edge. Measured from the same eave line as the wall box.
    for x,z,w,d,h,slope in [(15.824,4.492,5.286,3.155,3.02,True),
        (23.79,6.442,7.253,4.008,5.52,True),
        (31.884,6.871,5.827,5.277,5.52,False),
        (49.684,6.225,5.886,5.117,3.257,False),(57.121,7.118,6.343,4.679,5.52,True),
        (65.354,7.443,7.024,5.3,3.02,True),(84.609,7.872,6.243,4.003,5.52,True)]:
        X=x-w*.5; Z=z-d*.5
        if slope:
            b('5a4639',x,h-.093,Z-.316,w+.387,.104,.604)
            line('645954',(X-.55,h-.129,Z-.727),(X+w+.55,h-.129,Z-.727),.058)
            for i in range(round(w/.42)+1):
                b('a68a72',X+w*i/round(w/.42),h-.165,Z-.317,.071,.102,.527)
        else:
            line('645954',(X-.694,h-.123,Z-.55),(X-.694,h-.123,Z+d+.55),.058)
        u,v=(X-.316,Z-.727) if slope else (X-.694,Z-.24)
        r,s=(X-.436,Z-.496) if h>5 else (X-.09,Z-.103)
        line('6b6258',(u,h-.129,v),(r,h-.53,s),.047)
        line('847b6b',(r,h-.53,s),(r,.189,s),.046)
        for a in (.412,2.67):
            b('5a504a',r+.086,a,s+.076,.218,.044,.214)
    # Storey edge and a tall, partly screened sash on the exposed upper
    # rail-side house. Position uses the recessed floor, not the base wall.
    z=-12.031+(6.667-.78)*.5
    h=13.44+3.02
    b('654d41',22.162,h+2.226-y,z+.156,7.53,.143,.43)
    b('6a6462',22.162,h+2.323-y,z+.227,7.61,.062,.545)
    for x in (19.723,22.162,24.601):
        b('695044',x,h+1.205-y,z+.041,1.905,1.356,.081)
        b('8b99a7',x,h+1.205-y,z+.095,1.761,1.194,.045,'Windows')
        b('6a5145',x,h+1.205-y,z+.131,.078,1.213,.045)
        b('968269',x,h+1.441-y,z+.142,1.78,.052,.042)
        b('786657',x,h+.536-y,z+.163,2.018,.073,.229)
