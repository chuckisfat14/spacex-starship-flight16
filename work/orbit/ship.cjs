const fs=require('fs'),path=require('path');
const st=path.resolve(__dirname,'../studio'),qa=path.resolve(__dirname,'QA')
const [kind]=process.argv.slice(2);
const cfg=JSON.parse(fs.readFileSync(path.join(qa,'review.json')));
const cache={}
const meshes=[]
for(const obj of JSON.parse(fs.readFileSync(path.join(st,kind+'.json')))){
  const mesh=fs.readFileSync(path.join(st,'Flight16_Stack',kind,obj.name+'.mesh'));
  let nv=mesh.readUInt32LE(17),nf=mesh.readUInt32LE(21);
  const buf=new Uint8Array(mesh.byteLength-25);
  buf.set(mesh.subarray(25));
  const vertex=new Float32Array(buf.buffer,0,nv*10);
  const ids=new Uint32Array(buf.buffer,nv*40,nf*3);
  const key=obj.mat.replace(/^S43_/,'');
  if(!cache[key])cache[key]=fs.readFileSync(path.join(qa,key+'.raw'))
  const [cx,cy,cz]=obj.ctr
  for(let j=0;j<nv*10;j+=10){vertex[j]+=cx;vertex[j+1]+=cy;vertex[j+2]+=cz}
  meshes.push({vertex,ids,nv,nf,tex:cache[key],name:obj.name})
}
function draw({eye,C,rgbLight,light,spec,view,name}){
  const W=cfg.w,H=cfg.h,N=W*H;
  const d=new Float32Array(N).fill(1e6)
  const out=Buffer.alloc(N*4),idx=new Uint16Array(N);
  const f=H/2/Math.tan(view*Math.PI/360)
  const [R,U,F]=C
  const [ex,ey,ez]=eye
  const [lx,ly,lz]=light
  const nearest={}
  let hits=0,tri=0,meshIdx=0;
  for(const {vertex:V,ids,nv,nf,tex} of meshes){
    meshIdx++
    const verts=new Float32Array(nv*3)
    for(let v=0;v<nv;v++){
      let i=v*10
      const x=V[i]-ex,y=V[i+1]-ey,z=V[i+2]-ez
      const Z=F[0]*x+F[1]*y+F[2]*z
      verts[v*3]=W/2+f*(R[0]*x+R[1]*y+R[2]*z)/Z
      verts[v*3+1]=H/2-f*(U[0]*x+U[1]*y+U[2]*z)/Z
      verts[v*3+2]=Z
    }
    for(let i=0;i<nf*3;i+=3){
      const a=ids[i]*3,b=ids[i+1]*3,c=ids[i+2]*3
      const za=verts[a+2],zb=verts[b+2],zc=verts[c+2]
      if(za<.13||zb<.13||zc<.13)continue
      const ax=verts[a],ay=verts[a+1],bx=verts[b],by=verts[b+1],cx=verts[c],cy=verts[c+1];
      const x0=Math.max(0,Math.ceil(Math.min(ax,bx,cx))),x1=Math.min(W-1,Math.floor(Math.max(ax,bx,cx)));
      if(x0>x1)continue
      const y0=Math.max(0,Math.ceil(Math.min(ay,by,cy))),y1=Math.min(H-1,Math.floor(Math.max(ay,by,cy)));
      if(y0>y1)continue
      const inv=1/((by-cy)*(ax-cx)+(cx-bx)*(ay-cy))
      if(!Number.isFinite(inv))continue
      const ia=ids[i]*10,ib=ids[i+1]*10,ic=ids[i+2]*10
      tri++
      for(let y=y0;y<=y1;y++)
      for(let x=x0;x<=x1;x++){
        let wa=((by-cy)*(x-cx)+(cx-bx)*(y-cy))*inv;
        if(wa<-.000001)continue
        let wb=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))*inv;
        if(wb<-.000001||wb+wa>1.000001)continue
        let wc=1-wa-wb;
        let z=1/(wa/za+wb/zb+wc/zc);
        let k=y*W+x;
        if(z>d[k])continue
        d[k]=z;idx[k]=meshIdx;
        wa*=z/za;wb*=z/zb;wc*=z/zc;
        let nx=(wa*V[ia+3]+wb*V[ib+3]+wc*V[ic+3]),ny=(wa*V[ia+4]+wb*V[ib+4]+wc*V[ic+4]),nz=(wa*V[ia+5]+wb*V[ib+5]+wc*V[ic+5])
        let u=(wa*V[ia+6]+wb*V[ib+6]+wc*V[ic+6]),v=(wa*V[ia+7]+wb*V[ib+7]+wc*V[ic+7])
        let color=((Math.floor(v*512)&511)*512+(Math.floor(u*512)&511))*3
        const light=(nx*lx+ny*ly+nz*lz),facing=Math.abs(nx*F[0]+ny*F[1]+nz*F[2])
        const rim=Math.pow(1-Math.min(1,facing),3);
        const diff=.48+Math.max(0,light)*.85*spec;
        for(let c=0;c<3;c++)out[k*4+c]=Math.min(255,tex[color+c]*diff*rgbLight[c]+rim*44);
        out[k*4+3]=255
      }
    }
  }
  for(let i=0;i<N;i++)if(idx[i]){
    let n=meshes[idx[i]-1].name
    nearest[n]=(nearest[n]||0)+1
    hits++
  }
  const top=Object.entries(nearest).sort((a,b)=>b[1]-a[1]).slice(0,3).map(i=>i[0].replace(/^S43_/,'')+' '+(i[1]/N*100).toFixed(1));
  console.log(name,'coverage',(hits/N*100).toFixed(1)+'%',top.join(', '))
  fs.writeFileSync(path.join(qa,name+'.raw'),out)
}
for(const f of cfg.frames)draw(f)
