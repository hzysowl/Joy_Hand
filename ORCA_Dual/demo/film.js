const elem=id=>document.getElementById(id), canvas=elem('film'),ctx=canvas.getContext('2d')
const arg=new URLSearchParams(window.frameArgs||location.search),recording=arg.has('capture')
const ratio=Number(arg.get("width")||1440)/1440
canvas.width=1440*ratio;canvas.height=810*ratio
ctx.scale(ratio,ratio)
const mint='#75ebc4',white='#f2f6f7',muted='#a8c0cf',dim='#698292',cA='#ff806c',cB='#65baff',amber='#ffcc72'
const clamp=x=>Math.min(1,Math.max(0,x)),ease=x=>clamp(x)**2*(3-2*clamp(x))
const ramp=(t,a,b)=>ease((t-a)/(b-a))
const stops=[0,5,11,18,23,29,40]
const chapters=['总装','差动','刚度','材料','人工肌肉','拨弦']
const chapterAt=t=>Math.min(5,Math.max(0,stops.findLastIndex(d=>d<=t)))
const font='"Noto Sans CJK SC","PingFang SC","Microsoft Yahei",sans-serif'
function txt(s,x,y,size,color=white,weight=500,align='left'){
 ctx.fillStyle=color;ctx.font=weight+' '+size+'px Arial, '+font;ctx.textAlign=align;ctx.textBaseline='middle';ctx.fillText(s,x,y)
}
function line(pts,c,w=1,dash=[]){
 ctx.beginPath();ctx.strokeStyle=c;ctx.lineWidth=w;ctx.setLineDash(dash)
 pts.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y))
 ctx.stroke();ctx.setLineDash([])
}
function dot(x,y,r,c){ctx.beginPath();ctx.fillStyle=c;ctx.arc(x,y,r,0,2*PI);ctx.fill()}
function rect(x,y,w,h,c,r=0){ctx.fillStyle=c;ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fill()}
function grad(x1,y1,x2,y2,colors){let g=ctx.createLinearGradient(x1,y1,x2,y2);colors.forEach((c,i)=>g.addColorStop(i/(colors.length-1),c));return g}
function header(k){
 for(let j=0;j<4;j++)rect(55+8*j,43-[12,22,28,18][j]/2,4,[12,22,28,18][j],mint,2)
 txt('JOY  HAND',102,44,22,white,700)
 txt('0.2',244,44,21,mint,600);line([[302,34],[302,54]],dim,1)
 txt(k===5?'后续目标  /  增设独立抬离轴':k===4?'结构构想  /  未集成':k===3?'材料实验  /  假设工况':'虚拟样机  /  理想模型',324,44,19,muted)
 for(let i=0;i<6;i++)rect(1085+37*i,42,28,4,i==k?mint:i<k?'#51766e':'#36505f',2)
 txt('0'+(k+1)+' / 06',1385,44,20,white,600,'right')
}
function title(a,b=''){txt(a,54,113,40,white,700);if(b)txt(b,56,175,23,muted)}
function foot(a,b=''){
 rect(0,691,1440,119,grad(0,691,0,810,['#08121b00','#08121bef','#08121b']))
 line([[55,728],[1385,728]],'#66839662')
 txt(a,55,767,23,white,500);txt(b,1385,767,19,muted,500,'right')
}
function bg(){
 let g=ctx.createRadialGradient(800,380,40,800,380,920)
 g.addColorStop(0,'#203744');g.addColorStop(1,'#08131c');rect(0,0,1440,810,g)
}
function intro(t){
 let s=ramp(t,0,5),q=rad*1.9*sin(t*1.56),c=1.8*ramp(t,0,4.4)
 wind(q,c,18*sin(q),{},0)
 let P=renderAt([0,0,1440,810],455-18*s,[-99,0,28],[-.185+.35*s,-1,1.18+.27*s])
 header(0);title('一根手指，两条肌腱')
 let tags=[[-222,26,43,140,201,'A  卷轮',cA],[-222,-26,43,150,619,'B  卷轮',cB],[-163,49,48,540,178,'双路测力',white],[-85,-18,43,819,646,'分段弹簧',white],[0,0,62,1220,175,'关节角度计',mint]]
 for(let [x,y,z,u,v,l,col] of tags){
  let [a,b]=P(x,y,z),dy=Math.sign(b-v)
  line([[a,b],[a,v+dy*36],[u,v+dy*14]],col,1.4)
  dot(a,b,4,col);rect(u-75,v-18,150,36,'#0a1723ea',18);txt(l,u,v,19,col,600,'center')
 }
 foot('两只舵机分别收放一条腱，控制同一个指间关节。','ORCA Base v2  ·  Joy Hand 改制')
}
function viewport(rect,span,tar,view,up){
 let [x,y,w,h]=rect;ctx.save();ctx.beginPath();ctx.roundRect(x,y,w,h,17);ctx.clip()
 let P=renderAt(rect,span,tar,view,up)
 ctx.restore()
 ctx.strokeStyle='#8eb0c244';ctx.lineWidth=1;ctx.stroke()
 return P
}
function signed(x,n=2){let k=Math.abs(x).toFixed(n);return (Number(k)==0?'':x<0?'−':'+')+k}
function channel(x,y,w,d,name,color,scale){
 txt(name,x,y,23,color,600);txt(signed(d)+' mm',x+w,y,27,white,600,'right')
 rect(x,y+37,w,7,'#36505e',4);rect(x+w*.5+Math.min(d,0)*scale,y+37,abs(d)*scale+.1,7,color,4)
 line([[x+w/2,y+32],[x+w/2,y+49]],muted,2)
}
function tick(x,y,w,val,max,c){
 for(let i=-10;i<=10;i++){
  let dx=x+w*(i+10)/20
  line([[dx,y-4],[dx,y+(i%5?4:10)]],i?'#7d97a9':white,i?1:2)
 }
 let u=val/max*w/2
 rect(Math.min(x+w/2,x+w/2+u),y-1,Math.abs(u)+.1,2,c)
 dot(x+w/2+u,y,8,c);dot(x+w/2+u,y,3,'#102731')
}
function angleOverlay(P,q,c,force=0){
 let [x,y]=P(0,0,48),[u,v]=P(60,0,48),[a,b]=P(60*cos(q),60*sin(q),48)
 line([[x,y],[u,v]],'#f0f9ffbc',2,[6,6]);line([[x,y],[a,b]],c,2)
 dot(x,y,8,'#0e202a');dot(x,y,4,c);dot(a,b,5,c)
 if(force>.001){
   let [px,py]=P(30*cos(q),30*sin(q),48)
   let z=py-24-force*300
   line([[px,py],[px,z],[px-7,z+10],[px,z],[px+7,z+10]],white,3)
   dot(px,py,5,white);txt(force.toFixed(2)+' N',px+15,z,18,white,700)
 }
}
function steer(t){
 let r=2*ramp(t,.1,1.5)-4*ramp(t,2,4)+2*ramp(t,4.7,5.95),q=r*rad,d=18*sin(q)
 wind(q,0,d,{hide:true},0)
 let P=viewport([530,148,854,537],142,[-6,0,40],[.03,-.35,1])
 angleOverlay(P,q,mint)
 header(1);title('一侧收线，另一侧放线')
 txt('指间关节  /  PIP',57,230,22,muted)
 txt(signed(r)+'°',53,310,76,mint,700)
 tick(59,389,395,r,2,mint)
 txt('−2°',57,424,17,muted);txt('0°',259,424,17,muted,500,'center');txt('+2°',457,424,17,muted,500,'right')
 channel(57,501,400,d,'A   红腱',cA,299)
 channel(57,597,400,-d,'B   蓝腱',cB,299)
 foot('两边各收放约 0.63 mm，关节转动约 2°。','俯视特写  ·  隐去角度计桥板')
}
function stiffness(t){
 let F=.25*(ramp(t,.5,2.5)-ramp(t,5.1,6.65))
 header(2);title('施加相同的侧向力，哪一侧更容易弯？')
 for(let i=0;i<2;i++){
  let x=56+i*687,k=i?.6804:.2268,q=asin(.030*F/k),c=i?mint:amber
  wind(q,i?4:0,0,{hide:true},0)
  let P=viewport([x,230,641,318],134,[-7,0,40],[.001,-.11,1])
  angleOverlay(P,q,c,F)
  txt(i?'高预紧   /   双簧受力':'低预紧   /   主簧受力',x,190,25,c,700)
  txt(i?'每侧初始 3.50 N':'每侧初始 0.70 N',x+637,190,20,muted,500,'right')
  txt((q/rad).toFixed(2)+'°',x+4,617,56,c,700);txt('偏转角',x+7,669,19,muted)
  tick(x+202,618,420,q/rad,2,c)
  for(let j of [-1,0,1])txt(j==0?'0°':j>0?'+2°':'−2°',x+412+210*j,662,17,muted,500,'center')
 }
 foot('锁定卷轮位置。副簧参与后，模型预测偏转角降至约三分之一。','力臂 30 mm   /   最大载荷 0.25 N')
}
function creep(t){
 let u=ramp(t,.25,3.2),a=.2*u,q=-asin(a/36)
 wind(q,0,0,{hide:true},a)
 let P=viewport([534,146,850,540],147,[-11,0,40],[.08,-.36,1])
 angleOverlay(P,q,cA)
 header(3);title('如果一条腱多伸长了 0.20 mm')
 txt('假设 A 腱残余伸长',58,219,23,cA,600)
 txt(a.toFixed(2)+' mm',55,288,54,white,700)
 txt('空载零位漂移',58,397,22,muted);txt(signed(q/rad)+'°',54,464,62,amber,700)
 tick(63,566,387,q/rad,.4,amber)
 txt('−0.4°',60,607,18,muted);txt('机械零位',258,607,18,muted,500,'center');txt('+0.4°',450,607,18,muted,500,'right')
 foot('更换线材后，用同样的预紧和循环次数，比较卸载后的零位。','假设伸长量  ·  无实测材料排名')
}
function hybrid(t){
 let u=ramp(t,.4,3.6),gap=4-2*u,tension=1.05+.7*Math.max(0,3-gap)
 wind(0,1,0,{sma:true,gap},0)
 let P=viewport([499,144,885,541],99,[-89,0,40],[.04,-.65,1])
 let [x,y]=P(-114,21,42)
 line([[x,y],[x+55,y-53],[x+199,y-53]],cA,2)
 dot(x,y,5,cA);rect(x+50,y-74,235,39,'#0b1a25e6',9);txt('镍钛调节段  ·  概念',x+67,y-54,20,cA,600)
 header(4);title('让人工肌肉调节副簧')
 txt('保持两侧伸长 3 mm',56,216,23,muted)
 txt('副簧介入点',56,288,22,cA,600)
 txt(gap.toFixed(2)+' mm',53,352,53,white,700)
 txt('每侧理论张力',56,459,22,muted)
 txt(tension.toFixed(2)+' N',53,528,53,mint,700)
 rect(57,604,374,7,'#304c59',4);rect(57,604,374*tension/1.75,7,mint,4)
 txt(gap<3?'双簧共同受力':'主簧单独受力',57,655,20,amber)
 foot('设想用镍钛丝慢速调节副簧空程，保留电机负责快速动作。','仅示意等效行程  ·  未模拟热响应')
}
function guitar(t){
 let a=pluck(t)
 let P=viewport([508,147,874,539],92,[41,4,40],[-.79,-.25,1],[-1,.22,0])
 header(5);title('下一步，让它拨响古典吉他')
 txt('一弦空弦   /   E4',56,210,24,muted)
 txt(a.kind,54,288,49,white,700)
 let phases=['推弦','释放','抬离','复位'],active=['推弦蓄力','释放琴弦','抬离弦面','空中复位'].indexOf(a.kind)
 for(let i=0;i<4;i++){
  rect(59+i*97,358,85,5,i===active?mint:'#44616f',3)
  txt(phases[i],101+i*97,396,19,i===active?mint:muted,600,'center')
 }
 let val=t<3.6?'轻拨':t<6.75?'重拨':'连续拨弦'
 txt(val,56,486,27,amber,700);txt(String(a.plucked)+' / 5',427,487,20,muted,600,'right')
 let wave=[]
 for(let i=0;i<=370;i++){
   let amp=.1
   for(let [on,e] of notes)if(t>=on)amp+=e*56*Math.exp(-(t-on)*1.95)
   let x=i/370
   wave.push([59+i,584+amp*sin(x*PI)*(sin(x*PI*18+t*14)+.36*sin(x*PI*36+t*14))])
 }
 line([[56,584],[432,584]],'#5d767f8a',1);line(wave,amber,2)
 txt('合成琴声   ·   弦振慢放示意',56,660,19,muted)
 foot('增加抬离轴后，指尖可以越过琴弦复位，避免回程再次碰弦。','动作构想   /   非实物录音')
}
function draw(t){
 bg();rig.visible=true;if(music)music.visible=false
 let k=chapterAt(t)
 ;[intro,steer,stiffness,creep,hybrid,guitar][k](t-stops[k])
}
window.pose=async t=>{await ready;draw(t);return canvas.toDataURL('image/jpeg',.94).split(',')[1]}
// A chapter's manual control moves to the matching point on its quasi-static ramp.
function viewer(){
 const play=elem('toggle'),seek=elem('seek'),sound=elem('vol'),bar=elem('nav'),knob=elem('knob')
 const lab=[null,['手动调节关节角',-2,2,'°',9,7],['手动施加侧向力',0,.25,' N',11.5,13.5],['假设单侧永久伸长',0,.2,' mm',18.25,21.2],['副簧介入点',2,4,' mm',26.6,23.4],null]
 const buttons=chapters.map((n,i)=>{
    let b=document.createElement('button');bar.appendChild(b);b.textContent='0'+(i+1)+' '+n
    b.onclick=()=>{jump(stops[i]);run(true)};return b
 })
 let t=0,start=0,running=false,raf,ac,source,buffer,enabled=false
 function hush(){if(source){source.stop();source=null}}
 function sync(){
  hush()
  if(!enabled||!running||t>=40)return
  if(!ac){ac=new AudioContext();buffer=ac.createBuffer(1,44100*40,44100);buffer.copyToChannel(makeSound(),0)}
  ac.resume();source=ac.createBufferSource();source.buffer=buffer;source.connect(ac.destination);source.start(0,t)
 }
 function now(){
   let k=chapterAt(t)
   draw(t)
   seek.value=t;elem('clock').textContent='0:'+Math.floor(t).toString().padStart(2,'0')+' / 0:40'
   buttons.forEach((b,i)=>b.setAttribute('aria-current',k===i))
   elem('lab').style.display=lab[k]?'flex':'none'
   if(lab[k]){
    let [text,l,h,unit]=lab[k]
    let r=t-stops[k],v=[0,2*ramp(r,.1,1.5)-4*ramp(r,2,4)+2*ramp(r,4.7,5.95),.25*(ramp(r,.5,2.5)-ramp(r,5.1,6.65)),.2*ramp(r,.25,3.2),4-2*ramp(r,.4,3.6)][k]
    knob.value=(v-l)/(h-l);elem('prompt').textContent=text;elem('amount').textContent=v.toFixed(2)+unit
   }
 }
 function frame(stamp){
  if(!running)return
  t=Math.min(40,Math.max(0,(stamp-start)*.001));now()
  if(t>=40)run(false);else raf=requestAnimationFrame(frame)
 }
 function run(flag){
  cancelAnimationFrame(raf);running=flag
  if(flag&&t>=40)t=0
  sync();start=performance.now()-t*1000
  play.textContent=flag?'暂停':t>=40?'重播':'播放'
  if(flag)raf=requestAnimationFrame(frame)
 }
 function jump(v){run(false);t=v;now()}
 sound.onclick=()=>{enabled=!enabled;sync();sound.textContent=enabled?'静音':'开启声音';if(enabled&&!running)run(true)}
 knob.oninput=()=>{
  let [,,,,a,b]=lab[chapterAt(t)]
  let r=.5-Math.sin(Math.asin(1-2*Number(knob.value))/3)
  jump(a+(b-a)*r)
 }
 seek.oninput=()=>jump(+seek.value)
 canvas.onclick=play.onclick=()=>run(!running)
 elem('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.querySelector('main').requestFullscreen?.()
 window.addEventListener('keydown',e=>{if(e.code=='Space'&&e.target.tagName!=='BUTTON'){e.preventDefault();run(!running)}})
 document.addEventListener('visibilitychange',()=>{if(document.hidden)run(false)})
 now();if(!matchMedia('(prefers-reduced-motion: reduce)').matches)run(true)
}
if(!recording)ready.then(viewer)
