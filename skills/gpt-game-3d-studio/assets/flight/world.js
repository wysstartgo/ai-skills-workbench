// The astronomical clock. Circular metalwork is turned from radial profiles.
// Repeated mechanisms share their vertex buffers, including small components.
function createOrrery(T,scene){
  const PI=Math.PI,TAU=2*PI,s=Math.sin,c=Math.cos, V=T.Vector3
  const gilt=0xedb568,edge=0xffd998,bronze=0xad6030,patina=0x327172,
        recess=0x422437,navy=0x19314d,blue=0x12223b,jade=0x13b7b0,ink=0x0b1628
  // Brushed lacquer, scratches and local oxidation share a periodic relief map.
  function lacquer(){
    const tile=document.createElement('canvas'),N=512
    tile.width=tile.height=N
    const ctx=tile.getContext('2d'),buf=ctx.createImageData(N,N)
    let seed=119
    const noise=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
    for(let i=0;i<N;i++){
      const v=i*TAU/N
      const streak=5*noise()+7*s(v*117)
      for(let j=0;j<N;j++){
        const u=j*TAU/N
        const stripe=s(v*7+u*2+s(u*6+v*2))+s(u*19-v*8+s(v*9))+s(u*53+v*37)
        const value=199+streak+stripe*6.8+noise()*39-(noise()<.015?70:0)
        const off=(i*N+j)*4
        buf.data[off]=value;buf.data[off+1]=value+2;buf.data[off+2]=value+2;buf.data[off+3]=255
      }
    }
    ctx.putImageData(buf,0,0)
    for(let i=0;i<2000;i++){
      ctx.strokeStyle=i%2?'#40250933':'#fffadb33'
      ctx.lineWidth=.2+noise()*.52
      const x=noise()*N,y=noise()*N
      ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x+2+noise()*60,y+noise()*1.9);ctx.stroke()
    }
    const tx=new T.CanvasTexture(tile);tx.colorSpace=T.SRGBColorSpace
    tx.wrapS=tx.wrapT=T.RepeatWrapping;tx.anisotropy=4
    return tx
  }
  const relief=lacquer()
  const surf=new T.MeshStandardMaterial({vertexColors:true,metalness:.71,roughness:.44,map:relief,roughnessMap:relief,bumpMap:relief,bumpScale:.036,side:T.DoubleSide})
  let seed=119
  const rng=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
  const parts=[],movers=[],geos=new Map(),swatches=new Map()
  function tint(col){
    if(!swatches.has(col))swatches.set(col, new T.Color(col))
    return swatches.get(col)
  }
  function stock(id,fn){if(!geos.has(id))geos.set(id,fn());return geos.get(id)}
  const cube=stock('b',()=>new T.BoxGeometry()), marble=stock('o',()=>new T.IcosahedronGeometry(1,0))
  function group(parent,x=0,y=0,z=0){
    const g=new T.Group();g.position.set(x,y,z);parent.add(g);return g
  }
  function mesh(parent,g,m){const obj=new T.Mesh(g,m);parent.add(obj);return obj}
  function rotor(obj,speed,offset=0){movers.push({obj,speed,offset});return obj}
  // A single draw for each rigid assembly.
  function forge(fn){
    const pos=[],nrm=[],clr=[],idx=[]
    const tmp=new V(),n=new V(),rot=new T.Quaternion(),m=new T.Matrix4(),nm=new T.Matrix3()
    function add(g,col,x=0,y=0,z=0,w=1,h=1,d=1,a=0,b=0,f=0){
      const base=pos.length/3, p=g.attributes.position,q=g.attributes.normal,co=tint(col)
      rot.setFromEuler(new T.Euler(b,f,a,'ZXY'))
      m.compose(new V(x,y,z),rot,new V(w,h,d));nm.getNormalMatrix(m)
      for(let j=0;j<p.count;j++){
        tmp.fromBufferAttribute(p,j).applyMatrix4(m);n.fromBufferAttribute(q,j).applyMatrix3(nm)
        pos.push(tmp.x,tmp.y,tmp.z);nrm.push(n.x,n.y,n.z);clr.push(co.r,co.g,co.b)
      }
      if(g.index){for(const i of g.index.array)idx.push(i+base)}
      else for(let j=0;j<p.count;j++)idx.push(base+j)
    }
    const bar=(a,r,z,len,w,d,col)=>add(cube,col,c(a)*r,s(a)*r,z,len,w,d,a)
    const gem=(a,r,z,rx,ry,rz,col)=>add(marble,col,c(a)*r,s(a)*r,z,rx,ry,rz,a)
    // An open or complete annulus with turned bevels and recessed trim.
    function rim(r,w,z,d,col,count=64,start=0,arc=TAU){
      const b=Math.min(w,d)*.24, j=r-w/2,k=r+w/2,l=z-d/2,h=z+d/2, M=tint(col)
      const profile=[[j+b,h],[j,h-b],[j,l+b],[j+b,l],[k-b,l],[k,l+b],[k,h-b],[k-b,h],[j+b,h]]
      for(let row=0;row<8;row++){
        let [r0,z0]=profile[row],[r1,z1]=profile[row+1]
        const scale=Math.hypot(r1-r0,z1-z0),nr=(z1-z0)/scale,nz=(r0-r1)/scale,base=pos.length/3
        for(let i=0;i<=count;i++){
          const a=start+i*arc/count,cs=c(a),ss=s(a)
          pos.push(r0*cs,r0*ss,z0,r1*cs,r1*ss,z1)
          for(let j=0;j<2;j++){nrm.push(nr*cs,nr*ss,nz);clr.push(M.r,M.g,M.b)}
          if(i){const v=base+2*i;idx.push(v-2,v,v+1,v-2,v+1,v-1)}
        }
      }
    }
    function wire(pts,r,col,n=14){
      add(new T.TubeGeometry(new T.CatmullRomCurve3(pts),n,r,5,false),col)
    }
    fn({add,bar,gem,rim,wire})
    const out=new T.BufferGeometry()
    for(const [name,arr] of [['position',pos],['normal',nrm],['color',clr]])out.setAttribute(name,new T.Float32BufferAttribute(arr,3))
    out.setIndex(idx);out.computeBoundingSphere()
    const uv=[],f=3/Math.min(14,out.boundingSphere.radius)
    for(let i=0;i<pos.length;i+=3)uv.push((pos[i]+.47*pos[i+2])*f,(pos[i+1]+.29*pos[i+2])*f)
    out.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
    return out
  }
  // Silk-screened enamel, golden zodiac paths and two scales of graduations.
  function dial(variant){
    const img=document.createElement('canvas'),N=variant===0?1536:1024
    img.width=img.height=N
    const ctx=img.getContext('2d')
    ctx.translate(N/2,N/2);ctx.scale(N/1000,N/1000)
    const ring=(r,col,w=1)=>{ctx.beginPath();ctx.arc(0,0,r,0,TAU);ctx.lineWidth=w;ctx.strokeStyle=col;ctx.stroke()}
    const env=ctx.createRadialGradient(0,0,230,0,0,502)
    const bg=variant===1?['#211833','#63487b','#372955']:variant===2?['#432039','#8e3f29','#50242b']:['#080e20','#152861','#08204a']
    env.addColorStop(0,bg[0]);env.addColorStop(.64,bg[1]);env.addColorStop(1,bg[2])
    ctx.fillStyle=env;ctx.fillRect(-500,-500,1000,1000)
    for(let i=0;i<3800;i++){
      const a=i*2.39,r=84+rng()*412
      ctx.fillStyle=i%3?'#ffe9bd99':'#080a2099';ctx.fillRect(c(a)*r,s(a)*r,1+rng(),1+rng())
    }
    for(let i=0;i<12;i++){
      ctx.save();ctx.rotate(i*PI/6)
      const points=[[0,-148],[23,-178],[-6,-192],[-30,-222],[9,-247],[36,-267],[-15,-310]]
      ctx.strokeStyle='#e7b471c4';ctx.lineWidth=1.35;ctx.beginPath()
      for(let [x,y] of points)ctx.lineTo(x,y)
      ctx.stroke()
      for(let [x,y] of points){
        ctx.fillStyle='#ffedad';ctx.beginPath();ctx.arc(x,y,2.4,0,TAU);ctx.fill()
      }
      ctx.restore()
    }
    for(let i=0;i<8;i++){
      ctx.save();ctx.rotate(i*PI/4);ctx.translate(0,-130);ring(352,'#ffd99166',1.45);ctx.restore()
    }
    for(const r of [241,260,271,295,312,371,377,456,463,488,493])ring(r,'#ebc073',r===377||r===488?4:1.55)
    for(let i=0;i<240;i++){
      ctx.save();ctx.rotate(i*TAU/240)
      ctx.fillStyle='#ffe2a0'
      const w=i%20?i%4?1:2.5:5
      ctx.fillRect(-w/2,-486,w,i%4?10:21)
      if(i%4===0){
        ctx.fillRect(-1.3,-310,2.6,13)
        const x=i%20===0?9:2
        ctx.beginPath();ctx.arc(0,-345,x,0,TAU);ctx.fill()
        if(x>2){
          ctx.fillStyle='#10172e';ctx.beginPath();ctx.arc(0,-345,x-3,0,TAU);ctx.fill()
        }
      }
      if(!variant&&i%20===0){
        ctx.fillStyle='#ffe6aa';ctx.shadowColor='#080c22';ctx.shadowBlur=6;ctx.textAlign='center'
        ctx.font='bold 73px Georgia,serif';ctx.fillText('XII I II III IV V VI VII VIII IX X XI'.split(' ')[i/20],0,-393,160)
      }else if(variant&&i%10===0){
        ctx.translate(0,-414)
        for(let k=0;k<8;k++){ctx.rotate(PI/4);ctx.beginPath();ctx.moveTo(-5,0);ctx.lineTo(0,k%2?-13:-31);ctx.lineTo(5,0);ctx.fill()}
      }
      ctx.restore()
    }
    const tx=new T.CanvasTexture(img);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4
    return new T.MeshStandardMaterial({map:tx,emissiveMap:tx,emissive:0xffffff,emissiveIntensity:.23,roughness:.43,metalness:.39,side:T.DoubleSide})
  }
  const dials=[dial(0),dial(1),dial(2)]
  const clockStock=forge(({rim,gem,bar,wire})=>{
    rim(.921,.1,0,.137,bronze,72);rim(.943,.034,.068,.035,gilt)
    rim(.86,.092,.01,.095,recess);rim(.866,.022,.087,.027,edge)
    rim(.679,.035,0,.086,gilt);rim(.703,.018,.062,.025,bronze)
    rim(.264,.093,0,.146,patina,36);rim(.241,.027,.077,.025,gilt,32)
    rim(.128,.206,0,.24,bronze,24);rim(.203,.039,.127,.046,edge,24)
    rim(.162,.069,.151,.064,navy,24);rim(.104,.035,.18,.056,gilt,20)
    gem(0,0,.205,.1,.1,.09,jade)
    for(let i=0;i<60;i++){
      const a=i*TAU/60
      bar(a,.99,0,.097,.046,.128,i%5?bronze:edge)
      bar(a,.99,.064,.098,.037,.006,gilt)
      if(i%5===0){
        bar(a,.461,0,.435,.047,.05,bronze)
        bar(a,.478,.031,.424,.014,.026,edge)
        gem(a,.634,.046,.056,.037,.036,jade)
        gem(a,.91,.082,.026,.027,.018,edge)
        for(let k of [-1,1]){
          const path=[[.272,k*.01],[.4,k*.025],[.535,k*.094],[.59,k*.114],[.626,k*.092],[.615,k*.063],[.585,k*.059]]
          wire(path.map(([x,y])=>new V(c(a)*x-s(a)*y,s(a)*x+c(a)*y,.023)),.011,gilt,10)
        }
      }else gem(a,.913,.08,.008,.008,.01,gilt)
    }
  })
  const clockFace=new T.RingGeometry(.685,.857,120),starFace=new T.RingGeometry(.21,.694,64)
  // Recenter printed rings to the clock's outer radius.
  for(let i=0;i<clockFace.attributes.uv.count;i++){
    const uv=clockFace.attributes.uv
    uv.setXY(i,.5+(uv.getX(i)-.5)*.957,.5+(uv.getY(i)-.5)*.957)
  }
  for(let i=0;i<starFace.attributes.uv.count;i++){
    const uv=starFace.attributes.uv
    uv.setXY(i,.5+(uv.getX(i)-.5)*.43,.5+(uv.getY(i)-.5)*.43)
  }
  const hand=forge(({rim,add,gem,bar})=>{
    bar(0,.27,.25,1.04,.023,.023,gilt);gem(0,.636,.25,.135,.046,.036,edge)
    gem(PI,.22,.25,.076,.068,.042,gilt);gem(PI,.22,.275,.047,.046,.032,navy)
    gem(0,0,.267,.075,.075,.051,edge);gem(0,0,.283,.042,.042,.054,jade)
  })
  const wheel=forge(({rim,gem,bar})=>{
    rim(.92,.088,0,.144,gilt,40);rim(.86,.082,0,.1,navy,40)
    rim(.16,.18,0,.26,bronze,20);rim(.178,.038,.129,.072,edge,16)
    for(let j=0;j<36;j++){
      const a=TAU*j/36
      bar(a,.988,0,.134,.078,.135,bronze)
      bar(a,.985,.069,.132,.066,.007,gilt)
      if(j%6===0){
        bar(a,.53,0,.71,.13,.09,patina)
        bar(a,.5,.062,.73,.027,.021,gilt)
        gem(a,.75,.084,.085,.043,.053,edge)
        gem(a,.47,.087,.113,.043,.035,jade)
        for(let l of [-1,1]){
          bar(a+l*.099,.79,.038,.15,.043,.042,edge)
          bar(a+l*.182,.82,.014,.1,.035,.034,gilt)
        }
      }
    }
  })
  const pillars=forge(({add,rim,bar,gem})=>{
    const col=stock('col',()=>new T.CylinderGeometry(.66,.8,1,12))
    add(col,navy,0,0,0,1,133,1)
    for(let i=-1;i<=1;i++){
      for(let j of [-1,1]){
        const y=i*13+j*4.38
        for(const [dy,w,h,colr] of [[0,2.2,.52,bronze],[.26,2.3,.14,gilt],[-.61,1.49,.12,edge],[-.92,1.24,.39,patina],[-1.16,1.31,.1,gilt]])
          add(col,colr,0,y+j*dy,0,w,h,w)
      }
      add(marble,patina,0,i*13,0,1,2.52,1)
    }
    for(let j=0;j<8;j++){
      const a=TAU*j/8
      add(col,gilt,.76*c(a),0,.76*s(a),.106,133,.106)
    }
  })
  function segment(z,rad=12){
    const root=group(scene,0,0,-z)
    parts.push({root,z,rad});return root
  }
  function clock(x,y,z,r,spin,style=0,yaw=0){
    const axle=group(segment(z,r),x,y,0)
    axle.rotation.y=yaw
    axle.scale.setScalar(r)
    const disk=rotor(group(axle),spin,rng()*TAU)
    mesh(disk,clockStock,surf)
    const face=mesh(axle,clockFace,dials[style]);face.position.z=.075
    if(style!==1)mesh(disk,starFace,dials[style]).position.z=-.048
    rotor(mesh(axle,hand,surf),spin*5,rng()*TAU)
  }
  function cog(x,y,z,r,spin,tilt=0,yaw=0){
    const g=group(segment(z,r),x,y,0)
    g.scale.setScalar(r);g.rotation.set(tilt,yaw,0)
    rotor(mesh(g,wheel,surf),spin,rng()*TAU)
  }
  // Vault ribs and a pierced double ogee rail.
  const vault=forge(({rim,wire,gem,bar})=>{
    const a0=-.22,span=PI+.44
    for(const [r,w,z,d,col] of [[11.75,1.3,0,.98,navy],[11.2,.22,.52,.33,gilt],[11.57,.14,.49,.21,edge],[12.35,.31,.48,.42,bronze],[9.36,.2,.26,.23,gilt],[9.71,.23,.22,.15,patina]]){
      rim(r,w,z,d,col,42,a0,span)
    }
    const polar=(a,r,z)=>new V(c(a)*r,s(a)*r,z)
    for(let i=0;i<14;i++){
      const a=a0+span*(i+.5)/14
      for(let j of [-1,1]){
        wire([polar(a+j*.123,11.31,.24),polar(a+j*.126,10.48,.35),polar(a+j*.103,10.15,.42),polar(a+j*.042,9.96,.21),polar(a,9.55,.29)],.076,gilt,7)
      }
      gem(a,10.7,.21,.56,.27,.25,patina)
      gem(a,10.75,.39,.39,.14,.11,edge)
      gem(a,11.97,.55,.31,.12,.19,gilt)
      bar(a+.127,11.72,.47,1.28,.07,.17,bronze)
    }
  })
  const broken=forge(({rim,wire,gem,bar})=>{
    for(const [r,w,d,z,col] of [[9.52,.23,.45,0,gilt],[9.93,.84,.42,0,patina],[10.28,.18,.4,.18,edge],[10.76,.11,.14,0,gilt]])
      rim(r,w,z,d,col,32,0,2.1)
    for(let i=0;i<39;i++){
      const a=i*.055
      bar(a,9.96,.269,i%5?.28:.67,.064,.125,i%5?gilt:edge)
      if(i%5===0)gem(a,10.79,.02,.15,.15,.19,jade)
    }
  })
  const pendant=forge(({rim,add,gem,wire})=>{
    for(let j=0;j<20;j++){
      const ring=stock('chain',()=>new T.TorusGeometry(.24,.046,4,8))
      add(ring,j%2?edge:bronze,0,1.98+j*.589,0,.7,1.5,1,0,0,j%2?1.18:.09)
    }
    rim(1.48,.078,0,.15,gilt,28)
    rim(1.15,.098,0,.09,patina,28)
    gem(PI/2,1.57,0,.43,.22,.22,bronze)
    gem(-PI/2,1.79,0,.73,.24,.21,gilt)
    gem(-PI/2,2.7,0,.52,.227,.21,jade)
    gem(0,0,0,.8,1.15,.8,patina)
    gem(0,0,.51,.5,.75,.49,jade)
    for(let a=0;a<TAU;a+=PI/4)gem(a,1.28,0,.24,.1,.11,edge)
  })
  const rays=forge(({gem,bar,rim,wire})=>{
    rim(12,.72,0,.32,bronze,56)
    rim(11.57,.19,.16,.3,edge,56)
    rim(12.51,.1,.17,.22,edge,56)
    for(let i=0;i<72;i++){
      const a=i*TAU/72
      gem(a,14,0,i%3?2.16:4.59,i%3?.23:.53,.19,i%2?bronze:gilt)
      gem(a,12,.23,.42,.14,.16,edge)
      if(i%3===0){
        gem(a,10.59,0,1.65,.45,.26,gilt)
        gem(a,10.99,.23,.74,.19,.13,jade)
      }
    }
  })
  // Every bridge spans the actual distance between its two columns.
  const spar=forge(({bar,gem,wire,add})=>{
    add(cube,navy,0,0,0,.96,1.25,24)
    for(let j of [-1,1]){
      add(cube,gilt,.48*j,.61,0,.12,.13,24)
      add(cube,bronze,.48*j,-.59,0,.18,.14,24)
      add(cube,bronze,.44*j,1.55,0,.1,.13,24)
    }
    for(let i=0;i<18;i++){
      const z=i*1.333-11
      add(marble,gilt,0,.12,z,.54,.39,.45)
      add(cube,patina,0,1.05,z,.91,1,.084)
    }
    for(const j of [-1,1]){
      wire([new V(0,-7.55,11.86*j),new V(0,-3.93,10.8*j),new V(0,-1.47,7.86*j),new V(0,-.52,0)],.41,bronze,11)
      wire([new V(0,-7.92,12*j),new V(0,-4.32,10.8*j),new V(0,-1.89,7.86*j),new V(0,-.9,0)],.11,gilt,11)
    }
  })
  // Faceted cage lamps.
  const lampLight=new T.Color().setRGB(2.4,1.64,.72)
  const lantern=forge(({add,rim,gem,bar,wire})=>{
    const col=stock('post',()=>new T.CylinderGeometry(.13,.13,1,7))
    add(col,bronze,0,39.82,0,.5,77,.5)
    add(marble,lampLight,0,0,0,.69,1.32,.68)
    add(marble,jade,0,-1.9,0,.22,.46,.22)
    for(let j=0;j<6;j++){
      const a=j*TAU/6,x=c(a),z=s(a)
      wire([new V(x*.08,-1.35,z*.08),new V(x*.68,-.65,z*.68),new V(x*.8,0,z*.8),new V(x*.68,.65,z*.68),new V(x*.08,1.35,z*.08)],.054,gilt,9)
    }
    for(let k of [-1,1]){
      add(col,gilt,0,k*.73,0,5.51,.19,5.51)
      add(col,bronze,0,k*.84,0,4.87,.14,4.87)
      add(col,patina,0,k*1.14,0,2.4,.51,2.4)
      add(col,edge,0,k*1.34,0,3.8,.098,3.8)
      add(marble,gilt,0,1.49*k,0,.27,.54,.27)
    }
  })
  const globe=stock('globe',()=>new T.SphereGeometry(1,28,18))
  const bodyBand=forge(({rim,gem})=>{
    rim(1.56,.06,0,.05,gilt,38)
    rim(1.38,.22,0,.045,patina,48)
    rim(1.26,.04,0,.04,edge,36)
    rim(1.87,.032,0,.04,bronze,44)
    gem(.47,1.87,0,.125,.125,.125,gilt)
  })
  function planet(x,y,z,r,col,tilt){
    const g=group(segment(z,r*2),x,y)
    g.scale.setScalar(r)
    const m=stock('planet'+col,()=>{
      const cvs=document.createElement('canvas');cvs.width=512;cvs.height=256
      const ctx=cvs.getContext('2d')
      ctx.fillStyle=col;ctx.fillRect(0,0,512,256)
      for(let i=0;i<256;i++){
        ctx.beginPath();ctx.moveTo(0,i)
        for(let x=0;x<=512;x+=8)ctx.lineTo(x,i+3*s(x*.02454+.73*s(i*.1))+s(x*.06136+s(i*.04)))
        ctx.lineWidth=.2+rng()*3
        ctx.strokeStyle=i%2?'rgba(255,215,146,'+rng()*.3+')':'rgba(32,13,51,'+rng()*.4+')'
        ctx.stroke()
      }
      const map=new T.CanvasTexture(cvs);map.colorSpace=T.SRGBColorSpace
      return new T.MeshStandardMaterial({map,metalness:.27,roughness:.48})
    })
    const body=mesh(g,globe,m)
    body.rotation.z=tilt
    const bands=group(g);bands.rotation.z=tilt
    const rings=mesh(bands,bodyBand,surf);rings.rotation.x=1.27
    body.rotation.y=tilt
  }
  const pendulums=[]
  let previous
  function arcade(z,side,wide,twist){
    const g=segment(z)
    const a=mesh(g,vault,surf);a.rotation.z=twist;a.scale.setScalar(wide)
    for(let j of [-1,1]){
      const pillar=mesh(g,pillars,surf);pillar.position.set(j*12.06*wide,0,-.7)
      if(previous&&z-previous.z<50){
        const dx=j*12.06*(previous.wide-wide),dz=z-previous.z
        const block=mesh(g,spar,surf)
        block.position.set(j*12.06*wide+dx/2,-7.6,dz/2-.7)
        block.rotation.y=Math.atan2(dx,dz);block.scale.z=Math.hypot(dx,dz)/24
      }
    }
    previous={wide,z}
    const bob=group(g,side*8.01*wide,-.51,1.7)
    bob.scale.setScalar(.7*wide);mesh(bob,pendant,surf)
    bob.rotation.y=side*.51
    pendulums.push({bob,z,side})
    for(const j of [-1,1]){
      const lamp=mesh(g,lantern,surf)
      lamp.position.set(j*(9.6+.3*side),4.37+s(j*z)*1.12,-6.8+1.6*j)
      lamp.scale.setScalar(.78)
    }
  }
  // The barrel, the broken ecliptic and the solar escapement are placed on
  // separate axes. Negative space on the inner radius belongs to gameplay.
  for(const [i,z] of [2,25,48,72,97,122].entries()){
    const k=i%2?-1:1
    arcade(z,k,i%3===1?1.26:1,i%3===0?-.22:.17)
    clock(-k*(15+i%3),i%2?3:-2,z+9,7.36+i%3*.69,k*.075,0,k*.29)
    cog(k*13.4,-5.7,z+5.8,5.74,-k*.138,.19,-k*.29)
    cog(k*19,7.64,z+7,7.2,k*.104,-.09,-k*.32)
    if(i%2===0)clock(k*21.6,1,z+18,11.21,-.055,0,-.51*k)
    if(i%2)cog(k*4,-16-i%2,z+16,6.1,.118,.24)
  }
  for(const z of [57,108,136]){
    const f=segment(z)
    const rim=mesh(f,broken,surf)
    rim.rotation.z=3.63
    rim.rotation.x=.25
  }
  for(let i=0;i<10;i++){
    const z=147+i*13.88,k=i%2?-1:1
    const a=segment(z)
    for(let j=0;j<(i%3===0?2:1);j++){
      const hoop=group(a,0,0,j*2.35)
      hoop.rotation.y=s(i)*.56;hoop.rotation.x=c(i)*.45
      const ring=rotor(mesh(hoop,broken,surf),.068*k,2.31*i+j*3.55)
      ring.scale.setScalar(1.08+.3*j)
    }
    if(i%2===0)clock(18*k,6*s(i),z-1.42,9.96,.04*k,1,-.38*k)
    else cog(k*18.3,-4.21,z+5,9.86,.102*k,.34,-.53*k)
    const b=group(a);b.rotation.z=1.1*i
    const g=mesh(b,pendant,surf);g.position.set(-11.5,1,0)
    pendulums.push({bob:g,z,side:k})
    const counter=mesh(b,pendant,surf)
    counter.rotation.z=PI;counter.position.set(-11.5,27.56,0)
    if(i%3===0)planet(-20*k,5.8,z-3,5.1,i===3?'#713c60':'#403a78',.47*k)
    if(i%3===2)planet(-17*k,-5,z-3,3.8,'#3f7f96',-.31*k)
    if(i%3===1)cog(-13*k,9,z-2,7,.13,.36)
  }
  for(const [i,z] of [290,313,337,363,389,412].entries()){
    const k=i%2?-1:1
    const g=segment(z)
    const fan=rotor(mesh(g,rays,surf),-.028*k,i*.57)
    fan.scale.setScalar(1+i%3*.23)
    if(i%2===0)arcade(z-8,k,1.08,.12*k)
    if(i!==5)clock(-16*k,1,z+6,8.52,k*.072,2,k*.31)
    else planet(-20*k,5,z+6,6,'#813f28',.39*k)
    cog(16*k,-5,z+7,8,.13,-.31,-.23*k)
    cog(12*k,6.9,z-4,5.6,-.19,-.28,-.43*k)
    if(i%2)planet(19*k,2,z+10,5.84,'#bd5935',.41*k)
  }
  const last=segment(445)
  rotor(mesh(last,rays,surf),.024).scale.setScalar(1.25)
  rotor(mesh(last,rays,surf),-.04).scale.setScalar(1.65)
  return {update({distance,time,phase,dawn}){
    for(const {bob,z,side} of pendulums){
      const offset=distance-z+11
      const wake=.092*Math.exp(-.024*offset*offset)
      bob.rotation.z=side*(.014+wake)*s(time*3.1+z)
    }
    for(const {root,z,rad} of parts)root.visible=z-distance>-rad-7&&z-distance<94+rad*.28
    for(const {obj,speed,offset} of movers)obj.rotation.z=time*speed+offset
  }}
}
