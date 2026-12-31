/* A jointed orrery moth. Local flight axis -Z. Wing charts face +Z before rigging. */
function createMoth(T) {
  const tau=Math.PI*2, sin=Math.sin, cos=Math.cos
  const root=new T.Group(), group=(parent,x=0,y=0,z=0)=>{
    const g=new T.Group();g.position.set(x,y,z);parent.add(g);return g
  }
  const hull=group(root)
  const finish=(hex,m,r,light=0,power=0)=>new T.MeshStandardMaterial({
    color:hex,metalness:m,roughness:r,emissive:light,emissiveIntensity:power,side:T.DoubleSide
  })
  const gold=finish(0xf3a137,.79,.225,0xff8424,.21), edge=finish(0xffde8a,.72,.24,0xffb637,.28)
  const bronze=finish(0x8c4c16,.74,.34,0xcc4214,.06)
  const jet=finish(0x102640,.55,.21,0x072737,.25), peacock=finish(0x017476,.6,.23,0x008688,.34)
  const opal=finish(0x0ccba8,.33,.15,0x04e3ce,1),sun=finish(0xff810d,.35,.21,0xff5e00,1)
  const star=finish(0xfffacc,.18,.15,0xffefb4,2)
  function put(g,geo,mat,x=0,y=0,z=0){
    const obj=new T.Mesh(geo,mat);g.add(obj);obj.position.set(x,y,z);return obj
  }
  function bead(g,m,x,y,z,rx,ry=rx,rz=rx,seg=10) {
    const o=put(g,new T.SphereGeometry(1,seg,Math.ceil(seg*.66)),m,x,y,z)
    o.scale.set(rx,ry,rz);return o
  }
  function rim(g,m,x,y,z,r,w){
    return put(g,new T.TorusGeometry(r,w,5,32),m,x,y,z)
  }
  function wire(g,m,w,pts,n=15){
    const c=new T.CatmullRomCurve3(pts.map(v=>new T.Vector3(...v)))
    return put(g,new T.TubeGeometry(c,n,w,5,false),m)
  }
  // Bake each rigid segment in local coordinates; a winding-safe indexed batch per finish.
  const trim=finish(0xffffff,.706,.275,0xff8424,.025)
  trim.vertexColors=true
  function batch(g) {
    const buckets=new Map()
    for(const o of [...g.children]){
      if(!o.isMesh)continue
      const orig=o.material
      const m=(orig===opal||orig===sun||orig===star||orig.map)?orig:trim
      if(!buckets.has(m))buckets.set(m,{p:[],n:[],u:[],i:[],c:[]})
      const b=buckets.get(m), geo=o.geometry
      o.updateMatrix(); geo.applyMatrix4(o.matrix)
      const n=b.p.length/3, a=geo.attributes
      if(m.vertexColors) for(let j=0;j<a.position.count;j++)b.c.push(orig.color.r,orig.color.g,orig.color.b)
      for(const c of a.position.array)b.p.push(c)
      for(const c of a.normal.array)b.n.push(c)
      if(a.uv)for(const c of a.uv.array)b.u.push(c)
      else for(let j=0;j<a.position.count;j++)b.u.push(0,0)
      if(geo.index)for(const i of geo.index.array)b.i.push(i+n)
      else for(let i=0;i<a.position.count;i++)b.i.push(n+i)
      o.removeFromParent();geo.dispose()
    }
    for(const [m,b] of buckets){
      const geo=new T.BufferGeometry()
      geo.setAttribute('position',new T.Float32BufferAttribute(b.p,3))
      geo.setAttribute('normal',new T.Float32BufferAttribute(b.n,3))
      geo.setAttribute('uv',new T.Float32BufferAttribute(b.u,2))
      if(m.vertexColors)geo.setAttribute('color',new T.Float32BufferAttribute(b.c,3))
      geo.setIndex(b.i)
      put(g,geo,m)
    }
  }
  // Glass outlines use the same Bezier master as their chased metal bezels.
  const forward='M0 .03 C.22 .63 .72 .88 1.12 .92 C1.47 .96 1.59 .99 1.747 1.09 C1.68 .96 1.72 .74 1.56 .55 Q1.52 .34 1.32 .24 Q1.26 .07 1.055 .066 Q.918 -.045 .742 .015 Q.609 -.082 .41 -.048 Q.202 -.13 0 .03 Z'
  const aft='M0 .052 C.272 .12 .87 .041 1.226 .146 C1.294 .039 1.147 -.132 1.052 -.17 Q1.036 -.366 .849 -.421 Q.765 -.545 .748 -.788 L.608 -.694 Q.478 -.814 .391 -.593 Q.27 -.643 .212 -.451 Q.071 -.39 0 .052 Z'
  const mains=[
    'M.021 .06 Q.37 .507 .887 .684 C1.14 .76 1.562 .858 1.747 1.09',
    'M.011 .048 C.315 .35 .763 .413 .946 .635 Q1.21 .95 1.56 .55',
    'M.037 .048 C.46 .188 .76 .113 1.025 .265 Q1.144 .348 1.32 .24',
    'M.024 .04 Q.346 -.022 .847 .2 Q.938 .128 1.055 .066',
    'M.293 .078 Q.534 .1 .742 .015',
    'M.398 .416 Q.567 .662 .805 .861',
    'M.87 .68 Q1.11 .873 1.12 .92',
    'M1.242 .736 Q1.406 .79 1.604 .962'
  ]
  const second=[
    'M.008 .025 C.576 .035 .69 -.056 1.052 -.17',
    'M.01 .025 C.256 -.16 .926 -.067 .849 -.421',
    'M.018 .017 C.311 -.226 .645 -.16 .694 -.717',
    'M.008 .031 Q.268 -.211 .391 -.593',
    'M.175 -.143 Q.238 -.309 .212 -.451'
  ]
  function drawShape(str){
    const t=str.match(/[MLQCZ]|-?(?:\d*\.)?\d+/g),s=new T.Shape()
    let i=0
    while(i<t.length){
      const k=t[i++],len={M:2,L:2,Q:4,C:6,Z:0}[k]
      s[({M:'moveTo',L:'lineTo',Q:'quadraticCurveTo',C:'bezierCurveTo',Z:'closePath'})[k]](...t.slice(i,i+len).map(Number))
      i+=len
    }
    return s
  }
  function vein(g,str,w,m,z=0){
    const pts=drawShape(str).getPoints(10),v=[]
    for(const p of pts){
      const a=v[v.length-1]
      if(!a||Math.hypot(p.x-a[0],p.y-a[1])>.001)v.push([p.x,p.y,z])
    }
    wire(g,m,w,v,Math.min(v.length*2,88))
  }
  const membranes=[]
  function enamel(front,side) {
    const outline=front?forward:aft
    const c=document.createElement('canvas'),s=front?512:448
    c.width=s*2;c.height=Math.floor(s*1.35)
    const x=c.getContext('2d'),v=front?1.16:.286
    x.setTransform(s,0,0,-s,.05*s,v*s)
    const line=(p,w,col)=>{x.strokeStyle=col;x.lineWidth=w;x.stroke(typeof p==='string'?new Path2D(p):p)}
    function inset(str,...cols){
      const p=new Path2D(str),g=x.createLinearGradient(0,0,front?1.55:1.04,front?.94:-.37)
      cols.forEach((col,i)=>g.addColorStop(i/(cols.length-1),col))
      x.fillStyle=g;x.fill(p);line(p,.012,'#392228');line(p,.006,'#ffcc6d')
    }
    inset(outline,'#d46a22','#057776','#00d4be','#003e6f','#033545')
    x.save();x.clip(new Path2D(outline))
    if(front){
      inset('M0 .038 C.493 .866 1.34 .732 1.75 1.08 L1.7 1.34 L.228 1.06 Z','#f49e2c','#ffda7c','#dc5412','#ffac49')
      inset('M.052 .076 C.402 .752 1.218 .728 1.6 .942 C1.122 .8 .607 .932 .052 .076Z','#384144','#047384','#87fff0','#05ebff')
      inset('M.174 .12 Q.56 .376 1.209 .314 L1.558 .55 Q1.307 .946 1.036 .622 Q.647 .529 .174 .12Z','#0488a5','#73ffff','#10bdaa','#022657')
      inset('M1.26 .783 Q1.501 .714 1.6 .522 Q1.686 .805 1.699 1 Q1.48 .808 1.26 .783Z','#eee5b6','#fab524','#fe8829')
      inset('M.02 .048 Q.523 .241 1.026 .269 Q1.205 .127 1.331 .217 L1.05 -.22 L-.2 -.144Z','#f37629','#102149','#003960','#0b1c29')
      for(let j=0;j<4;j++){
        const a=[.412,.722,1.007,1.242][j],b=[.031,.076,.133,.227][j]
        x.beginPath();x.ellipse(a,b,.055,.022,.23,0,tau);x.fillStyle=j%2?'#ffab45':'#50efff';x.fill()
        x.strokeStyle='#ffcb53';x.lineWidth=.004;x.stroke()
      }
      for(let i=0;i<42;i++){
        const t=i/42,x1=.18+t*1.48,y=.125+.92*(1-(1-t)**3)*.775+.077*t**6
        line('M'+x1+' '+(y-.012)+' l-.024 .051',.005,'#fff09a')
      }
    }else{
      inset('M0 .041 Q.744 .15 1.292 .218 Q1.22 -.26 1.045 -.175 Q.73 -.063 0 .041Z','#f1cd7b','#f66922','#d7380d','#ffcd46')
      inset('M.039 .03 Q.801 .105 1.204 .107 Q1.182 -.066 .168 .001Z','#0a3446','#055887','#1baab5')
      inset('M.005 .033 Q.715 -.175 .841 -.435 L.77 -1 L.622 -.818 Q.658 -.354 .005 .033Z','#006794','#0ef7d0','#0e8ca6')
      inset('M.052 -.071 Q.601 -.352 .591 -.792 L.148 -.49Z','#c46b32','#0e5892','#072c65')
    }
    for(const p of front?mains:second){line(p,.026,'#09223d');line(p,.012,'#e5a545')}
    // Chased hairline flutes fan from the shoulder to the outermost edge.
    const n=front?64:41
    for(let i=0;i<n;i++){
      const a=(front?-.11:-1.38)+i/n*(front?1.05:1.42)
      const path=new Path2D();path.moveTo(0,0);path.quadraticCurveTo(.582*cos(a),.58*sin(a*1.23),2*cos(a),2*sin(a))
      line(path,.0029,i%4?'#b4ffff47':'#fff4bf81')
    }
    let seed=(front?712:267)+side
    function random(){seed=(seed*48271)%2147483647;return seed/2147483647}
    for(let i=0;i<1950;i++){
      x.fillStyle=i%6?'#d7efff47':'#fff7b2c7'
      const size=random()**5*.01+.001
      x.fillRect(random()*1.81,v-random()*1.33,size,size)
    }
    for(let i=0;i<12;i++){
      const a=(front?.19:-.47)+random()*.34,b=.3+random()*(front?1.27:.66)
      const k=sin(a)*b
      x.fillStyle='#ffebae';x.beginPath();x.arc(b,k,.009+random()*.005,0,tau);x.fill()
      if(i%4===0){
        line('M'+(b-.014)+' '+(k-.014)+' l.068 .082',.004,'#ffedcb')
      }
    }
    // Fine chipped foils and uneven oxides trapped inside the enamel.
    x.globalCompositeOperation='overlay'
    for(let i=0;i<1800;i++){
      const a=random()*1.8,b=v-random()*1.31,r=.007+random()**3*.047
      x.fillStyle=i%5===0?'#ffe78488':i%3?'#003e7288':'#bbfffaac'
      x.beginPath()
      for(let j=0;j<4;j++){
        const w=tau*j/4+random()*.46
        x.lineTo(a+cos(w)*r,b+sin(w)*r*.59)
      }
      x.closePath();x.fill()
    }
    x.restore()
    const texture=new T.CanvasTexture(c);texture.colorSpace=T.SRGBColorSpace;texture.anisotropy=4
    const material=new T.MeshStandardMaterial({map:texture,emissiveMap:texture,emissive:0xffffff,
      emissiveIntensity:.42,color:0x52cdbf,metalness:.18,roughness:.52,side:T.DoubleSide,transparent:true,opacity:.9})
    material.forceSinglePass=true
    let geo=new T.ShapeGeometry(drawShape(outline),12)
    // Subdivide interior spans to seat the glass precisely behind the foil edges.
    const points=[]
    const split=(a,b,c,depth)=>{
      if(depth<6&&Math.max(a.distanceToSquared(b),b.distanceToSquared(c),c.distanceToSquared(a))>.043){
        const d=a.clone().lerp(b,.5),e=b.clone().lerp(c,.5),f=a.clone().lerp(c,.5)
        split(a,d,f,depth+1);split(d,b,e,depth+1);split(f,e,c,depth+1);split(d,e,f,depth+1)
      }else points.push(a.x,a.y,0,b.x,b.y,0,c.x,c.y,0)
    }
    const at=i=>new T.Vector3().fromBufferAttribute(geo.attributes.position,geo.index.array[i])
    for(let j=0;j<geo.index.count;j+=3)split(at(j),at(j+1),at(j+2),0)
    geo.dispose();geo=new T.BufferGeometry()
    geo.setAttribute('position',new T.Float32BufferAttribute(points,3))
    geo.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(points.length/3*2),2))
    geo.computeVertexNormals()
    const p=geo.attributes.position,u=geo.attributes.uv
    for(let j=0;j<p.count;j++)u.setXY(j,(p.getX(j)+.05)/2,1-(v-p.getY(j))*s/c.height)
    membranes.push(material)
    return {geo,material}
  }
  function iris(g,x,y,r,side,front) {
    const hub=group(g,x,y,.011)
    hub.rotation.z=front?.49:-.84
    hub.scale.setScalar(r);hub.scale.y*=front?.87:.78
    bead(hub,jet,0,0,0,1.08,1.08,.14,18)
    rim(hub,gold,0,0,.097,1.04,.061);rim(hub,edge,0,0,.101,.845,.026)
    bead(hub,bronze,0,0,.129,.78,.78,.38,16)
    bead(hub,sun,-.104,-.026,.255,.633,.633,.326,15)
    rim(hub,gold,-.104,-.026,.322,.639,.042)
    bead(hub,bronze,.09,.028,.503,.202,.171,.12,12)
    bead(hub,star,.017,.041,.604,.102,.091,.057,8)
    for(let i=0;i<13;i++){
      const a=i/13*tau
      bead(hub,i%2?edge:gold,.96*cos(a),.96*sin(a),.128,.061,.061,.078,5)
    }
    const hook=side>0&&front?'M1.13 -.14 Q1.36 -.09 1.53 .21 Q1.49 -.39 1.13 -.14':'M1.16 .032 Q1.6 .136 1.72 -.132 Q1.53 .268 1.16 .032'
    vein(hub,hook,.035,edge,.035)
    hub.updateMatrix()
    for(const child of [...hub.children]){
      child.updateMatrix();child.geometry.applyMatrix4(child.matrix).applyMatrix4(hub.matrix)
      child.position.set(0,0,0);child.scale.setScalar(1);child.rotation.set(0,0,0)
      g.add(child)
    }
    hub.removeFromParent()
  }
  const fins=[],tails=[],feathers=[]
  function fin(parent,side,front) {
    const pivot=group(parent,.046,front?.038:-.027,front?-.11:.069),g=group(pivot)
    const {geo,material}=enamel(front,side)
    put(g,geo,material).renderOrder=front?3:2
    vein(g,front?forward:aft,.015,gold)
    vein(g,front?forward:aft,.006,edge,.013)
    const lines=front?mains:second
    for(let i=0;i<lines.length;i++)vein(g,lines[i],i===0?.013:.0065,i%2?edge:gold,.003)
    if(front){
      vein(g,'M.29 .163 C.41 .599 .812 .617 .82 .412 C.833 .274 .667 .26 .635 .358 C.605 .447 .722 .473 .733 .409',.008,edge,.009)
      vein(g,'M.452 .286 C.684 .026 .956 .257 .922 .498 Q.903 .799 1.302 .667',.009,gold,.013)
      vein(g,'M1.312 .604 Q1.561 .714 1.693 .985',.008,edge,.014)
      bead(g,sun,.733,.409,.032,.024)
      for(const [x,y,r] of [[.42,-.036,.016],[.742,.015,.022],[1.055,.066,.028],[1.32,.24,.029],[1.56,.55,.027],[1.726,1.055,.021]]){
        bead(g,bronze,x,y,.004,r*1.5)
        bead(g,star,x,y,.023,r)
      }
      for(let j=0;j<5;j++){
        bead(g,gold,.139+.122*j,.219+j*.087,.018,.02,.02,.014,7)
      }
      iris(g,1.14,.496,.188,side,true)
      bead(g,opal,1.493,.783,.018,.088,.028,.019).rotation.z=.782
    }else{
      vein(g,'M.172 -.092 C.336 -.453 .743 -.63 .765 -.363 Q.762 -.12 .478 -.193 Q.341 -.246 .323 -.164',.009,edge,.012)
      bead(g,star,.323,-.164,.012,.023)
      iris(g,.593,-.342,.127,side,false)
      const joints=[]
      let p=group(g,.678,-.694,.002)
      for(let i=0;i<6;i++) {
        const joint=group(p), w=[.075,.058,.045,.036,.03,.021][i]
        const shape=new T.Shape()
        shape.moveTo(-w,.026);shape.quadraticCurveTo(-w*.86,-.067,-w*.75,-.126)
        shape.lineTo(w*.75,-.126);shape.quadraticCurveTo(w*.86,-.067,w,.026);shape.closePath()
        put(joint,new T.ShapeGeometry(shape,4),i%2?peacock:jet)
        for(const k of [-1,1])wire(joint,gold,.008,[[w*k,.02,0],[w*.83*k,-.078,0],[w*.75*k,-.126,0]],4)
        wire(joint,opal,.007,[[0,.003,0],[0,-.076,0],[0,-.13,0]],3)
        bead(joint,edge,0,0,.008,w,.013,.012,6)
        if(i===5){
          bead(joint,gold,0,-.192,.002,.048,.132,.022)
          bead(joint,sun,0,-.194,.024,.029,.083,.012)
          bead(joint,star,0,-.322,0,.017)
        }
        batch(joint);joints.push(joint);p=group(joint,0,-.118,0)
      }
      tails.push({joints,side})
    }
    batch(g)
    // The thin glass and all raised threads follow one shallowly curved wing surface.
    const warp=(x,y)=>front ? .051*sin(x*2.35)*sin(y*4.24)-.026*x*x+.019*y*y : .019*x-.048*x*x-.032*y*y
    for(const o of g.children){
      if(!o.isMesh)continue
      const {position:p,normal:n}=o.geometry.attributes
      const v=new T.Vector3()
      for(let i=0;i<p.count;i++){
        const x=p.getX(i), y=p.getY(i),dz=warp(x,y)
        p.setZ(i,p.getZ(i)+dz)
        v.fromBufferAttribute(n,i)
        v.x-=v.z*(warp(x+.001,y)-dz)*1000
        v.y-=v.z*(warp(x,y+.001)-dz)*1000
        v.normalize();n.setXYZ(i,v.x,v.y,v.z)
      }
    }
    if(!front)g.children[0].position.z=warp(.678,-.694)
    fins.push({g,pivot,side,front})
  }
  // Turned brass abdomen, bevels, jewel settings and a split shoulder cage.
  function turned(parent,mat,rings) {
    const geo=new T.LatheGeometry(rings.map(([z,r])=>new T.Vector2(r,z)),24)
    geo.rotateX(Math.PI/2)
    return put(parent,geo,mat)
  }
  const spine=group(hull)
  turned(spine,jet,[[-.525,.001],[-.44,.092],[-.31,.102],[-.248,.122],[-.124,.197],[.066,.183],[.22,.128],[.31,.064],[.366,.001]])
  bead(spine,peacock,0,.039,-.39,.143,.132,.16,18)
  rim(spine,gold,0,.041,-.304,.128,.021)
  rim(spine,bronze,0,.012,-.225,.157,.025)
  rim(spine,edge,0,.012,-.182,.165,.013)
  bead(spine,gold,0,.015,-.109,.184,.174,.256,17)
  bead(spine,jet,0,.064,-.081,.16,.154,.212,17)
  bead(spine,sun,0,.184,-.068,.107,.079,.161,19)
  bead(spine,star,0,.234,-.057,.069,.04,.109,14)
  for(const z of [-.174,-.108,-.038,.036,.102]){
    const r=.148-.83*(z+.041)**2
    wire(spine,edge,.009,[[-r,.051,z-.033],[-r*.87,.144,z],[0,.198,z+.08],[r*.87,.144,z],[r,.051,z-.033]])
  }
  for(const side of [-1,1]) {
    const sideBase=group(hull)
    sideBase.scale.x=side
    fin(sideBase,side,false);fin(sideBase,side,true)
    bead(spine,jet,.103*side,.048,-.431,.065,.09,.097,14)
    bead(spine,opal,.119*side,.061,-.441,.061,.074,.084,13)
    bead(spine,star,.142*side,.089,-.48,.027)
    bead(spine,edge,.189*side,.014,-.096,.049,.12,.143,12)
    bead(spine,bronze,.194*side,.076,-.084,.055,.064,.125,12)
    for(let k=0;k<3;k++){
      const z=-.21+.155*k
      wire(spine,bronze,.013,[[.067*side,-.068,z],[.16*side,-.158,z+.077],[.245*side,-.212,z+.28],[.216*side,-.169,z+.39]],6)
      bead(spine,gold,.16*side,-.158,z+.077,.021)
    }
    const stalk=group(sideBase,.075,.09,-.477)
    wire(stalk,gold,.009,[[0,0,0],[.052,.128,-.189],[.229,.234,-.404],[.323,.263,-.557],[.29,.311,-.615],[.25,.331,-.564]],26)
    for(let i=0;i<10;i++){
      const k=i/10,x=.052+.175*k,y=.128+.108*k,z=-.189-.217*k,h=.057+.075*sin(Math.PI*k)
      wire(stalk,i%3?edge:peacock,.006,[[x,y,z],[x+h*.49,y+.018,z-h*.171],[x+h,y+.033,z-h*.58]],4)
      wire(stalk,gold,.005,[[x,y,z],[x-h*.016,y+.05,z-h*.63],[x+h*.28,y+.073,z-h*1.1]],4)
    }
    bead(stalk,sun,.25,.331,-.564,.031)
    batch(stalk);feathers.push({stalk,side})
  }
  batch(spine)
  const abdomen=[]
  let carrier=group(hull,0,0,.108)
  for(let i=0;i<7;i++){
    const g=group(carrier),r=.137-i*.015
    turned(g,i%2?jet:peacock,[[-.038,r*.62],[-.019,r],[.017,r*1.09],[.074,r*.94],[.125,r*.66]])
    rim(g,gold,0,0,.023,r*1.083,.011)
    rim(g,edge,0,0,.052,r,.006)
    bead(g,i%2?sun:opal,0,r,.059,r*.31,.018,.046,8)
    if(i===6){
      bead(g,gold,0,0,.117,.05,.05,.106,12)
      bead(g,sun,0,.013,.192,.041,.041,.103,12)
      bead(g,star,0,.014,.261,.017,.017,.06,8)
    }
    batch(g);abdomen.push(g);carrier=group(g,0,0,.088)
  }
  function update({time:t=0,fold=0,bank=0,energy=0,boost=0}={}) {
    const f=Math.max(0,Math.min(1,fold)),spread=1-f
    const a=12.9*t+.28*sin(3.12*t), glint=.5+.5*cos(4.44*t)
    hull.position.y=.018*cos(a+.53)*spread+.01*sin(4*t)
    hull.rotation.x=.183+.021*sin(a)*spread-.162*f
    for(const {g,pivot,side,front} of fins){
      const offset=front?0:-.77
      const beat=sin(a+offset)+.15*sin(2*a+offset)
      pivot.rotation.x=-(front?1.18:1.338)+f*(front?1.21:1.027)+.042*beat*spread
      g.rotation.order='YXZ'
      g.rotation.y=spread*(-.014-.19*beat-.045*bank*side)-f*(front?1.346:1.391)
      g.rotation.z=spread*(.027*beat+.02*side*bank-(front?.211:.051))-f*(front?.017:-.12)
      g.scale.x=front?.90:1
      g.scale.y=front?1-.17*f:.94-.155*f
      g.rotation.x=(front?.046:-.03)*beat*spread
    }
    for(const {joints,side} of tails){
      for(let i=0;i<joints.length;i++){
        const j=joints[i],s=t*5-i*.749+side*.17
        j.rotation.z=(.13+.048*i-.012*i*i+.087*sin(s)+.055*side*bank)*spread
        j.rotation.x=(.104*cos(s)+.083*sin(a-.53*i))*spread+f*(i===0?.099:.0)
      }
    }
    for(const {stalk,side} of feathers){
      stalk.rotation.x=.083*sin(a*.55+side*.21)-.09*f
      stalk.rotation.y=.041*cos(t*5+side*.42)+side*bank*.082+.17*f
    }
    abdomen.forEach((g,i)=>{
      g.rotation.x=.031*sin(a-.59*i)-.021-.012*f
      g.rotation.y=.033*sin(5.2*t-.37*i)-bank*.048
    })
    for(const m of membranes)m.emissiveIntensity=.24+glint*.09+energy*.27+boost*.38
    opal.emissiveIntensity=.72+.43*glint+boost*.93
    sun.emissiveIntensity=.83+.53*glint+energy*.86+boost*2.6
    star.emissiveIntensity=1.2+glint*.47+boost*2.2
  }
  update()
  return {root,update}
}
