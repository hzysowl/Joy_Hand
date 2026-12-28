// Deterministic soundtrack. Lead voice is a modal synthesis of an open nylon E4.
// Its amplitude and upper partials change with pluck strength. No recorded samples.
const notes=[[2.15,.36],[5.60,.98],[7.50,.56],[8.45,.3],[9.40,.85]]
function makeSound(){
 const fs=44100,out=new Float32Array(fs*40),tau=2*Math.PI
 let seed=9;function noise(){seed=(seed*48271)%2147483647;return seed/1073741823-1}
 function partial(start,freq,gain,decay,attack,duration,phase=0){
   const n0=Math.round(start*fs),size=Math.min(out.length-n0,Math.floor(fs*duration))
   let env=gain,s=0,d=Math.exp(-1/(fs*decay)),a=1-Math.exp(-1/(fs*attack)),w=tau*freq/fs
   for(let i=0;i<size;i++){
     s+=a*(1-s);out[i+n0]+=Math.sin(w*i+phase)*env*s*Math.min(1,(size-i)/(.09*fs));env*=d
   }
 }
 // A quiet electronic motif separates the chapters. It ends before the first pluck.
 for(let [time,base] of [[0,146.832],[5,110],[11,123.471],[18,97.999],[23,146.832]]){
   for(let f of [1,1.5,2.25]){
     partial(time,base*f,.026/f,2.8,.45,Math.min(5.7,29.2-time))
     partial(time,base*f*1.004,.016/f,2.3,.6,Math.min(5.7,29.2-time))
   }
   for(let [j,r] of [4,4.5,6,3].entries()){
     partial(time+.12+j*.44,r*base,.026,.63,.016,2.4)
     partial(time+.12+j*.44,r*base*2.009,.005,.27,.02,1.4)
   }
 }
 for(let [on,v] of notes){
   let amp=.38*v**.81
   for(let k=1;k<=22;k++){
     let f=329.62756*k*Math.sqrt(1+0.000016*k*k)
     let h=Math.sin(Math.PI*k*.246)*Math.sin(Math.PI*k*.139)/(k**1.42)
     partial(29+on,f,amp*3.1*h*Math.exp(-(1-v)*.13*(k-1)),1.1/(1+.21*k),.0019,2.1,.36*k)
     if(k<=3)partial(29+on+.023,f*1.0019,amp*h*.43,.7,.013,1.6)
   }
   for(let f of [102,196,235,421])partial(29+on,f,.036*v,.076,.002,.38)
   let p=0,y=0
   for(let i=0;i<3900;i++){
     p+=.34*(noise()-p); y+=.07*(p-y)
     out[Math.round((29+on)*fs)+i]+=(p-y)*v*.17*Math.exp(-i/602)
   }
 }
 for(let i=0;i<out.length;i++)out[i]*=Math.min(1,(out.length-i)/8500)
 return out
}
if(typeof window=='undefined')process.stdout.write(Buffer.from(makeSound().buffer))
