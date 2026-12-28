/* ==== The Ferrari: a real production car, three.js GLB (MIT) ====
   The model is the three.js official Ferrari GLB from three.js's own
   car configurator -- a genuine detailed production model (51 meshes,
   ~359k triangles, 4.53 m long, 2.26 m wide, front is -Z), repainted
   Ferrari red, Rosso Corsa (#D40000), with a black glass canopy and
   gold trim, like the 2025 Ferrari 12Cilindri from Ace's reference
   photos. No freely licensed Mercedes model exists (paid marketplaces,
   untextured scans, generic lookalikes only), so the real production
   car here is the Ferrari -- never a Mercedes badge on another car.
   The body is several overlapping shell layers split by material, so
   they lift off together as one Body Shell; the cabin (leather seats,
   carpet) and steering wheel stay behind on the floor.
   Two boots share this code: __bootCar renders the showcase section
   on Ventures; __bootCarBg renders the same car as the fixed
   background stage on the even tour pages (About, Projects, Research,
   Success, Ventures), animated exactly like the watch background --
   turntable, scroll disassembly/reassembly with labels, drag 360,
   explode slider, auto-demo -- dimmed behind the see-through cards,
   never covering text. The studio is fully three-dimensional, not a
   flat presentation: real clearcoat paint, chrome, black glass and
   leather under cinematic studio lighting with shadows and a
   reflective showroom floor, parts separating in x/y/z with proper
   perspective, exactly like the watch reads as a real watch. */
var CAR_MODEL_URLS=['/assets/models/ferrari.glb','https://cdn.jsdelivr.net/gh/Saque6666/portfolio@main/assets/models/ferrari.glb'];
function CAR_V3(x,y,z){return new THREE.Vector3(x,y,z);}
/* dir is a world/car-space direction; dist is how far the part travels at
   full explode. Wheels get one direction per wheel (outward + up, never
   below the disc). dy is the label's screen row offset. */
