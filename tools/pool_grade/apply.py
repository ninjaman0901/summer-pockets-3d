from pathlib import Path
import shutil,sys,os,subprocess
S=Path(__file__).resolve().parent
B=Path(sys.argv[1]).resolve();D=Path(sys.argv[2]).resolve()
assert B!=D
def patch(name,oper):
    src=(B/name).read_text()
    for a,b in oper:
        assert a in src,(name,a)
        src=src.replace(a,b)
    (D/name).write_text(src)
for name in ('tools/build_campus_singlegrade.py','lighting/campus_entry.gdshader'):
    origin=S.parents[1]/name
    if origin.resolve()!=(D/name).resolve():shutil.copyfile(origin,D/name)

# Only the gate's front is cut. Regenerating the shell from source produces
# the same trimmed apron; exact positions for relocated plants on the field.
patch('tools/build_school_shell.py',[
    ('-18.92,25.81,.008','-18.92,20.00,.008'),
    ("    slab(-14.175,-7.01,24.86,29.81,-.003,'afaba3',.321,True,S)",
     "    # Off-site apron and drainage are a continuous ground mesh (build_campus_singlegrade).")])
patch('tools/build_pool_platform.py',[
 ('[-14.18,24.69,-1.25]','[-14.18,19.98,-2.46]'),
 ('slope=.075','slope=.115'),('wx=.57;hy=.405','wx=.732;hy=.354'),
 ('np.arange(-.641','np.arange(-.473'),('np.arange(.286+wx','np.arange(.370+wx'),
 ('top=y+.356;bot=y-.35;lr=wx*.475','top=y+.352;bot=y-.352;lr=wx*.496'),
 ('[(1.0,.005),(.905,.054),(.741,.072),(.563,.018)]','[(1.0,.002),(.927,.036),(.817,.048),(.666,.009)]'),
 ("('aba7a0',(a,b,c,d))","('bdb49f',(a,b,c,d))"),
 ("skin(P,shade('b8ae9f'","skin(P,shade('c9bca6'"),
 ("('a49d92',(a0,d0,c0,b0))","('b2aa9b',(a0,d0,c0,b0))"),
 ('for y0,y1,o,col in [(-.19,-.242,.02,','for y0,y1,o,col in [(-.090,-.117,.02,'),
 ('(-.242,-.508,.005,','(-.117,-.158,.005,')])
patch('lighting/school_pool_wall.gdshader',[
 ('vec3(.987,.978,.965)','vec3(1.036,1.019,.971)'),
 ('(.58/PI)','(.70/PI)'),('col*.095+vec3(.044,.042,.044)','col*.164+vec3(.079,.072,.057)')])
patch('scripts/school_approach.gd',[
 ('key in ["SchoolShortcut","SchoolClimb"]','key=="SchoolShortcut"'),
 ('## Suppress stale bank scatter only in the replacing corridor.','## Suppress old scatter within the replacement frontage and wooded edge.'),
 ('if p.x > -343.0 and p.x < -240.0 and p.z > -263.0 and p.z < -110.0:',
  'if p.x > -345.8 and p.x < -232.0 and p.z > -207.2 and p.z < -164.0:\n\t\treturn true\n\tif p.x > -343.0 and p.x < -240.0 and p.z > -263.0 and p.z < -110.0:')])
patch('scripts/island_atlas.gd',[
 ('\tway.append_array([[-288.1,26.4,-170.5],[-288.65,26.4,-168.10],[-288.65,26.4,-166.15]])','\t# The shared route terminates at the real outside gate handle.')])
patch('scripts/school_ascent.gd',[
 ('\t# The last few metres are on the redesigned, flat approach apron.\n\tfor p in [Vector3(-288.1,26.4,-170.5),Vector3(-288.65,26.4,-168.10),Vector3(-288.65,26.4,-166.15)]:\n\t\troute.append(p)',
  '\t# school_grade includes the residential approach and the real gate handle.'),
 ('if pos.z>23.3 and pos.z<32.0 and pos.x>-14.2 and pos.x<-6.15 and absf(pos.y)<1.4:',
  'if pos.z>21.75 and pos.z<33.48 and pos.x>-16.2 and pos.x<-4.8 and absf(pos.y)<3.49:'),
 ('if pos.x< -16. and pos.x> -41. and pos.z>29.25 and pos.z<38.1 and pos.y<.5 and pos.y> -7.:',
  'if pos.x< -16.2 and pos.x> -44.3 and pos.z>28.55 and pos.z<35.1 and pos.y<.5 and pos.y> -7.3:'),
 ('出校门右拐 · 沿泳池挡墙下坡到村子','右转沿泳池挡墙下坡 · 前方是村子')])
patch('project.godot',[('config/custom_user_dir_name="SummerPocketsRightDown"','config/custom_user_dir_name="SummerPocketsPoolGrade"')])
# Never let LOD simplification or quantisation split the structural joins.
for k in ['CampusEntryGround','CampusPoolWall','B03_School','CampusVerge','SchoolBanks','LowerPoolLane','SchoolApproach']:
    patch('assets/village/'+k+'.glb.import',[('meshes/generate_lods=true','meshes/generate_lods=false'),
           ('meshes/force_disable_compression=false','meshes/force_disable_compression=true')])
subprocess.run([sys.executable,'tools/build_pool_platform.py'],cwd=D,check=True)
subprocess.run([sys.executable,'tools/build_campus_singlegrade.py',str(B),str(D)],cwd=D,check=True)


subprocess.run([sys.executable,str(S/'gateexit.py'),str(B),str(D)],check=True)

