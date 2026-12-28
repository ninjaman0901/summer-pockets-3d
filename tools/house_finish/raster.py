from OpenGL import GL as gl, EGL as eg
from OpenGL.GL import shaders
from bake import *
import itertools, zlib, struct
from ctypes import c_int, byref,c_void_p
W,H=1350,780
def setgl():
 d=eg.eglGetDisplay(eg.EGL_DEFAULT_DISPLAY)
 a,b=c_int(),c_int();assert eg.eglInitialize(d,byref(a),byref(b))
 assert eg.eglBindAPI(eg.EGL_OPENGL_API)
 opts=[eg.EGL_SURFACE_TYPE,eg.EGL_PBUFFER_BIT,eg.EGL_RENDERABLE_TYPE,eg.EGL_OPENGL_BIT,eg.EGL_RED_SIZE,8,eg.EGL_GREEN_SIZE,8,eg.EGL_BLUE_SIZE,8,eg.EGL_DEPTH_SIZE,24,eg.EGL_NONE]
 cfg=(eg.EGLConfig*1)();n=c_int()
 assert eg.eglChooseConfig(d,(c_int*len(opts))(*opts),cfg,1,byref(n)) and n.value
 pbuf=eg.eglCreatePbufferSurface(d,cfg[0],(c_int*5)(eg.EGL_WIDTH,W,eg.EGL_HEIGHT,H,eg.EGL_NONE))
 ctx=eg.eglCreateContext(d,cfg[0],eg.EGL_NO_CONTEXT,None)
 assert eg.eglMakeCurrent(d,pbuf,pbuf,ctx)
 print(gl.glGetString(gl.GL_RENDERER),gl.glGetString(gl.GL_VERSION))
 gl.glEnable(gl.GL_DEPTH_TEST)
 gl.glDepthFunc(gl.GL_LESS)
 gl.glPixelStorei(gl.GL_PACK_ALIGNMENT,1)
 gl.glViewport(0,0,W,H)
 gl.glClearColor(.78,.832,.855,1.)
 return d,ctx,pbuf
d,ctx,pbuf=setgl()
def program():
 shader=(D/'hamlet_finish.gdshader').read_text()
 common=shader[shader.index('uniform vec3'):shader.index('float fleck(')]
 vert="""#version 330 core
 layout(location=0) in vec3 VERTEX;
 layout(location=1) in vec3 NORMAL;
 layout(location=2) in vec4 COLOR;
 uniform mat4 mvp;
 out vec3 world;
 uniform mat4 model;
 """+common.replace('varying ','out ')+shader[shader.index('void vertex()'):shader.index('void fragment()')]+"""
 void main() {
     world=(model*vec4(VERTEX,1.)).xyz;
     vertex();
     gl_Position = mvp*vec4(VERTEX,1.);
 }
 """
 frag="""#version 330 core
 in vec3 world;
 uniform vec3 eye;
 uniform mat4 model;
 out vec4 out_color;
 vec3 VERTEX;
 vec3 ALBEDO;
 float ROUGHNESS;
 const bool OUTPUT_IS_SRGB=true;
 """+shader[shader.index('uniform vec3'):shader.index('void vertex()')].replace('varying ','in ')+shader[shader.index('void fragment()'):]+"""
 void main() {
     VERTEX = world-eye;
     fragment();
     vec3 n=normalize(mat3(model)*face_n);
     if(dot(n,VERTEX)>0.) n=-n;
     vec3 light=normalize(vec3(-.83,.85,.27));
     float beam=clamp(dot(n,light),0.,1.);
     float up=.08*n.y;
     vec3 shade=vec3(.686,.760,.843)+vec3(.518,.441,.312)*beam+up;
     out_color=vec4(ALBEDO*shade,1.);
 }
 """
 prog=shaders.compileProgram(shaders.compileShader(vert,gl.GL_VERTEX_SHADER),shaders.compileShader(frag,gl.GL_FRAGMENT_SHADER))
 gl.glUseProgram(prog)
 return prog
prog=program()
def loc(n):
 return gl.glGetUniformLocation(prog,n)
def vec(n,v):
 gl.glUniform3fv(loc(n),1,np.asarray(v,np.float32))
def mat(n,m):
 gl.glUniformMatrix4fv(loc(n),1,gl.GL_TRUE,np.asarray(m,np.float32))
def rgb(t):
 return np.array([int(t[s:s+2],16)/255 for s in [0,2,4]]) if isinstance(t,str) else t
def normalize(v):
 return v/np.linalg.norm(v)
def mvp(eye,targ,fov):
 f=normalize(np.array(targ)-np.array(eye));s=normalize(np.cross(f,(0.,1.,0.)));u=np.cross(s,f)
 v=np.eye(4);v[:3,:3]=np.array([s,u,-f]);v[:3,-1]=-v[:3,:3]@eye
 k=1./np.tan(np.deg2rad(fov)/2)
 z,n=200.,.08
 p=np.array([[k*H/W,0,0,0],[0,k,0,0],[0,0,-(z+n)/(z-n),-2*z*n/(z-n)],[0,0,-1,0]])
 return p@v
