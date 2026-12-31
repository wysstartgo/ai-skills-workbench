// Analytic dusk, a band of moving cloud shadows, illuminated shafts and distant stars.
function vault(T,scene,renderer){
 const TAU=Math.PI*2
 let seed=7819
 function rand(){seed=seed*16807%2147483647;return seed/2147483647}
 const env=document.createElement('canvas');env.width=512;env.height=256
 const g=env.getContext('2d'),ramp=g.createLinearGradient(0,0,0,256)
 ;['#21335b','#8cabc9','#fff1d2','#293450','#091932','#151020'].forEach((c,i)=>ramp.addColorStop(i/5,c))
 g.fillStyle=ramp;g.fillRect(0,0,512,256)
 for(let i=0;i<32;i++){g.fillStyle=['#fcc993','#0d1730','#fffee1','#647792'][i%4];g.fillRect(rand()*512,rand()*160,6+rand()*55,32+rand()*70)}
 const map=new T.CanvasTexture(env);map.mapping=T.EquirectangularReflectionMapping;map.colorSpace=T.SRGBColorSpace
 scene.environment=map;scene.environmentIntensity=.72
 const bytes=new Uint8Array(256*256)
 for(let i=0;i<bytes.length;i++)bytes[i]=rand()*255
 const noise=new T.DataTexture(bytes,256,256,T.RedFormat)
 noise.magFilter=noise.minFilter=T.LinearFilter;noise.wrapS=noise.wrapT=T.RepeatWrapping;noise.needsUpdate=true
 const mat=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{t:{value:0},mist:{value:noise},night:{value:1},dawn:{value:0},violet:{value:0}},vertexShader:`
 varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}
 `,fragmentShader:`
 uniform float t,dawn,violet,night;uniform sampler2D mist;varying vec3 v;
 float n(vec2 p){return texture2D(mist,(p+.5)/256.).r;}
 float f(vec2 p){return .51*n(p)+.265*n(2.07*p)+.14*n(4.21*p)+.076*n(8.7*p)+.04*n(17.5*p);}
 void main(){
 vec3 d=normalize(v);vec2 p=d.xy/max(.16,-d.z);float h=d.y+.08;
 vec3 horizon=mix(vec3(.82,.43,.28),vec3(.69,.24,.35),violet);
 vec3 c=mix(horizon,mix(vec3(.014,.028,.112),vec3(.083,.012,.14),violet),smoothstep(.0,.49,h));
 c=mix(c,vec3(.025,.037,.119),smoothstep(0.,.44,-h));
 vec2 uv=vec2(d.x,d.z)/(max(.068,abs(h+.048)))*2.3+vec2(.06,.43)*t;
 float a=f(uv)+.082*(f(d.xy*14.+t*.08)-.5);float rim=max(0.,a-f(uv+vec2(.24,-.34)));
 float cloud=smoothstep(.33,.69,a)*smoothstep(.02,.14,abs(h));
 vec3 base=mix(vec3(.047,.063,.17),vec3(.52,.245,.21),(1.-smoothstep(.005,.27,abs(h))));
 c=mix(c,base+rim*vec3(2.6,1.52,1.1),cloud*(h<0.?1.:.44));
 float dist=length(p-vec2(.49,.25));c+=vec3(1.,.51,.19)*(.095/(dist+.035)+.9*exp(-dist*dist*11.));
 float rays=n(vec2(72.*(p.x-.61*p.y)+t*.16,3.))*.045;
 c+=vec3(1.,.72,.34)*rays;
 c*=mix(vec3(1.),vec3(.14,.28,.6),night);
 c=mix(c,vec3(.99,.48,.175)+vec3(1.,.84,.5)*exp(-length(p)*2.3),dawn*.72);
 gl_FragColor=vec4(c,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`})
 const sky=new T.Mesh(new T.SphereGeometry(195,40,28),mat);sky.renderOrder=-5;scene.add(sky)
 const sun=new T.DirectionalLight(0xffdfac,2.85),rim=new T.DirectionalLight(0x82eaff,2.1)
 sun.position.set(6,7,3);rim.position.set(-5,1,-6)
 scene.add(sun,rim,new T.HemisphereLight(0xffefd5,0xaab3ea,1.55))
 const back=new T.DirectionalLight(0xff9556,1.2);back.position.set(3,3,-7);scene.add(back)
 const dust=new T.BufferGeometry(),pts=[],tints=[]
 for(let i=0;i<2900;i++){
  const a=rand()*TAU,r=rand()**.88*20+.7
  pts.push(Math.cos(a)*r,Math.sin(a)*r,-rand()*68)
  tints.push(...(i%3?[1,.64,.19]:[.42,.97,1]))
 }
 dust.setAttribute('position',new T.Float32BufferAttribute(pts,3));dust.setAttribute('color',new T.Float32BufferAttribute(tints,3))
 const stars=new T.Points(dust,new T.PointsMaterial({vertexColors:true,size:.048,transparent:true,opacity:.85,blending:T.AdditiveBlending,depthWrite:false}))
 scene.add(stars)
 const grad=document.createElement('canvas');grad.width=grad.height=192
 const ctx=grad.getContext('2d'),rg=ctx.createRadialGradient(96,96,0,96,96,96)
 ;[[0,1],[.08,.87],[.2,.46],[.55,.09],[1,0]].forEach(([s,v])=>rg.addColorStop(s,'rgba(255,255,255,'+v+')'))
 ctx.fillStyle=rg;ctx.fillRect(0,0,192,192)
 const glowMap=new T.CanvasTexture(grad)
 stars.material.map=glowMap;stars.material.size=.109;stars.material.opacity=.8
 stars.material.onBeforeCompile=shader=>{shader.vertexShader=shader.vertexShader.replace("#include <fog_vertex>","gl_PointSize=min(gl_PointSize, 11.);\n#include <fog_vertex>")}
 function glow(parent,hue,size,strength){
  const o=new T.Sprite(new T.SpriteMaterial({map:glowMap,color:hue,transparent:true,opacity:strength,depthWrite:false,blending:T.AdditiveBlending,toneMapped:false,fog:false}))
  o.scale.setScalar(size);parent.add(o);return o
 }
 const flare=glow(scene,0xffdb94,22,.55),highlight=glow(scene,0xffaf54,14,.32)
 const fog=scene.fog=new T.FogExp2(0x434465,.021)
 const dawnColor=new T.Color(0xf8a15c),midnight=new T.Color(0x263e6a),amethyst=new T.Color(0x56306a)
 return {glow,glowMap,update(cam,time,distance,dawn){
  const violet=Math.max(0,1-Math.abs(204-distance)/109)
  const night=Math.max(0,Math.min(1,(318-distance)/150))
  mat.uniforms.night.value=night;sun.intensity=2.85-night*.64;rim.intensity=2.1+night*1.25
  mat.uniforms.t.value=time;mat.uniforms.violet.value=violet;mat.uniforms.dawn.value=dawn
  sky.position.copy(cam.position)
  fog.color.copy(midnight).lerp(amethyst,violet).lerp(dawnColor,dawn)
  stars.position.z=-Math.floor((distance-6)/68)*68
  stars.rotation.z=time*.011
  flare.position.set(8,5,-distance-14);highlight.position.set(-10,-2,-distance-26)
  back.intensity=1.35+dawn*2.7
 }}
}
function obstacles(T,scene,env,events,reverse){
 const TAU=2*Math.PI
 const gold=new T.MeshStandardMaterial({color:0xffae43,metalness:.78,roughness:.24,emissive:0x8c3708,emissiveIntensity:.42})
 const navy=new T.MeshStandardMaterial({color:0x103052,roughness:.36,metalness:.57})
 const fire=new T.MeshBasicMaterial({color:0xffed94,toneMapped:false})
 const cold=new T.MeshBasicMaterial({color:0x76fff6,toneMapped:false})
 function add(parent,geo,m,z=0){const q=new T.Mesh(geo,m);q.position.z=z;parent.add(q);return q}
 const star=new T.OctahedronGeometry(.42),rim=new T.TorusGeometry(.68,.014,7,48)
 const gateBody=new T.ExtrudeGeometry(toothed(),{depth:.18,bevelSize:.038,bevelThickness:.044,bevelSegments:2})
 function toothed(){
  const s=new T.Shape()
  for(let j=0;j<=96;j++){
   const a=j*TAU/96,r=j%4<2?2.18:1.88
   s[j?'lineTo':'moveTo'](Math.cos(a)*r,Math.sin(a)*r)
  }
  const h=new T.Path();h.absarc(0,0,(reverse?1.75:1.23),0,TAU,true);s.holes.push(h);return s
 }
 function ring(parent,r,width,m,z=0){return add(parent,new T.TorusGeometry(r,width,8,88),m,z)}
 function rays(parent,count,r,width,height,material){
  const mesh=new T.InstancedMesh(star,material,count),o=new T.Object3D()
  for(let i=0;i<count;i++){
   const a=i*TAU/count;o.position.set(-r*Math.sin(a),r*Math.cos(a),.28)
   o.scale.set(width,height*(i%2?.62:1),.16);o.rotation.z=a;o.updateMatrix();mesh.setMatrixAt(i,o.matrix)
  }
  parent.add(mesh)
 }
 const items=[]
 for(const [index,e] of events.entries()){
  for(const alt of e.branch?[false,true]:[false]){
   const g=new T.Group();scene.add(g)
   const gate=e.kind==='gate',hot=gate===reverse,m=hot?fire:cold
   if(gate){
    add(g,gateBody,navy);ring(g,reverse?1.74:1.25,.049,m,.24);ring(g,reverse?1.86:1.36,.063,gold,.19)
    ring(g,1.83,.04,gold,.25);ring(g,2.32,.014,m,.05)
    rays(g,24,reverse?1.96:1.6,.24,.54,gold);rays(g,12,2.29,.19,.59,m)
    const halo=env.glow(g,hot?0xff932d:0x13ebff,5,.25);halo.position.z=.2
   }else{
    const jewel=add(g,star,gold);jewel.scale.set(.73,1.36,.73)
    const core=add(g,star,m,.23);core.scale.set(.39,.94,.33)
    const halo=env.glow(g,hot?0xff8a19:0x15feff,3.65,.91);halo.position.z=.5
    ring(g,.685,.044,navy,-.024);add(g,rim,alt?cold:gold,.024);rays(g,8,.61,.12,.43,m)
    if(alt){add(g,rim,fire).scale.setScalar(1.34);g.scale.setScalar(.76)}
   }
   items.push({g,e,alt,gate,index})
  }
 }
 const end=new T.Group();end.position.z=-427;scene.add(end)
 const sphere=add(end,new T.SphereGeometry(2.6,36,28),new T.MeshStandardMaterial({color:0x532c18,metalness:.84,roughness:.3,emissive:0xff7209}))
 ring(end,2.7,.11,fire);ring(end,3.15,.048,gold);ring(end,4.76,.05,gold)
 rays(end,32,3.89,.44,2.5,gold);rays(end,32,4.8,.14,2.28,fire)
 const aura=env.glow(end,0xffad39,22,.85);aura.position.z=3
 return (d,t,idx,dawn)=>{
  for(const {g,e,gate,alt,index} of items){
   const delta=e.d-d
   g.visible=idx>=0&&(index>=idx||gate&&index===idx-1&&delta>-2.25)&&delta<43
   if(!g.visible)continue
   g.position.set(alt?-e.x:e.x+e.swing*Math.sin(t*1.6+index),alt?-e.y:e.y,-e.d)
   g.rotation.z=t*(gate?.57:.44)*(index%2?-1:1)
   const lastGate=events[index-1]
   const reveal=gate||lastGate?.kind!=='gate'?1:.55+.45*Math.max(0,Math.min(1,(d-lastGate.d+3)/6))
   const k=delta<0?1+.79*delta*delta:Math.min(1,(43-delta)/8)
   g.scale.setScalar((alt?.72:1)*k*reveal*(gate?1:1+.08*Math.sin(t*4+index)))
  }
  end.visible=d>328;end.rotation.z=t*.086;sphere.material.emissiveIntensity=.055+Math.max(0,dawn-.54)*6.5
  aura.material.opacity=.07+.76*dawn
 }
}
