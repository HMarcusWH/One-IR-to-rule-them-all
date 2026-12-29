// Real-cepstrum FIR designer. All arrays are local, with no imported calculator or server.
const N=65536, sr=44100, fill=n=>new Float64Array(n);
const cos=fill(N/2),sin=fill(N/2),rev=new Uint32Array(N);
for(let i=0;i<N/2;i++){cos[i]=Math.cos(2*Math.PI*i/N);sin[i]=Math.sin(2*Math.PI*i/N)}
for(let i=1;i<N;i++)rev[i]=(rev[i>>>1]>>>1)|((i&1)<<15);
function fft(r,j,inv){
 for(let i=1;i<N;i++){
  const k=rev[i];if(i<k){let a=r[k],b=j[k];r[k]=r[i];j[k]=j[i];r[i]=a;j[i]=b}
 }
 for(let w=1;w<N;w*=2){
  let step=N/(2*w);
  for(let block=0;block<N;block+=2*w)for(let k=0;k<w;k++){
    let p=block+k,q=p+w,c=cos[k*step],s=(inv?1:-1)*sin[k*step];
    let a=c*r[q]-s*j[q],b=s*r[q]+c*j[q];
    r[q]=r[p]-a;j[q]=j[p]-b;r[p]+=a;j[p]+=b
  }
 }
 if(inv)for(let k=0;k<N;k++){r[k]/=N;j[k]/=N}
}
const mean=v=>v.reduce((a,b)=>a+b,0)/v.length;
const center=v=>{const m=mean(v);return v.map(x=>x-m)};

function render(y){
 const bands=y.length,stride=bands/25,len=bands===25?8192:16384;
 const edge=Array.from({length:bands+1},(_,k)=>Math.ceil(1000*2**((k/stride-15.5)/3)*N/sr));
 const goal=center(y),v=goal.slice(),r=fill(N),j=fill(N);let best=Infinity,pcm;
 for(let it=0;it<(bands===25?14:24);it++){
  j.fill(0);
  for(let k=0;k<=N/2;k++){
   let f=k*sr/N,a=Math.max(0,Math.min(bands-1,stride*(3*Math.log2(Math.max(1,f)/1000)+15.5)-.5)),i=Math.min(bands-2,Math.floor(a));
   let db=v[i]+(a-i)*(v[i+1]-v[i])-Math.max(0,(f-9000)/(sr/2-9000))*50-Math.max(0,(27-f)/27)*25;
   r[k]=db*Math.LN10/20;if(k>0)r[N-k]=r[k]
  }
  fft(r,j,true);j.fill(0);for(let i=1;i<N/2;i++){r[i]*=2;r[N-i]=0}
  fft(r,j,false);for(let i=0;i<N;i++){const m=Math.exp(r[i]);r[i]=m*Math.cos(j[i]);j[i]=m*Math.sin(j[i])}
  fft(r,j,true);j.fill(0);r.fill(0,len);let peak=0;
  for(let i=0;i<len;i++){if(i>=len-512)r[i]*=.5+.5*Math.cos(Math.PI*(i-len+512)/511);peak=Math.max(peak,Math.abs(r[i]))}
  const out=new Int32Array(len);
  for(let i=0;i<len;i++)r[i]=out[i]=Math.round(0.9*8388608*r[i]/peak);
  fft(r,j,false);
  const a=center(goal.map((v,k)=>{let p=0;for(let i=edge[k];i<edge[k+1];i++)p+=r[i]**2+j[i]**2;return 10*Math.log10(p/(edge[k+1]-edge[k]))}));
  const e=goal.map((g,i)=>g-a[i]),rmse=Math.sqrt(mean(e.map(x=>x*x)));
  if(rmse<best){best=rmse;pcm=out}
  if(best<.001)break;
  e.forEach((v0,k)=>v[k]+=Math.min(8,Math.max(-8,v0*1.15)))
 }
 if(!pcm)throw Error('Filter synthesis failed');
 const b=new ArrayBuffer(44+len*3),d=new DataView(b);
 const word=(i,w)=>d.setUint16(i,w,true),four=(i,w)=>d.setUint32(i,w,true),str=(i,s)=>[...s].forEach((a,k)=>d.setUint8(i+k,a.charCodeAt(0)));
 str(0,'RIFF');four(4,b.byteLength-8);str(8,'WAVEfmt ');four(16,16);word(20,1);word(22,1);four(24,sr);four(28,sr*3);word(32,3);word(34,24);str(36,'data');four(40,len*3);
 for(let i=0;i<len;i++)for(let q=0;q<3;q++)d.setUint8(44+i*3+q,pcm[i]>>>(8*q));
 return {b,best};
}
