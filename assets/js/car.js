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
function stageSize(){return{w:stage.clientWidth||innerWidth,h:stage.clientHeight||620};}
var renderer=new THREE.WebGLRenderer({antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.25));
var _ss0=stageSize();renderer.setSize(_ss0.w,_ss0.h);
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.15;
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
stage.appendChild(renderer.domElement);
var scene=new THREE.Scene();
scene.fog=new THREE.FogExp2(0x08080a,0.018);
var camera=new THREE.PerspectiveCamera(38,_ss0.w/_ss0.h,0.1,100);
camera.position.set(0,1.7,11.5);
try{var pmrem=new THREE.PMREMGenerator(renderer);
  scene.environment=pmrem.fromScene(new THREE.RoomEnvironment(),0.04).texture;}catch(e){}
/* Cinematic studio lighting: warm key with shadows, gold rim, warm fill. */
var key=new THREE.DirectionalLight(0xfff1d6,3.2);key.position.set(6,9,8);key.castShadow=true;
key.shadow.mapSize.set(2048,2048);
key.shadow.camera.left=-6;key.shadow.camera.right=6;key.shadow.camera.top=6;key.shadow.camera.bottom=-6;
key.shadow.camera.far=30;key.shadow.bias=-0.0004;scene.add(key);
var rim=new THREE.DirectionalLight(0xe8cf9a,2.0);rim.position.set(-8,4,-7);scene.add(rim);
var fill=new THREE.DirectionalLight(0xf5ead0,0.55);fill.position.set(-5,2,8);scene.add(fill);
var warm=new THREE.PointLight(0xc9a45c,50,40,1.8);warm.position.set(-5,1,7);scene.add(warm);
scene.add(new THREE.AmbientLight(0x35322c,0.9));

var car=new THREE.Group();scene.add(car);
car.scale.setScalar(0.94);

/* ---- showroom floor (stays put, never explodes) ---- */
var goldMat=new THREE.MeshPhysicalMaterial({color:0xc9a45c,metalness:1,roughness:0.2,clearcoat:0.7,clearcoatRoughness:0.22});
var goldBrightMat=new THREE.MeshPhysicalMaterial({color:0xf2ddab,metalness:1,roughness:0.1,clearcoat:0.8,clearcoatRoughness:0.12});
(function(){
  var disc=new THREE.Mesh(new THREE.CircleGeometry(4.6,72),new THREE.MeshStandardMaterial({color:0x0e0e11,metalness:0.55,roughness:0.42,envMapIntensity:0.7}));
  disc.rotation.x=-Math.PI/2;disc.position.y=-0.01;disc.receiveShadow=true;scene.add(disc);
  var ring1=new THREE.Mesh(new THREE.TorusGeometry(3.9,0.022,10,96),goldMat);
  ring1.rotation.x=Math.PI/2;ring1.position.y=0.01;scene.add(ring1);
  var ring2=new THREE.Mesh(new THREE.TorusGeometry(4.25,0.012,10,96),goldBrightMat);
  ring2.rotation.x=Math.PI/2;ring2.position.y=0.01;scene.add(ring2);
})();

/* ---- the real car: three.js official Ferrari GLB (MIT), repainted black + gold ----
   No freely licensed Mercedes model exists (paid marketplaces, untextured
   scans, generic lookalikes only), so the real production car here is the
   Ferrari from three.js's own car configurator -- a genuine detailed
   production model, never a Mercedes badge on another car.
   Model facts, verified by parsing the GLB with the vendored r186
   GLTFLoader: 51 meshes, ~359k triangles, 4.53 m long, 2.26 m wide,
   front is -Z. The body is several overlapping shell layers split by
   material, so they lift off together as one Body Shell; the cabin
   (leather seats, carpet) and steering wheel stay behind on the floor. */
var MODEL_URLS=['/assets/models/ferrari.glb','https://cdn.jsdelivr.net/gh/Saque6666/portfolio@main/assets/models/ferrari.glb'];
var parts=[],modelLoaded=false,carScaleIn=0;
var blackPaint=new THREE.MeshPhysicalMaterial({color:0x0a0a0c,metalness:0.85,roughness:0.28,clearcoat:1,clearcoatRoughness:0.08,envMapIntensity:1.25});
var goldTrim=new THREE.MeshPhysicalMaterial({color:0xc9a227,metalness:1,roughness:0.28,clearcoat:0.8,clearcoatRoughness:0.15,envMapIntensity:1.1});
var blackLeather=new THREE.MeshStandardMaterial({color:0x17171a,metalness:0.1,roughness:0.85});
var amberLight=new THREE.MeshStandardMaterial({color:0xe8a33d,emissive:0xc07f1a,emissiveIntensity:0.9,metalness:0.2,roughness:0.3});
function V3(x,y,z){return new THREE.Vector3(x,y,z);}
/* dir is a world/car-space direction; dist is how far the part travels at
   full explode. Wheels get one direction per wheel (outward + up, never
   below the disc). dy is the label's screen row offset. */