def corners(r):
 x,y,z,w,h,d,tone,pitch=r
 R=np.array([[1.,0.,0.],[0.,np.cos(pitch),-np.sin(pitch)],[0.,np.sin(pitch),np.cos(pitch)]])
 offsets=np.array(list(itertools.product([-.5,.5],repeat=3)))
 body=[x,y,z]+(offsets*[w,h,d])@R.T
 tri=[]
 for side in [[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]:
  a,b,c,d=side;tri.extend([[a,b,c],[a,c,d]])
 return body[np.array(tri)]
def assemble(tri,tone):
 n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.maximum(1e-8,np.linalg.norm(n,axis=1))[:,None]
 return np.column_stack([tri.reshape(-1,3),np.repeat(n,3,axis=0),np.tile([*rgb(tone),1.],(len(tri)*3,1))])
lots=json.loads((P/'assets/village/hamlets.json').read_text())
def make(house):
 profile=PALETTE[house]
 style,lime,board,cedar,joint,tile,cap,stone,glass,mail,pot,petal,reed=profile[:1]+list(map(rgb,profile[1:]))
 old=read_glb('H_'+lots[house]['id'])
 colors={
 'Timber':[(lime,1),(stone,2),(cedar*.9,3),(cedar,3),(joint,4),('61635d',0)],
 'Kawara':[(tile,5),(tile*.885+.115,5),(joint,3),(tile*.81,5),(lime*.94,10),(cedar,4)],
 'Eave':[(cap,0)],'Base':[(stone*.84,2),(stone*.945+.055,2)],'Plinth':[(stone*.8,2)],
 'Posts':[(cedar,4)],'Windows':[(joint*.82,0),(glass,6),(glass*.765+.235,6),(glass*.95+.05,6),(cedar,4),(joint,3)],
 'Letterbox':[(mail,0),(joint*.72,0)],'Slats':[(cedar*.932,4)],
 'Planters':[(pot,7),('485e39',0),('6f8354',0),(petal,8),('84905e',0)],'Veranda':[(cedar,4),(joint,3)]}
 data=[];draws=[];start=0
 for node,surfs in old.items():
  if node not in colors:continue
  for idx,(p,t,color) in enumerate(surfs.values()):
   tint,kind=colors[node][idx]
   tri=p[t]
   if node in ['Plinth','Planters']:
    choose={31:0,32:2,33:1,34:-1,37:0,38:-1,39:1,40:2}[house]
    if choose==2:continue
    if choose: tri=tri[tri[:,0,0]*choose>0]
   stream=assemble(tri,tint)
   draws.append((start,len(stream),rgb(tint),kind));start+=len(stream);data.append(stream)
 parts,groups=design(house)
 trim=np.concatenate([assemble(corners(row),row[6]) for row in parts])
 data.append(trim)
 draws.append((start,len(trim),[1.,1.,1.],9))
 buf=gl.glGenBuffers(1);gl.glBindBuffer(gl.GL_ARRAY_BUFFER,buf)
 blob=np.concatenate(data).astype(np.float32)
 gl.glBufferData(gl.GL_ARRAY_BUFFER,blob.nbytes,blob,gl.GL_STATIC_DRAW)
 return buf,draws
def setup(house):
 info=lots[house];m=np.eye(4)
 a=np.deg2rad(info['yaw']);c,s=np.cos(a),np.sin(a)
 m[:3,:3]=np.array([[c,0,s],[0,1,0],[-s,0,c]])
 m[:3,-1]=info['p'];return m
buffers={i:make(i) for i in PALETTE}
def house(i,base,m):
 buf,draws=buffers[i]
 mat('model',m);mat('mvp',base@m)
 gl.glBindBuffer(gl.GL_ARRAY_BUFFER,buf)
 for slot,b,off in [(0,3,0),(1,3,12),(2,4,24)]:
  gl.glEnableVertexAttribArray(slot)
  gl.glVertexAttribPointer(slot,b,gl.GL_FLOAT,gl.GL_FALSE,40,c_void_p(off))
 gl.glUniform1i(loc('wall_style'),PALETTE[i][0]);gl.glUniform1f(loc('height_m'),5.86 if lots[i]['id']=='Blue' else 3.56)
 gl.glUniform1f(loc('shift'),(i-30)*.673);vec('boards',rgb(PALETTE[i][2]))
 for start,n,pig,k in draws:
  gl.glUniform1i(loc('type_id'),k);vec('pigment',pig)
  gl.glDrawArrays(gl.GL_TRIANGLES,start,n)
def write(name):
 def chunk(kind,body):
  return struct.pack('>I',len(body))+kind+body+struct.pack('>I',zlib.crc32(kind+body))
 pixels=gl.glReadPixels(0,0,W,H,gl.GL_RGB,gl.GL_UNSIGNED_BYTE)
 raster=b''.join(b'\0'+pixels[i*W*3:(i+1)*W*3] for i in reversed(range(H)))
 (D/(name+'.png')).write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raster))+chunk(b'IEND',b''))
def draw(name,eye,targ,fov,one=0):
 gl.glClear(gl.GL_COLOR_BUFFER_BIT | gl.GL_DEPTH_BUFFER_BIT)
 vec('eye',eye);base=mvp(eye,targ,fov)
 for i in ([one] if one else PALETTE):
  house(i,base,np.eye(4) if one else setup(i))
 write(name)
draw('scratch_shared',[-256.4,5.83,70.75],[-256.3,6.65,64.],63.)
draw('scratch_street',[-266.25,5.77,71.01],[-249.95,6.24,72.23],63.)
for i in PALETTE:
 draw('scratch_'+str(i),[-6.3 if i==38 else 6.3,3.32,8.74],[0,3.12 if lots[i]['id']=='Blue' else 2.28,0.],49.,i)
print('Projected all 8 + 2 street angles; scratch shader QA, not game output.')
