// Right-handed U,V,W (millimetres), PIP at U=V=0. CAD is simplified for motion only.
const T=THREE, PI=Math.PI,rad=PI/180,V=(...a)=>new T.Vector3(...a), {sin,cos,abs,asin}=Math
const gl=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true})
const sc=new T.Scene(), cam=new T.OrthographicCamera(-1,1,1,-1,.5,2400)
const group=(p=sc)=>{let n=new T.Group();p.add(n);return n}
const rig=group(), arm=group(rig),cover=group(rig), cords=group(rig), drums=[group(rig),group(rig)]
const ink=0x162331,silver=0xaebcca,red=0xff5539,blue=0x2997ff,gold=0xffb94f,teal=0x237b78
function paint(color,opts={}){return new T.MeshPhongMaterial({color,specular:0x262c30,shininess:44,...opts})}
function mesh(p,g,m,x=0,y=0,z=0){let a=new T.Mesh(g,m.isMaterial?m:paint(m));p.add(a);a.position.set(x,y,z);return a}
function cyl(p,x,y,z,r,h,c,n=24){let o=mesh(p,new T.CylinderGeometry(r,r,h,n),c,x,y,z);o.rotation.x=PI/2;return o}
function box(p,x,y,z,l,w,h,c){return mesh(p,new T.BoxGeometry(l,w,h),c,x,y,z)}
function sphere(p,x,y,z,r,c){return mesh(p,new T.SphereGeometry(r,24,12),c,x,y,z)}
function bolt(p,x,y,z,r=3.4){
 cyl(p,x,y,z+.35,r,.7,0x708390)
 cyl(p,x,y,z+.95,r*.76,.65,0xcedbe0)
 cyl(p,x,y,z+1.3,r*.41,.18,0x1c2833,6)
}
function data(s,ctor){let a=Uint8Array.from(atob(s),c=>c.charCodeAt(0));return new ctor(a.buffer)}
const plateImage=new Image();plateImage.src='data:image/jpeg;base64,'+CAD.plate
const plateMap=new T.Texture(plateImage);plateMap.colorSpace=T.SRGBColorSpace
const ready=plateImage.decode().then(()=>{plateMap.needsUpdate=true})
for(const [name,color,p,n,idx,ao] of CAD.parts){
 let g=new T.BufferGeometry(),pos=data(p,Float32Array),norm=data(n,Int8Array),c=data(ao,Uint8Array)
 g.setAttribute('position',new T.BufferAttribute(pos,3))
 g.setAttribute('normal',new T.BufferAttribute(norm,3,true))
 g.setIndex(new T.BufferAttribute(data(idx,Uint16Array),1))
 let rgb=new Uint8Array(3*c.length);c.forEach((v,i)=>rgb.fill(v,3*i,3*i+3))
 g.setAttribute('color',new T.BufferAttribute(rgb,3,true))
 let object=rig,m=parseInt(color,16),opts={vertexColors:true,side:T.DoubleSide}
 if(name=='REF_board'){
  m=0x526477;let uv=new Float32Array(c.length*2);for(let i=0;i<c.length;i++){uv[i*2]=(pos[3*i]+270)/340;uv[i*2+1]=(pos[3*i+1]+80)/160}
  g.setAttribute('uv',new T.BufferAttribute(uv,2));opts.map=plateMap;opts.specular=0x12181a
 }else if(name=='02_IP'){object=arm;m=gold}
 else if(['flag','bridge','REF_AS5600','REF_chip','REF_magnet'].includes(name)||name.startsWith('bridge_post'))object=cover
 else if(/^drum_|^REF_horn_/.test(name)){
  let k=name.endsWith('B')?1:0;object=drums[k];object.position.set(-222,k?-26:26,0)
  g.translate(222,k?26:-26,0);if(name.startsWith('drum'))m=k?blue:red
 }else if(name.startsWith('stop'))m=0x8b9fb1
 else if(name.startsWith('REF_roller'))m=0x465562
 else if(name.startsWith('REF_TAL')){m=silver;opts.specular=0x666f77}
 else if(name=='01_PP')m=0x23536a
 mesh(object,g,paint(m,opts))
}
const hemi=new T.HemisphereLight(0xe3f2ff,0x95adbd,1.32);hemi.position.set(0,0,100);sc.add(hemi)
function light(x,y,z,c,p){let l=new T.DirectionalLight(c,p);l.position.set(x,y,z);sc.add(l);return l}
light(-180,-230,380,0xfff6e3,2.0);light(140,220,80,0x9fcfff,1.85);light(230,-60,70,0xb6d6ff,.55)
for(let i=0;i<2;i++){
 let a=i?-1:1,p=drums[i]
 bolt(p,0,0,43,2.6);box(p,6,0,43.08,5.4,1.35,.22,0xf8f8f4)
 for(let j=0;j<18;j++){let q=j*PI/9;box(p,8.7*cos(q),8.7*sin(q),43.1,1.2,.24,.22,0x1a293a).rotation.z=q}
 for(let x of [-245,-210])bolt(rig,x,a*41,25)
 for(let x of [-178,-130])bolt(rig,x,a*23.8,44)
 for(let x of [-203,-185])bolt(rig,x,a*68,6)
 for(let x of [-40,-22])bolt(rig,x,a*26,29)
 bolt(rig,-154,a*23.8,50);bolt(rig,16.5,a*27.72,48)
 bolt(cover,0,a*40,59)
 box(cover,0,a*8,60.9,16,.35,.25,0xc8dcf3)
 for(let j=-2;j<=2;j++)cyl(cover,j*3.4,a*9.3,61,.78,.65,0xe6bd77)
 cyl(rig,-154,23.8*a,42.8,6.6,.9,silver)
}
box(cover,0,0,61.25,8,8,1.4,ink);cyl(cover,0,0,62,2.8,.3,0x6de4c8)
cyl(arm,30,0,40,1.17,15.5,silver)
const traces=[[],[]], glow=[]
function tube(parent,points,r,color,segments=points.length-1,sides=7){
 let g=new T.TubeGeometry(new T.CatmullRomCurve3(points),segments,r,sides,false)
 let o=mesh(parent,g,color)
 return o
}
function clearGroup(g){
 while(g.children.length){let m=g.children[0];g.remove(m);m.geometry.dispose();m.material.dispose()}
}
function wind(q,c,d,adj,creep){
 clearGroup(cords);arm.rotation.z=q;cover.visible=!adj.hide
 let gap=adj.gap??4
 for(let i=0;i<2;i++){
  let s=i?-1:1,col=i?blue:red
  let w=c+s*d,th=-s*w/8,leak=i?0:creep
  drums[i].rotation.z=th
  let pt=(x,y,z=40)=>V(x,s*y,z),end=V(18*cos(q)-s*18*sin(q),18*sin(q)+s*18*cos(q),40)
  let x1=-116-w+leak,x2=-59-s*18*sin(q),mid=(x1+x2)/2,points=[]
  function arc(x,y,r,a,b,n){for(let j=0;j<=n;j++){let phi=a+(b-a)*j/n;points.push(pt(x+r*cos(phi),y+r*sin(phi)))}}
  arc(-222,26,8.25,PI/2-w/8,PI*1.5,24)
  let beta=asin(11.6/24)
  arc(-178,23.8,6.38,-PI/2,-PI/2+beta,6)
  arc(-154,23.8,6.38,PI/2+beta,PI/2-beta,9)
  arc(-130,23.8,6.38,-PI/2-beta,-PI/2,6)
  points.push(pt(x1,18))
  // Piecewise linear paths preserve the straight tangent segments between wheels.
  let path=new T.CurvePath()
  points.slice(1).forEach((e,j)=>path.add(new T.LineCurve3(points[j],e)))
  mesh(cords,new T.TubeGeometry(path,128,.61,6,false),col)
  tube(cords,[pt(x2,18),pt(-15-s*18*sin(q),18),end],.61,col,15)
  sphere(cords,end.x,end.y,40,1.65,col)
  for(let o of [-3.65,3.65]){
   let sec=o>0,y=18+o,xa=x1+5+(sec?gap:0),xb=x2-5
   let pr=[],N=sec?14:18
   for(let k=0;k<=N*9;k++){
    let f=k/(N*9),t=f*2*PI*N
    pr.push(pt(xa+(xb-xa)*f,y+2.42*sin(t),40+2.42*cos(t)))
   }
   tube(cords,pr,sec?.65:.51,paint(sec?0xb6c6d0:0xe8eef3,{specular:0x9aaec0,shininess:18}),N*8,6)
   let b=sec&&adj.sma,slack=sec?Math.max(0,gap-(2+c)):0
   tube(cords,[pt(x1,18),pt((x1+xa)*.5,y,41+slack),pr[0]],b?.93:.52,b?0xff7c46:col,10)
   tube(cords,[pr[pr.length-1],pt(x2,18)],.51,col,5)
  }
  for(let k of [0,1,2]){
   let u=-214+10*k-w
   let dot=box(cords,u,s*18,40,2.4,1.5,1.6,0xfaffee)
   let flag=box(cords,-50+8*k-s*18*sin(q),s*18,40,1.6,1.4,1.4,0xf2f8ec)
  }
  for(let x of [x1,x2])mesh(cords,new T.TorusGeometry(1.26,.51,7,14),silver,x,s*18,40)
 }
}
function renderAt(rect,span,target,view,up=[0,0,1]){
 const [x,y,w,h]=rect
 let pw=Math.round(w*ratio),ph=Math.round(h*ratio)
 if(gl.domElement.width!=pw||gl.domElement.height!=ph)gl.setSize(pw,ph,false)
 cam.left=-span/2;cam.right=span/2;cam.top=span*h/w/2;cam.bottom=-cam.top
 cam.position.copy(V(...view).normalize().multiplyScalar(620).add(V(...target)))
 cam.up.set(...up);cam.lookAt(...target);cam.updateProjectionMatrix();cam.updateMatrixWorld()
 gl.render(sc,cam)
 ctx.drawImage(gl.domElement,x,y,w,h)
 return (x1,y1,z1)=>{let a=V(x1,y1,z1).project(cam);return [x+(1+a.x)*w*.5,y+(1-a.y)*h*.5]}
}
// Future-study view: tilt the distal link and translate its pivot away from the soundboard.
// The independent lift is an assumed external axis, not available on ORCA Dual 0.2.
let music,pluckArm,trajectory,singing,handLift
function rosette(){
 const tex=document.createElement('canvas');tex.width=tex.height=1536
 const g=tex.getContext('2d'),W=tex.width
 let seed=25421;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647}
 g.fillStyle='#ce8751';g.fillRect(0,0,W,W)
 for(let i=0;i<W;i++){
  let l=Math.round(60+rnd()*13+5*sin(i/71)+4*sin(i/23))
  g.fillStyle='hsl('+(29+rnd()*3)+',62%,'+l+'%)';g.fillRect(i,0,1,W)
 }
 for(let j=0;j<3400;j++){
   let x=W*rnd(),y=W*rnd(),h=40+650*rnd()
   g.lineWidth=.3+rnd()*1.6;g.strokeStyle='rgba(95,48,20,'+(rnd()*.21)+')'
   g.beginPath();g.moveTo(x,y);g.bezierCurveTo(x+2,y+.25*h,x-1,y+h*.55,x,y+h);g.stroke()
 }
 g.translate(768,768);g.scale(1536/270,1536/270)
 function circle(r,c){g.beginPath();g.arc(0,0,r,0,PI*2);g.fillStyle=c;g.fill()}
 ;[[58,'#341e13'],[57.5,'#e2b475'],[57,'#492817'],[55.8,'#eac8a2'],[55.3,'#9f5931'],[54.3,'#2d2020']].forEach(([r,c])=>circle(r,c))
 for(let j=0;j<120;j++){
  g.rotate(PI/60);g.fillStyle=j%2?'#d69051':'#e9ce98'
  g.beginPath();g.moveTo(0,53.9);g.lineTo(1.15,51);g.lineTo(0,48.1);g.lineTo(-1.15,51);g.closePath();g.fill()
  g.fillStyle='#74442a';g.fillRect(-.46,50.4,.92,1.2)
 }
 ;[[48,'#d9a766'],[47.4,'#372828'],[46.4,'#edd39b'],[45.8,'#482917'],[45.1,'#d89c57'],[43,'#714221'],[42.1,'#19181c']].forEach(([r,c])=>circle(r,c))
 let gd=g.createRadialGradient(6,9,4,0,0,42);gd.addColorStop(0,'#292125');gd.addColorStop(1,'#0e0f14');circle(42,gd)
 const map=new T.CanvasTexture(tex);map.colorSpace=T.SRGBColorSpace;return map
}
function guitarInit(){
 music=group();const surface=new T.PlaneGeometry(270,270)
 let face=mesh(music,surface,paint(0xffffff,{map:rosette(),specular:0x181212,side:T.DoubleSide}),56,23.5,81)
 // Plane UV horizontal is +Y, vertical is -Z.
 face.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(V(0,1,0),V(0,0,-1),V(-1,0,0)))
 for(let s=0;s<6;s++){
   let y=-4+s*11
   if(s){
    cyl(music,48.5,y,40,[0,.42,.49,.41,.48,.61][s],216,paint(s<3?0xd7e2eb:0xe7b666,{specular:0xbebdbb,shininess:30}),16)
   }
   let shade=box(music,55.93,y+1,40,.05,s<3?.66:.87,200,paint(0x271811,{transparent:true,opacity:.26}))
 }
 singing=group(music);handLift=group(music);pluckArm=group(handLift)
 let o=arm.children.find(k=>k.geometry.attributes.position.count>350)
 pluckArm.add(o.clone());cyl(pluckArm,30,0,40,1.16,15,0x596a75)
 cyl(handLift,0,0,40,7.15,16,teal)
 let end=new T.Shape()
 end.moveTo(39.5,-7.4);end.lineTo(46.3,-6.7);end.quadraticCurveTo(50.1,-5.7,49.65,-4.05);end.lineTo(40,-3.1);end.closePath()
 let nail=new T.ExtrudeGeometry(end,{depth:4.7,bevelEnabled:true,bevelSegments:3,bevelThickness:.32,bevelSize:.28})
 mesh(pluckArm,nail,paint(0xf3ead4),0,0,37.65)
 for(let s of [-1,1])tube(pluckArm,[V(-24,s*18,40),V(16,s*18,40)],.54,s>0?red:blue)
}
function pluck(t){
 if(!music)guitarInit()
 rig.visible=false;music.visible=true
 let q=-.148,lift=7,y=0,env=0,kind='接近一弦',energy=.36,ring=0,plucked=0
 for(let j=0;j<notes.length;j++){
  let [on,e]=notes[j],rate=j===0?1.45:j===1?1.6:.44,dt=(t-on)/rate
  if(dt>=-1 && dt<1){
   energy=e
   let distance=1.1+2.1*e
   let before=ramp(dt,-.63,0)
   q=-.148+.141*ramp(dt,-1,-.63)+before*distance/48+.105*ramp(dt,0,.24)
   lift=7-7*ramp(dt,-1,-.66)+2.4*ramp(dt,-.085,0)+4.6*ramp(dt,0,.32)
   q=q+(-.148-q)*ramp(dt,.32,.96)
   if(dt<0)y=distance*before
   kind=dt<-.63?'接近一弦':dt<0?'推弦蓄力':dt<.18?'释放琴弦':dt<.38?'抬离弦面':'空中复位'
  }
  if(t>=on){
    let z=t-on
    env=(1.1+2.1*e)*Math.exp(-z*3.1);ring=2*PI*4.15*z
    plucked=j+1
    if(dt>=1&&j==notes.length-1){energy=e;kind='回到准备位置'}
  }
 }
 handLift.position.x=-lift;pluckArm.rotation.z=q
 clearGroup(singing)
 // Slow motion of the first few modes. String length 650 mm, pluck at 160 mm.
 let pts=[],released=0
 for(let i=0;i<=72;i++){
   let z=-70+220*i/72,dx=(z+120)/650,p=160/650
   let shape=dx<p?dx/p:(1-dx)/(1-p)
   let d=0
   for(let k=1;k<=14;k++)d+=2*sin(k*PI*p)*sin(k*PI*dx)*cos(k*ring)/(k*k*PI*PI*p*(1-p))
   pts.push(V(48.5,-4+y*shape+env*d,z))
 }
 tube(singing,pts,.40,paint(0xfffbdf,{specular:0xfffdec,shininess:29}),100,12)
 return {kind,energy,y,env,plucked,lift}
}