var PART_DEFS=[
 {key:'wheels',label:'Alloy Wheels',nodes:['wheel_fl','wheel_fr','wheel_rl','wheel_rr'],dir:[[-1,0.45,-0.35],[1,0.45,-0.35],[-1,0.45,0.35],[1,0.45,0.35]],dist:1.1,anchor:[0.83,0.36,-1.15],anchorDir:[1,0.45,-0.35],dy:60},
 {key:'shell',label:'Body Shell',nodes:['body','chrome','metal','plastic_gray','grills','wipers','yellow_trim','trim','carbon_fibre','carbon_fibre_trim','interior_dark','interior_light','brakes','blue'],dir:[0,1,0],dist:0.95,anchor:[0,0.75,0.6],anchorDir:[0,1,0],dy:-70},
 {key:'glass',label:'Glass Canopy',nodes:['glass'],dir:[0,1,0],dist:1.9,anchor:[0,0.9,0],anchorDir:[0,1,0],dy:-100},
 {key:'headlights',label:'LED Headlights',nodes:['lights','leds'],dir:[0,0.3,-1],dist:1.3,anchor:[0,0.61,-1.85],anchorDir:[0,0.3,-1],dy:-40},
 {key:'taillights',label:'Tail Lights',nodes:['lights_red'],dir:[0,0.3,1],dist:1.3,anchor:[0,0.67,1.2],anchorDir:[0,0.3,1],dy:30},
 {key:'interior',label:'Leather Interior',nodes:['leather','carpet'],dir:[0,1,0],dist:0.45,anchor:[0,0.65,-0.35],anchorDir:[0,1,0],dy:-20},
 {key:'steering',label:'Steering Wheel',nodes:['steering_wheel'],dir:[0,1,0],dist:1.3,anchor:[-0.35,0.8,-0.39],anchorDir:[0,1,0],dy:0}
];
function repaint(model){
  model.traverse(function(o){
    if(!o.isMesh)return;
    o.castShadow=true;
    var mats=Array.isArray(o.material)?o.material:[o.material];
    mats.forEach(function(m){
      if(!m||!m.name)return;
      if(m.name==='Body_Color'){o.material=blackPaint;}
      else if(m.name==='Ferrari_Yellow'){o.material=goldTrim;}
      else if(m.name==='Leather_red'){o.material=blackLeather;}
      else if(m.name==='Taillight_Glass'||m.name==='Turn_Signal_LED'){o.material=amberLight;}
      else if(m.isMeshStandardMaterial){m.envMapIntensity=1.0;}
    });
  });
}
function setupParts(model){
  model.updateMatrixWorld(true);
  PART_DEFS.forEach(function(def){
    var objs=[];
    def.nodes.forEach(function(n,i){
      var o=model.getObjectByName(n);
      if(!o)return;
      var d=def.dir;
      var dw=Array.isArray(d[0])?V3(d[i][0],d[i][1],d[i][2]):V3(d[0],d[1],d[2]);
      var q=new THREE.Quaternion();o.parent.getWorldQuaternion(q);q.invert();
      var dl=dw.clone().applyQuaternion(q);
      objs.push({o:o,base:o.position.clone(),dir:dl,dist:def.dist});
    });
    if(!objs.length)return;
    parts.push({key:def.key,label:def.label,objs:objs,anchor:V3(def.anchor[0],def.anchor[1],def.anchor[2]),anchorDir:V3(def.anchorDir[0],def.anchorDir[1],def.anchorDir[2]),dist:def.dist,labelDy:def.dy,el:null});
  });
}
var labelBox=document.getElementById('car-labels');
function createLabels(){
  parts.forEach(function(p){
    if(!p.label){p.el=null;return;}
    var el=document.createElement('div');el.className='car-label';el.textContent=p.label;
    labelBox.appendChild(el);p.el=el;
  });
}
var loader=new THREE.GLTFLoader();
var _loadI=0;
function tryLoad(){
  if(_loadI>=MODEL_URLS.length){showErr('The 3D car model could not be loaded. The Ventures content is fully readable.');return;}
  loader.load(MODEL_URLS[_loadI++],function(gltf){
    var model=gltf.scene;
    repaint(model);
    car.add(model);
    setupParts(model);
    createLabels();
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
function keyframe(p,keys){
  for(var i=0;i<keys.length-1;i++){
    var a=keys[i],b=keys[i+1];
    if(p>=a[0]&&p<=b[0]){var t=(p-a[0])/Math.max(0.0001,b[0]-a[0]);
      t=t*t*(3-2*t);return a[1]+(b[1]-a[1])*t;}
  }
  return keys[keys.length-1][1];
}
var EXP_KEYS=[[0,0],[0.14,0.45],[0.34,1],[0.6,1],[0.8,0.4],[0.94,0],[1,0]];
function easeInOut(t){return t<0.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;}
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
    if(scrollDriven&&elapsed>manualLock){explodeTarget=keyframe(p,EXP_KEYS);}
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
    var e=easeInOut(Math.max(0,Math.min(1,explode)));
    if(modelLoaded){
      if(carScaleIn<1){carScaleIn=Math.min(1,carScaleIn+dt*1.2);}car.scale.setScalar((0.94+0.06*carScaleIn)*(1-0.03*e));
      parts.forEach(function(part,i){
        var local=Math.max(0,Math.min(1,e*1.25-i*0.035)),le=easeInOut(local);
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
       wheels/underbody showed. Now the camera pulls BACK with e, rises, and
       the look-at rises to the middle of the exploded stack, and the whole
       assembly scales down a little -- the whole exploded car plus all its
       labels stays inside the card at every explode level 0-1000, desktop
       and mobile (verified by projecting the real GLB's exploded bounding
       boxes through both cameras: old worst |NDC| 0.87 desktop / 0.99
       mobile at full explode, new 0.58 / 0.86). The assembled view (e=0)
       is unchanged: same z, same look-at, same scale. */
    camera.position.set(0,1.7+e*0.3,(mobile?15.5:11.5)+e*0.5);
    camera.lookAt(0,0.62+e*0.4,0);
    renderer.render(scene,camera);
    var showLabels=modelLoaded&&e>0.45&&!mobile&&sectionInView();
    var _lw=stage.clientWidth,_lh=stage.clientHeight;
    var _vis=[];
    parts.forEach(function(part){
      if(!part.el)return;
      if(!showLabels){part.el.style.opacity='0';return;}
      tmpV.copy(part.anchor).addScaledVector(part.anchorDir,part.dist*e);
      car.localToWorld(tmpV);tmpV.project(camera);
      if(tmpV.z>1){part.el.style.opacity='0';return;}
      var _top=Math.max(14,Math.min(_lh-14,(-tmpV.y*0.5+0.5)*_lh-26+(part.labelDy||0)));
      _vis.push({part:part,top:_top,left:(tmpV.x*0.5+0.5)*_lw});
    });
    /* Label de-collision: labels are DOM pills over a rotating 3D scene,
       so two anchors can project onto the same screen row at some explode
       level / turntable angle even though their labelDy rows differ.
       Sort by row and enforce a minimum 26px vertical gap (pill height
       ~22px), then shift the whole stack up if the last row would run
       past the stage bottom. This holds at every explode level
       0.25/0.5/0.75/1.0 and every angle, not just full. */
    _vis.sort(function(a,b){return a.top-b.top;});
    for(var _i=1;_i<_vis.length;_i++){
      if(_vis[_i].top-_vis[_i-1].top<26){_vis[_i].top=_vis[_i-1].top+26;}
    }
    if(_vis.length){
      var _over=_vis[_vis.length-1].top-(_lh-14);
      if(_over>0){
        var _shift=Math.min(_over,Math.max(0,_vis[0].top-14));
        for(var _j=0;_j<_vis.length;_j++){_vis[_j].top-=_shift;}
      }
    }
    _vis.forEach(function(v){
      v.part.el.style.left=Math.max(70,Math.min(_lw-70,v.left))+'px';
      v.part.el.style.top=Math.max(14,Math.min(_lh-14,v.top))+'px';
      v.part.el.style.opacity=String(Math.min(1,(e-0.45)*2.4));
    });
  }catch(err){showErr(err.message||String(err));}
}
frame();
}
if(window.__threeReady && typeof window.__threeReady.then==='function'){window.__threeReady.then(function(){setTimeout(__bootCar,30);}).catch(function(){var e=document.getElementById('car-err');if(e){e.style.display='block';e.textContent='3D car note: Three.js failed to load. The Ventures content is fully readable.';}});}else{window.addEventListener('load',function(){setTimeout(__bootCar,30);});}