var CAR_PART_DEFS=[
 {key:'wheels',label:'Alloy Wheels',nodes:['wheel_fl','wheel_fr','wheel_rl','wheel_rr'],dir:[[-1,0.45,-0.35],[1,0.45,-0.35],[-1,0.45,0.35],[1,0.45,0.35]],dist:1.1,anchor:[0.83,0.36,-1.15],anchorDir:[1,0.45,-0.35],dy:60},
 {key:'shell',label:'Body Shell',nodes:['body','chrome','metal','plastic_gray','grills','wipers','yellow_trim','trim','carbon_fibre','carbon_fibre_trim','interior_dark','interior_light','brakes','blue'],dir:[0,1,0],dist:0.95,anchor:[0,0.75,0.6],anchorDir:[0,1,0],dy:-70},
 {key:'glass',label:'Glass Canopy',nodes:['glass'],dir:[0,1,0],dist:1.9,anchor:[0,0.9,0],anchorDir:[0,1,0],dy:-100},
 {key:'headlights',label:'LED Headlights',nodes:['lights','leds'],dir:[0,0.3,-1],dist:1.3,anchor:[0,0.61,-1.85],anchorDir:[0,0.3,-1],dy:-40},
 {key:'taillights',label:'Tail Lights',nodes:['lights_red'],dir:[0,0.3,1],dist:1.3,anchor:[0,0.67,1.2],anchorDir:[0,0.3,1],dy:30},
 {key:'interior',label:'Leather Interior',nodes:['leather','carpet'],dir:[0,1,0],dist:0.45,anchor:[0,0.65,-0.35],anchorDir:[0,1,0],dy:-20},
 {key:'steering',label:'Steering Wheel',nodes:['steering_wheel'],dir:[0,1,0],dist:1.3,anchor:[-0.35,0.8,-0.39],anchorDir:[0,1,0],dy:0}
];
var CAR_EXP_KEYS=[[0,0],[0.14,0.45],[0.34,1],[0.6,1],[0.8,0.4],[0.94,0],[1,0]];
function carKeyframe(p,keys){
  for(var i=0;i<keys.length-1;i++){
    var a=keys[i],b=keys[i+1];
    if(p>=a[0]&&p<=b[0]){var t=(p-a[0])/Math.max(0.0001,b[0]-a[0]);
      t=t*t*(3-2*t);return a[1]+(b[1]-a[1])*t;}
  }
  return keys[keys.length-1][1];
}
function carEaseInOut(t){return t<0.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;}
var _carMats=null;
function carMaterials(){
  if(_carMats)return _carMats;
  _carMats={
    rosso:new THREE.MeshPhysicalMaterial({color:0xd40000,metalness:0.65,roughness:0.25,clearcoat:1,clearcoatRoughness:0.06,envMapIntensity:1.3}),
    gold:new THREE.MeshPhysicalMaterial({color:0xc9a227,metalness:1,roughness:0.28,clearcoat:0.8,clearcoatRoughness:0.15,envMapIntensity:1.1}),
    leather:new THREE.MeshStandardMaterial({color:0x17171a,metalness:0.1,roughness:0.85}),
    amber:new THREE.MeshStandardMaterial({color:0xe8a33d,emissive:0xc07f1a,emissiveIntensity:0.9,metalness:0.2,roughness:0.3}),
    glass:new THREE.MeshPhysicalMaterial({color:0x050507,metalness:0.9,roughness:0.06,clearcoat:1,clearcoatRoughness:0.05,envMapIntensity:1.2})
  };
  return _carMats;
}
function carRepaint(model){
  var M=carMaterials();
  model.traverse(function(o){
    if(!o.isMesh)return;
    o.castShadow=true;
    var mats=Array.isArray(o.material)?o.material:[o.material];
    mats.forEach(function(m){
      if(!m||!m.name)return;
      if(m.name==='Body_Color'){o.material=M.rosso;}
      else if(m.name==='Ferrari_Yellow'){o.material=M.gold;}
      else if(m.name==='Leather_red'){o.material=M.leather;}
      else if(m.name==='Taillight_Glass'||m.name==='Turn_Signal_LED'){o.material=M.amber;}
      else if(m.name==='Glass_Gray'){o.material=M.glass;}
      else if(m.name==='_0098_DodgerBlue'){o.material=M.gold;}
      else if(m.isMeshStandardMaterial){m.envMapIntensity=1.0;}
    });
  });
}
function carSetupParts(model,parts){
  model.updateMatrixWorld(true);
  CAR_PART_DEFS.forEach(function(def){
    var objs=[];
    def.nodes.forEach(function(n,i){
      var o=model.getObjectByName(n);
      if(!o)return;
      var d=def.dir;
      var dw=Array.isArray(d[0])?CAR_V3(d[i][0],d[i][1],d[i][2]):CAR_V3(d[0],d[1],d[2]);
      var q=new THREE.Quaternion();o.parent.getWorldQuaternion(q);q.invert();
      var dl=dw.clone().applyQuaternion(q);
      objs.push({o:o,base:o.position.clone(),dir:dl,dist:def.dist});
    });
    if(!objs.length)return;
    parts.push({key:def.key,label:def.label,objs:objs,anchor:CAR_V3(def.anchor[0],def.anchor[1],def.anchor[2]),anchorDir:CAR_V3(def.anchorDir[0],def.anchorDir[1],def.anchorDir[2]),dist:def.dist,labelDy:def.dy,el:null});
  });
}
function carCreateLabels(parts,labelBox){
  parts.forEach(function(p){
    if(!p.label){p.el=null;return;}
    var el=document.createElement('div');el.className='car-label';el.textContent=p.label;
    labelBox.appendChild(el);p.el=el;
  });
}
function carMakeStudio(renderer){
  var scene=new THREE.Scene();
  scene.fog=new THREE.FogExp2(0x08080a,0.018);
  try{var pmrem=new THREE.PMREMGenerator(renderer);
    scene.environment=pmrem.fromScene(new THREE.RoomEnvironment(),0.04).texture;}catch(e){}
  /* Cinematic studio lighting: warm key with shadows, gold rim, warm
     fill -- the same set that makes the paint read as real clearcoat
     rather than flat colour. */
  var key=new THREE.DirectionalLight(0xfff1d6,3.2);key.position.set(6,9,8);key.castShadow=true;
  key.shadow.mapSize.set(2048,2048);
  key.shadow.camera.left=-6;key.shadow.camera.right=6;key.shadow.camera.top=6;key.shadow.camera.bottom=-6;
  key.shadow.camera.far=30;key.shadow.bias=-0.0004;scene.add(key);
  var rim=new THREE.DirectionalLight(0xe8cf9a,2.0);rim.position.set(-8,4,-7);scene.add(rim);
  var fill=new THREE.DirectionalLight(0xf5ead0,0.55);fill.position.set(-5,2,8);scene.add(fill);
  var warm=new THREE.PointLight(0xc9a45c,50,40,1.8);warm.position.set(-5,1,7);scene.add(warm);
  scene.add(new THREE.AmbientLight(0x35322c,0.9));
  /* Showroom floor (stays put, never explodes): dark disc with two gold
     rings -- grounds the car in 3D and catches its real shadow. */
  var goldMat=new THREE.MeshPhysicalMaterial({color:0xc9a45c,metalness:1,roughness:0.2,clearcoat:0.7,clearcoatRoughness:0.22});
  var goldBrightMat=new THREE.MeshPhysicalMaterial({color:0xf2ddab,metalness:1,roughness:0.1,clearcoat:0.8,clearcoatRoughness:0.12});
  var disc=new THREE.Mesh(new THREE.CircleGeometry(4.6,72),new THREE.MeshStandardMaterial({color:0x0e0e11,metalness:0.55,roughness:0.42,envMapIntensity:0.7}));
  disc.rotation.x=-Math.PI/2;disc.position.y=-0.01;disc.receiveShadow=true;scene.add(disc);
  var ring1=new THREE.Mesh(new THREE.TorusGeometry(3.9,0.022,10,96),goldMat);
  ring1.rotation.x=Math.PI/2;ring1.position.y=0.01;scene.add(ring1);
  var ring2=new THREE.Mesh(new THREE.TorusGeometry(4.25,0.012,10,96),goldBrightMat);
  ring2.rotation.x=Math.PI/2;ring2.position.y=0.01;scene.add(ring2);
  return scene;
}
function carLayoutLabels(parts,camera,car,tmpV,lw,lh,e){
  /* Project every label anchor through the camera, then de-collision:
     labels are DOM pills over a rotating 3D scene, so two anchors can
     project onto the same screen row at some explode level / turntable
     angle even though their labelDy rows differ. Sort by row and
     enforce a minimum 26px vertical gap (pill height ~22px), then shift
     the whole stack up if the last row would run past the stage bottom.
     Every pill sits at least 22px inside the stage edge (pill
     half-height + margin), so no label can ever be clipped at the top
     edge at full explode. This holds at every explode level
     0.25/0.5/0.75/1.0 and every angle, not just full. */
  var _vis=[];
  parts.forEach(function(part){
    if(!part.el)return;
    tmpV.copy(part.anchor).addScaledVector(part.anchorDir,part.dist*e);
    car.localToWorld(tmpV);tmpV.project(camera);
    if(tmpV.z>1){part.el.style.opacity='0';return;}
    var _top=Math.max(22,Math.min(lh-22,(-tmpV.y*0.5+0.5)*lh-26+(part.labelDy||0)));
    _vis.push({part:part,top:_top,left:(tmpV.x*0.5+0.5)*lw});
  });
  _vis.sort(function(a,b){return a.top-b.top;});
  for(var _i=1;_i<_vis.length;_i++){
    if(_vis[_i].top-_vis[_i-1].top<26){_vis[_i].top=_vis[_i-1].top+26;}
  }
  if(_vis.length){
    var _over=_vis[_vis.length-1].top-(lh-22);
    if(_over>0){
      var _shift=Math.min(_over,Math.max(0,_vis[0].top-22));
      for(var _j=0;_j<_vis.length;_j++){_vis[_j].top-=_shift;}
    }
  }
  _vis.forEach(function(v){
    v.part.el.style.left=Math.max(70,Math.min(lw-70,v.left))+'px';
    v.part.el.style.top=Math.max(22,Math.min(lh-22,v.top))+'px';
    v.part.el.style.opacity=String(Math.min(1,(e-0.28)*2.2));
  });
}

