import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'

const renderer=new T.WebGLRenderer({antialias:true})
document.body.append(renderer.domElement)
renderer.setPixelRatio(Math.min(devicePixelRatio,2))
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFSoftShadowMap
const scene=new T.Scene(), camera=new T.PerspectiveCamera(42,1,.05,300)
scene.background=new T.Color(0xe5f1f2)
const orbit=new OrbitControls(camera,renderer.domElement)
orbit.maxPolarAngle=Math.PI*.49
orbit.autoRotateSpeed=.75
const sun=new T.DirectionalLight(0xfff4db,2.2)
sun.position.set(12,22,14)
sun.castShadow=true
Object.assign(sun.shadow.camera,{left:-21,right:21,top:21,bottom:-21,far:70})
sun.shadow.mapSize.set(2048,2048)
sun.shadow.normalBias=.018
const grid=new T.GridHelper(60,60,0x65878b,0xc1dad9)
const plane=new T.Mesh(new T.PlaneGeometry(120,120),new T.ShadowMaterial({opacity:.13}))
plane.rotation.x=-Math.PI/2
plane.position.y=-.01
plane.receiveShadow=true
scene.add(grid,plane,sun,new T.HemisphereLight(0xf5fbff,0xebe4da,1.9))
let model,span,selected,parts=[],spread=false,seq=0
const $=s=>document.querySelector(s)
function reset(){
  const r=span*Math.max(1,1/camera.aspect)
  camera.position.set(.36*r,.42*r,r)
  orbit.target.set(0,2,0)
  orbit.update()
}
function resize(){
  renderer.setSize(innerWidth,innerHeight)
  camera.aspect=innerWidth/innerHeight
  camera.updateProjectionMatrix()
  if(span)reset()
}
window.onresize=resize
resize()
function explode(on){
  spread=on
  for(const [obj,base,delta] of parts)obj.position.copy(base).addScaledVector(delta,on?1:0)
  $('#split').classList.toggle('on',on)
}
async function show(){
  const key=$('select').value, token=++seq
  const array=Uint8Array.from(atob(models[key]),c=>c.charCodeAt(0))
  const gltf=await new GLTFLoader().parseAsync(array.buffer,'')
  if(token!==seq)return
  if(model){
    scene.remove(model)
    model.traverse(o=>{o.geometry?.dispose();o.material?.dispose()})
  }
  model=gltf.scene
  parts=[]
  selected=null
  for(const child of [...model.children]){
    if(child.name.includes('colonly')){model.remove(child);continue}
    child.traverse(o=>{
      if(o.isMesh){o.castShadow=o.receiveShadow=true;o.material=o.material.clone()}
    })
    const delta=new T.Box3().setFromObject(child).getCenter(new T.Vector3())
    delta.y*=.64
    parts.push([child,child.position.clone(),delta.multiplyScalar(.64)])
  }
  scene.add(model)
  const size=new T.Box3().setFromObject(model).getSize(new T.Vector3())
  span=Math.max(size.x*.88,size.y*1.59)
  $('#size').textContent=[size.x,size.z,size.y].map(v=>v.toFixed(1)).join(' × ')+' m'
  $('#part').textContent='点选构件查看名称'
  explode(false)
  reset()
}
const fail=e=>$('#part').textContent='加载失败 '+e.message
$('select').onchange=()=>show().catch(fail)
$('#spin').onclick=e=>e.target.classList.toggle('on',orbit.autoRotate=!orbit.autoRotate)
$('#split').onclick=()=>explode(!spread)
$('#zoom').onclick=()=>camera.position.lerp(orbit.target,.22)
$('#reset').onclick=()=>{explode(false);reset()}
const ray=new T.Raycaster()
renderer.domElement.onclick=e=>{
  ray.setFromCamera(new T.Vector2(2*e.clientX/innerWidth-1,1-2*e.clientY/innerHeight),camera)
  if(selected)selected.material.emissive.set(0)
  selected=ray.intersectObject(model)[0]?.object
  if(selected){
    selected.material.emissive.set(0x995321)
    let o=selected
    while(o.parent!==model)o=o.parent
    $('#part').textContent=o.name
  }
}
renderer.setAnimationLoop(()=>{orbit.update();renderer.render(scene,camera)})
show().catch(fail)