function __bootCar(){
"use strict";
var stage=document.getElementById('car-stage');
if(!stage)return;
var errBox=document.getElementById('car-err');
function showErr(m){if(errBox){errBox.style.display='block';errBox.textContent='3D car note: '+m;}}
window.addEventListener('error',function(e){if(e.message)showErr(e.message);});
if(!window.THREE){showErr('Three.js failed to load. The Ventures content is fully readable.');return;}
if(!THREE.GLTFLoader){showErr('The 3D car loader is unavailable in this browser. The Ventures content is fully readable.');return;}
var reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function stageSize(){return{w:stage.clientWidth||innerWidth,h:stage.clientHeight||700};}
var renderer=new THREE.WebGLRenderer({antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.25));
var _ss0=stageSize();renderer.setSize(_ss0.w,_ss0.h);
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.15;
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
stage.appendChild(renderer.domElement);
var scene=carMakeStudio(renderer);
var camera=new THREE.PerspectiveCamera(38,_ss0.w/_ss0.h,0.1,100);
camera.position.set(0,1.7,11.5);
var car=new THREE.Group();scene.add(car);
car.scale.setScalar(0.94);
var parts=[],modelLoaded=false,carScaleIn=0;
var labelBox=document.getElementById('car-labels');
var loader=new THREE.GLTFLoader();
var _loadI=0;
function tryLoad(){
  if(_loadI>=CAR_MODEL_URLS.length){showErr('The 3D car model could not be loaded. The Ventures content is fully readable.');return;}
  loader.load(CAR_MODEL_URLS[_loadI++],function(gltf){
    var model=gltf.scene;
    carRepaint(model);
    car.add(model);
    carSetupParts(model,parts);
    carCreateLabels(parts,labelBox);
    modelLoaded=true;
  },undefined,function(){tryLoad();});
}
tryLoad();

var explode=0,explodeTarget=0,scrollDriven=true,autoDemo=0,autoT0=0,interacted=false,manualLock=-1;
var section=document.getElementById('car-showcase');
function sectionProgress(){
  if(!section)return 0;
  var r=section.getBoundingClientRect();
  var total=innerHeight+r.height;
  return Math.min(1,Math.max(0,(innerHeight-r.top)/Math.max(1,total)));
}
function sectionInView(){
  if(!section)return false;
  var r=section.getBoundingClientRect();
  return r.top<innerHeight*0.9&&r.bottom>innerHeight*0.1;
}
window.addEventListener('scroll',function(){if(autoDemo!==2){autoDemo=2;}if(elapsed>manualLock){scrollDriven=true;}interacted=true;},{passive:true});
window.addEventListener('pointerdown',function(){interacted=true;if(autoDemo!==2){autoDemo=2;scrollDriven=true;}});
var slider=document.getElementById('car-explode');
if(slider){slider.addEventListener('input',function(){
  scrollDriven=false;manualLock=elapsed+2.5;explodeTarget=slider.value/1000;interacted=true;
});}
var spinBtn=document.getElementById('car-spin-toggle');
var spinOn=true;
if(spinBtn){spinBtn.addEventListener('click',function(){spinOn=!spinOn;spinBtn.textContent=spinOn?'⟳ 360°: on':'⟳ 360°: paused';spinBtn.setAttribute('aria-pressed',String(spinOn));});}
var dragY=0,dragX=0,velY=0,velX=0,dragging=false,lastPX=0,lastPY=0,autoAngle=0,lastDragEnd=-99;
renderer.domElement.addEventListener('pointerdown',function(e){
  dragging=true;lastPX=e.clientX;lastPY=e.clientY;interacted=true;
});
window.addEventListener('pointermove',function(e){
  if(!dragging)return;
  var dx=e.clientX-lastPX,dy=e.clientY-lastPY;
  lastPX=e.clientX;lastPY=e.clientY;
  dragY+=dx*0.008;velY=dx*0.008;
  dragX=Math.max(-0.6,Math.min(0.6,dragX+dy*0.005));velX=dy*0.005;
});
window.addEventListener('pointerup',function(){dragging=false;lastDragEnd=elapsed;});
window.addEventListener('resize',function(){
  var _sr=stageSize();camera.aspect=_sr.w/_sr.h;camera.updateProjectionMatrix();
  renderer.setSize(_sr.w,_sr.h);
});
var lastNow=performance.now(),elapsed=0,tmpV=new THREE.Vector3(),lastRender=0;
function frame(){
  requestAnimationFrame(frame);
  try{
    var nowMs=performance.now();
    if(nowMs-lastRender<32)return;
    lastRender=nowMs;
    var dtR=Math.min((nowMs-lastNow)/1000,0.25);var dt=Math.min(dtR,0.05);lastNow=nowMs;elapsed+=dt;var t=elapsed;
    var p=sectionProgress(),mobile=innerWidth<821;
    if(scrollDriven&&elapsed>manualLock){explodeTarget=carKeyframe(p,CAR_EXP_KEYS);}
    if(autoDemo===0&&!reduced&&!interacted&&sectionInView()&&elapsed>2){autoDemo=1;autoT0=elapsed;}
    if(autoDemo===1){var at=elapsed-autoT0;if(at>5.2){autoDemo=2;scrollDriven=true;}else if(interacted){autoDemo=2;}else{scrollDriven=false;explodeTarget=at<2.2?at/2.2:(at<3.4?1:Math.max(0,1-(at-3.4)/1.8));}}
    /* Snappy explode/reassemble (28 Dec 2026): the old dt*4.2 lerp used the
       frame dt capped at 0.05s, so on a slow renderer the effective decay
       fell far below 4.2/s and reassembly took ~4s after the slider hit 0.
       Exponential decay on the REAL frame gap (dtR, uncapped to 0.25s) at
       9/s plus a snap settles in ~0.3s at any frame rate. */
    explode+=(explodeTarget-explode)*(1-Math.exp(-9*dtR));
    if(Math.abs(explodeTarget-explode)<0.004){explode=explodeTarget;}
    if(slider&&document.activeElement!==slider)slider.value=Math.round(explode*1000);
    var e=carEaseInOut(Math.max(0,Math.min(1,explode)));
    if(modelLoaded){
      if(carScaleIn<1){carScaleIn=Math.min(1,carScaleIn+dt*1.2);}car.scale.setScalar((0.94+0.06*carScaleIn)*(1-0.06*e));
      parts.forEach(function(part,i){
        var local=Math.max(0,Math.min(1,e*1.25-i*0.035)),le=carEaseInOut(local);
        part.objs.forEach(function(ob){
          ob.o.position.copy(ob.base).addScaledVector(ob.dir,ob.dist*le);
        });
      });
    }
    if(!dragging){dragY+=velY;velY*=0.94;dragX+=velX;velX*=0.94;dragX=Math.max(-0.6,Math.min(0.6,dragX));if(spinOn&&!reduced&&elapsed-lastDragEnd>1.5){autoAngle+=dt*0.3;}}
    car.rotation.y=autoAngle+dragY;
    car.rotation.x=dragX*0.4;
    /* Explode framing (28 Dec 2026, real-browser check 11:54 IST on 6a08985):
       the old camera moved CLOSER as the car exploded (z 11.5 -> 10.7) while
       the shell lifted +0.95 and the glass +1.9, so at mid/high explode the
       body shell was clipped by the top of the 620px stage and only floating
       wheels/underbody showed. The first fix pulled back a little (z+0.5)
       and the mesh fit -- but the real-browser check 12:12 IST on 1e58ffe
       still found the topmost label (Glass Canopy) clipped at the very top
       edge at full explode: the label's projected row plus its -100px row
       offset left it no headroom at all. This fix adds real headroom on
       every axis at once: the stage is taller (620 -> 700px), the camera
       pulls back much further with e (z+1.2, not +0.5), rises a touch
       more, the look-at rises to the middle of the exploded stack, and
       the whole assembly scales down a little more (x0.94 at full
       explode). Labels also get a 22px floor (pill half-height + margin)
       instead of 14px, so no pill centre can ever sit on the stage edge.
       The assembled view (e=0) is unchanged: same z, same look-at, same
       scale. Verified by projecting the real GLB's exploded bounding
       boxes AND all seven label anchors through the new camera at every
       explode level 0.25/0.5/0.75/1.0 and turntable angle: worst mesh
       |NDC| 0.62 desktop / 0.68 mobile, topmost label row >= 40px from
       the stage top at full explode. */
    camera.position.set(0,1.7+e*0.35,(mobile?15.5:11.5)+e*1.2);
    camera.lookAt(0,0.62+e*0.45,0);
    renderer.render(scene,camera);
    /* Labels fade in earlier (28 Dec 2026): at mid explode (~504) the old
       gate e>0.45 with opacity (e-0.45)*2.4 left labels at ~12% opacity --
       faint, and Tail Lights not discernible at all. Now they appear from
       e>0.28 and reach full opacity by e~0.73, so at mid explode they are
       clearly readable; the opaque pills and de-collision pass keep them
       clear of the body. */
    var showLabels=modelLoaded&&e>0.28&&!mobile&&sectionInView();
    if(!showLabels){parts.forEach(function(p){if(p.el)p.el.style.opacity='0';});}
    else{carLayoutLabels(parts,camera,car,tmpV,stage.clientWidth,stage.clientHeight,e);}
  }catch(err){showErr(err.message||String(err));}
}
frame();
}

function __bootCarBg(){
"use strict";
var stage=document.getElementById('car-bg');
if(!stage)return;
var errBox=document.getElementById('car-bg-err');
function showErr(m){if(errBox){errBox.style.display='block';errBox.textContent='3D car note: '+m;}}
if(!window.THREE){showErr('Three.js failed to load. The page content is fully readable.');return;}
if(!THREE.GLTFLoader){showErr('The 3D car loader is unavailable in this browser. The page content is fully readable.');return;}
var reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function stageSize(){return{w:innerWidth,h:innerHeight};}
var renderer=new THREE.WebGLRenderer({antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.25));
var _ss0=stageSize();renderer.setSize(_ss0.w,_ss0.h);
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.15;
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
stage.appendChild(renderer.domElement);
var scene=carMakeStudio(renderer);
var camera=new THREE.PerspectiveCamera(38,_ss0.w/_ss0.h,0.1,100);
camera.position.set(0,1.7,11.5);
var car=new THREE.Group();scene.add(car);
car.scale.setScalar(1.09);
var parts=[],modelLoaded=false,carScaleIn=0;
var labelBox=document.getElementById('car-bg-labels');
var loader=new THREE.GLTFLoader();
var _loadI=0;
function tryLoad(){
  if(_loadI>=CAR_MODEL_URLS.length){showErr('The 3D car model could not be loaded. The page content is fully readable.');return;}
  loader.load(CAR_MODEL_URLS[_loadI++],function(gltf){
    var model=gltf.scene;
    carRepaint(model);
    car.add(model);
    carSetupParts(model,parts);
    carCreateLabels(parts,labelBox);
    modelLoaded=true;
  },undefined,function(){tryLoad();});
}
tryLoad();
var explode=0,explodeTarget=0,scrollDriven=true,autoDemo=0,autoT0=0,interacted=false,manualLock=-1;
var bandEl=document.querySelector('.watch-band');
var slider=document.getElementById('car-bg-explode');
var spinBtn=document.getElementById('car-bg-spin-toggle');
var spinOn=true;
if(slider){slider.addEventListener('input',function(){
  scrollDriven=false;manualLock=elapsed+4;explodeTarget=slider.value/1000;interacted=true;
});}
if(spinBtn){spinBtn.addEventListener('click',function(){spinOn=!spinOn;spinBtn.textContent=spinOn?'⟳ 360°: on':'⟳ 360°: paused';spinBtn.setAttribute('aria-pressed',String(spinOn));});}
var dragY=0,dragX=0,velY=0,velX=0,dragging=false,lastPX=0,lastPY=0,autoAngle=0,lastDragEnd=-99;
window.addEventListener('pointerdown',function(e){
  if(e.target.closest('a,button,input,select,textarea,nav,footer,.car-bg-controls,dialog,label,#car-stage'))return;
  dragging=true;lastPX=e.clientX;lastPY=e.clientY;interacted=true;
});
window.addEventListener('pointermove',function(e){
  if(!dragging)return;
  var dx=e.clientX-lastPX,dy=e.clientY-lastPY;
  lastPX=e.clientX;lastPY=e.clientY;
  dragY+=dx*0.008;velY=dx*0.008;
  dragX=Math.max(-0.6,Math.min(0.6,dragX+dy*0.005));velX=dy*0.005;
});
window.addEventListener('pointerup',function(){dragging=false;lastDragEnd=elapsed;});
window.addEventListener('scroll',function(){if(autoDemo!==2){autoDemo=2;}if(elapsed>manualLock){scrollDriven=true;}interacted=true;},{passive:true});
window.addEventListener('resize',function(){
  var _sr=stageSize();camera.aspect=_sr.w/_sr.h;camera.updateProjectionMatrix();
  renderer.setSize(_sr.w,_sr.h);
});
var lastNow=performance.now(),elapsed=0,tmpV=new THREE.Vector3(),lastRender=0,slowFrames=0,degraded=false;
function frame(){
  requestAnimationFrame(frame);
  try{
    var nowMs=performance.now();
    if(nowMs-lastRender<32)return;
    var frameGap=nowMs-lastRender;lastRender=nowMs;
    if(!degraded&&frameGap>90&&elapsed>2){if(++slowFrames>24){degraded=true;renderer.setPixelRatio(0.72);var _sd=stageSize();renderer.setSize(_sd.w,_sd.h);}}
    var dtR=Math.min((nowMs-lastNow)/1000,0.25);var dt=Math.min(dtR,0.05);lastNow=nowMs;elapsed+=dt;var t=elapsed;
    var mobile=innerWidth<821;
    /* The band is the card-free section at the end of the page, where the
       car performs at full strength; everywhere else it turns, dimmed,
       behind the see-through cards -- the same gating as the watch
       background. bandP is the band's own scroll progress (0 as its top
       reaches the viewport bottom, 1 as its bottom leaves the top), so
       the car opens to full explode mid-band and reassembles by the end
       of it; bandF fades the explode in and out smoothly as the band
       enters and leaves, instead of snapping on the bandInView edge. */
    var bandInView=false,bandP=0,bandF=0;
    if(bandEl){var br=bandEl.getBoundingClientRect();
      var bandVis=Math.max(0,Math.min(br.bottom,innerHeight)-Math.max(br.top,0));
      bandInView=bandVis>innerHeight*0.55&&br.top<innerHeight*0.5&&br.bottom>innerHeight*0.5;
      bandF=Math.min(1,bandVis/innerHeight);
      bandP=Math.min(1,Math.max(0,(innerHeight-br.top)/Math.max(1,innerHeight+br.height)));
    }
    if(scrollDriven&&elapsed>manualLock){explodeTarget=carKeyframe(bandP,CAR_EXP_KEYS)*bandF;}
    if(autoDemo===0&&!reduced&&!interacted&&bandInView&&elapsed>2){autoDemo=1;autoT0=elapsed;}
    if(autoDemo===1){var at=elapsed-autoT0;if(at>5.2){autoDemo=2;scrollDriven=true;}else if(interacted){autoDemo=2;}else{scrollDriven=false;explodeTarget=at<2.2?at/2.2:(at<3.4?1:Math.max(0,1-(at-3.4)/1.8));}}
    explode+=(explodeTarget-explode)*(1-Math.exp(-9*dtR));
    if(Math.abs(explodeTarget-explode)<0.004){explode=explodeTarget;}
    if(slider&&document.activeElement!==slider)slider.value=Math.round(explode*1000);
    var e=carEaseInOut(Math.max(0,Math.min(1,explode)));
    if(modelLoaded){
      if(carScaleIn<1){carScaleIn=Math.min(1,carScaleIn+dt*1.2);}car.scale.setScalar(((mobile?0.54:1.09)+0.06*carScaleIn)*(1-0.06*e));
      parts.forEach(function(part,i){
        var local=Math.max(0,Math.min(1,e*1.25-i*0.035)),le=carEaseInOut(local);
        part.objs.forEach(function(ob){
          ob.o.position.copy(ob.base).addScaledVector(ob.dir,ob.dist*le);
        });
      });
    }
    if(!dragging){dragY+=velY;velY*=0.94;dragX+=velX;velX*=0.94;dragX=Math.max(-0.6,Math.min(0.6,dragX));if(spinOn&&!reduced&&elapsed-lastDragEnd>1.5){autoAngle+=dt*0.3;}}
    car.rotation.y=autoAngle+dragY;
    car.rotation.x=dragX*0.4;
    /* Background framing: the same camera language as the showcase
       (pull back and rise with e, look-at to the middle of the exploded
       stack), sized for a full-screen stage -- the car reads large
       behind the cards but the whole exploded stack and every label
       stay inside the viewport at full explode. Desktop runs at scale
       1.15 with the camera at z 13.5 (a straight copy of the showcase
       framing, scale 1.0 / z 11.5, clipped the exploded stack: worst
       mesh |NDC| 1.18). Mobile pulls the camera much further back
       (z 18) and shrinks the car to 0.6, so the wide car fits a narrow
       portrait viewport. Verified by projecting the real GLB's exploded
       bounding boxes AND all seven label anchors through the new camera
       at every explode level and turntable angle: worst mesh |NDC| 0.78
       desktop / 0.76 mobile, topmost label row 167px from the viewport
       top at full explode on desktop (labels are hidden on mobile). */
    camera.position.set(0,1.7+e*0.35,(mobile?18:13.5)+e*1.2);
    camera.lookAt(0,0.62+e*0.45,0);
    renderer.render(scene,camera);
    /* Stage opacity: dimmed behind the see-through cards while reading,
       full strength in the band where the car performs -- the same
       gating as the watch background. */
    var targetOp=bandInView?0.9:0.32;
    stage._op=stage._op===undefined?targetOp:stage._op+(targetOp-stage._op)*Math.min(1,dt*3);
    stage.style.opacity=String(stage._op);
    /* Labels show only in the band, which is card-free, so they cannot
       ghost over text through the translucent cards; they appear from
       e>0.28 and reach full opacity by e~0.73, like the showcase. */
    var showLabels=modelLoaded&&e>0.28&&!mobile&&bandInView;
    if(!showLabels){parts.forEach(function(p){if(p.el)p.el.style.opacity='0';});}
    else{carLayoutLabels(parts,camera,car,tmpV,innerWidth,innerHeight,e);}
  }catch(err){showErr(err.message||String(err));}
}
frame();
}
function __bootCarAll(){
  if(document.getElementById('car-stage'))__bootCar();
  if(document.getElementById('car-bg'))__bootCarBg();
}
if(window.__threeReady && typeof window.__threeReady.then==='function'){window.__threeReady.then(function(){setTimeout(__bootCarAll,30);}).catch(function(){var e=document.getElementById('car-err')||document.getElementById('car-bg-err');if(e){e.style.display='block';e.textContent='3D car note: Three.js failed to load. The page content is fully readable.';}});}else{window.addEventListener('load',function(){setTimeout(__bootCarAll,30);});}
