function __bootCar(){
"use strict";
var stage=document.getElementById('car-stage');
if(!stage)return;
var errBox=document.getElementById('car-err');
function showErr(m){if(errBox){errBox.style.display='block';errBox.textContent='3D car note: '+m;}}
window.addEventListener('error',function(e){if(e.message)showErr(e.message);});
if(!window.THREE){showErr('Three.js failed to load. The Ventures content is fully readable.');return;}
var reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function stageSize(){return{w:stage.clientWidth||innerWidth,h:stage.clientHeight||620};}
var renderer=new THREE.WebGLRenderer({antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.25));
var _ss0=stageSize();renderer.setSize(_ss0.w,_ss0.h);
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.22;
renderer.outputColorSpace=THREE.SRGBColorSpace;
stage.appendChild(renderer.domElement);
var scene=new THREE.Scene();
scene.fog=new THREE.FogExp2(0x08080a,0.02);
var camera=new THREE.PerspectiveCamera(38,_ss0.w/_ss0.h,0.1,100);
camera.position.set(0,1.1,11.5);
try{var pmrem=new THREE.PMREMGenerator(renderer);
  scene.environment=pmrem.fromScene(new THREE.RoomEnvironment(),0.04).texture;}catch(e){}
var key=new THREE.DirectionalLight(0xfff1d6,3.0);key.position.set(6,8,9);scene.add(key);
var rim=new THREE.DirectionalLight(0xe8cf9a,1.4);rim.position.set(-8,3,-6);scene.add(rim);
var warm=new THREE.PointLight(0xc9a45c,60,40,1.8);warm.position.set(-5,-4,7);scene.add(warm);
var glow=new THREE.PointLight(0xffd98a,26,26,1.6);glow.position.set(4,5,6);scene.add(glow);
scene.add(new THREE.AmbientLight(0x35322c,0.9));

var M={
  paint:new THREE.MeshPhysicalMaterial({color:0x0c0c0e,metalness:0.9,roughness:0.24,clearcoat:1,clearcoatRoughness:0.08}),
  paintGold:new THREE.MeshPhysicalMaterial({color:0x1a160f,metalness:0.9,roughness:0.3,clearcoat:1,clearcoatRoughness:0.12}),
  gold:new THREE.MeshPhysicalMaterial({color:0xc9a45c,metalness:1,roughness:0.18,clearcoat:0.7,clearcoatRoughness:0.22}),
  goldBright:new THREE.MeshPhysicalMaterial({color:0xf2ddab,metalness:1,roughness:0.08,clearcoat:0.8,clearcoatRoughness:0.12}),
  chrome:new THREE.MeshStandardMaterial({color:0xe2e5e9,metalness:1,roughness:0.12}),
  steelDark:new THREE.MeshStandardMaterial({color:0x55585f,metalness:1,roughness:0.38}),
  glass:new THREE.MeshPhysicalMaterial({color:0x2a3542,metalness:0.2,roughness:0.05,transparent:true,opacity:0.55,clearcoat:1,clearcoatRoughness:0.06,side:THREE.DoubleSide}),
  tire:new THREE.MeshStandardMaterial({color:0x0a0a0a,metalness:0.1,roughness:0.92}),
  black:new THREE.MeshStandardMaterial({color:0x101014,metalness:0.6,roughness:0.5}),
  leather:new THREE.MeshStandardMaterial({color:0x17131a,metalness:0.1,roughness:0.72}),
  led:new THREE.MeshStandardMaterial({color:0xfff6d8,emissive:0xffe9b0,emissiveIntensity:2.2,roughness:0.3}),
  amber:new THREE.MeshStandardMaterial({color:0xffc46b,emissive:0xffb347,emissiveIntensity:1.8,roughness:0.3}),
  platform:new THREE.MeshStandardMaterial({color:0x0e0e11,metalness:0.4,roughness:0.6})
};
function V3(x,y,z){return new THREE.Vector3(x,y,z);}
function box(w,h,d,mat){var m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat);m.castShadow=true;return m;}
function cyl(rt,rb,h,mat,seg){var m=new THREE.Mesh(new THREE.CylinderGeometry(rt,rb,h,seg||32),mat);m.castShadow=true;return m;}
function extrudeProfile(pts,depth,mat,bevel){
  var s=new THREE.Shape();
  pts.forEach(function(p,i){if(i===0)s.moveTo(p[0],p[1]);else s.lineTo(p[0],p[1]);});
  s.closePath();
  var g=new THREE.ExtrudeGeometry(s,{depth:depth,bevelEnabled:!!bevel,bevelThickness:0.07,bevelSize:0.07,bevelSegments:2,curveSegments:8});
  g.translate(0,0,-depth/2);
  var m=new THREE.Mesh(g,mat);m.castShadow=true;return m;
}
function starEmblem(r,mat){
  var g=new THREE.Group();
  var ring=new THREE.Mesh(new THREE.TorusGeometry(r,0.014,10,48),mat);
  g.add(ring);
  for(var i=0;i<3;i++){
    var arm=box(r*1.7,0.028,0.02,mat);
    arm.position.set(0,0,0);
    var holder=new THREE.Group();holder.rotation.z=i*Math.PI*2/3+Math.PI/2;
    arm.position.y=r*0.42;holder.add(arm);g.add(holder);
  }
  var hub=new THREE.Mesh(new THREE.SphereGeometry(0.028,16,12),mat);g.add(hub);
  return g;
}

var car=new THREE.Group();scene.add(car);
var parts=[];
function part(name,label,anchor,dir,dist,dy){
  var g=new THREE.Group();car.add(g);
  var p={name:name,label:label,group:g,base:new THREE.Vector3(),dir:dir,dist:dist,anchor:anchor,labelDy:(typeof dy==='number'?dy:0)};
  parts.push(p);return p;
}

/* ---- showroom platform (stays put, never explodes) ---- */
(function(){
  var disc=new THREE.Mesh(new THREE.CircleGeometry(3.7,72),M.platform);
  disc.rotation.x=-Math.PI/2;disc.position.y=-0.01;disc.receiveShadow=true;scene.add(disc);
  var ring1=new THREE.Mesh(new THREE.TorusGeometry(3.15,0.022,10,96),M.gold);
  ring1.rotation.x=Math.PI/2;ring1.position.y=0.01;scene.add(ring1);
  var ring2=new THREE.Mesh(new THREE.TorusGeometry(3.45,0.012,10,96),M.goldBright);
  ring2.rotation.x=Math.PI/2;ring2.position.y=0.01;scene.add(ring2);
})();

/* ---- body shell: the core that stays (lower body, bumpers, skirts, mirrors) ---- */
var bodyG=new THREE.Group();car.add(bodyG);
(function(){
  var profile=[[-2.35,0.30],[-2.42,0.55],[-2.28,0.68],[-1.90,0.76],[-1.20,0.78],[1.05,0.80],[1.80,0.78],[2.32,0.64],[2.42,0.42],[2.38,0.28]];
  var body=extrudeProfile(profile,1.62,M.paint,true);
  bodyG.add(body);
  var skirtF=box(0.06,0.10,1.66,M.gold);skirtF.position.set(2.30,0.30,0);bodyG.add(skirtF);
  var skirtR=box(0.06,0.10,1.66,M.gold);skirtR.position.set(-2.30,0.30,0);bodyG.add(skirtR);
  [-0.86,0.86].forEach(function(z){
    var skirt=box(3.9,0.07,0.05,M.gold);skirt.position.set(0,0.27,z);bodyG.add(skirt);
    var well=new THREE.Mesh(new THREE.CircleGeometry(0.42,40),M.black);
    well.position.set(1.55,0.36,z+(z>0?0.03:-0.03));well.rotation.y=z>0?0:Math.PI;bodyG.add(well);
    var well2=well.clone();well2.position.x=-1.55;bodyG.add(well2);
    var mirror=new THREE.Group();mirror.position.set(0.98,0.94,z*1.02);
    var arm=box(0.05,0.04,0.14,M.paint);mirror.add(arm);
    var housing=box(0.16,0.10,0.07,M.paint);housing.position.set(0,0.03,z>0?0.08:-0.08);mirror.add(housing);
    var mGlass=box(0.02,0.08,0.05,M.chrome);mGlass.position.set(-0.09,0.03,z>0?0.08:-0.08);mirror.add(mGlass);
    bodyG.add(mirror);
  });
  var belt=box(3.1,0.03,1.66,M.chrome);belt.position.set(-0.05,0.79,0);bodyG.add(belt);
})();

/* ---- wheels ---- */
var wheels=[];
var wheelsP=part('wheels','Alloy Wheels',V3(1.55,0.36,0.95),V3(0,0,0),0,60);
[[1.55,0.82],[1.55,-0.82],[-1.55,0.82],[-1.55,-0.82]].forEach(function(pos){
  var w=new THREE.Group();w.position.set(pos[0],0.36,pos[1]);w.userData.bx=pos[0];w.userData.bz=pos[1];
  var tire=new THREE.Mesh(new THREE.TorusGeometry(0.26,0.105,16,40),M.tire);
  tire.castShadow=true;w.add(tire);
  var rimC=cyl(0.235,0.235,0.09,M.chrome,32);rimC.rotation.x=Math.PI/2;w.add(rimC);
  for(var i=0;i<5;i++){
    var spoke=box(0.05,0.42,0.03,M.gold);
    var holder=new THREE.Group();holder.rotation.z=i*Math.PI*2/5;
    spoke.position.y=0.1;holder.add(spoke);spoke.position.z=0.055;w.add(holder);
  }
  var cap=cyl(0.06,0.06,0.11,M.goldBright,20);cap.rotation.x=Math.PI/2;w.add(cap);
  wheelsP.group.add(w);wheels.push(w);
});

/* ---- doors (left / right) ---- */
var doorsL=part('doors-left','Doors',V3(-0.55,0.62,-0.95),V3(0,0,-1),1.1,-60);
var doorsR=part('doors-right',null,V3(0.55,0.62,0.95),V3(0,0,1),1.1,-60);
[[-0.55,-1],[0.55,-1]].forEach(function(d){
  var door=new THREE.Group();door.position.set(d[0],0.58,-0.86);
  var panel=box(1.0,0.42,0.05,M.paint);door.add(panel);
  var glassP=box(0.88,0.26,0.02,M.glass);glassP.position.set(0,0.32,0);door.add(glassP);
  var handle=box(0.18,0.03,0.03,M.gold);handle.position.set(0.18,0.08,0.035);door.add(handle);
  var strip=box(0.96,0.03,0.02,M.chrome);strip.position.set(0,-0.18,0.035);door.add(strip);
  doorsL.group.add(door);
});
[[ -0.55,1],[0.55,1]].forEach(function(d){
  var door=new THREE.Group();door.position.set(d[0],0.58,0.86);
  var panel=box(1.0,0.42,0.05,M.paint);door.add(panel);
  var glassP=box(0.88,0.26,0.02,M.glass);glassP.position.set(0,0.32,0);door.add(glassP);
  var handle=box(0.18,0.03,0.03,M.gold);handle.position.set(0.18,0.08,-0.035);door.add(handle);
  var strip=box(0.96,0.03,0.02,M.chrome);strip.position.set(0,-0.18,-0.035);door.add(strip);
  doorsR.group.add(door);
});

/* ---- hood ---- */
var hoodP=part('hood','Hood',V3(1.55,0.85,0),V3(0.35,1,0).normalize(),1.15,-80);
(function(){
  var hood=box(1.05,0.05,1.5,M.paint);hood.position.set(1.55,0.82,0);hood.rotation.z=-0.06;hoodP.group.add(hood);
  var crease=box(0.9,0.015,0.04,M.gold);crease.position.set(1.55,0.86,0.55);crease.rotation.z=-0.06;hoodP.group.add(crease);
  var crease2=crease.clone();crease2.position.z=-0.55;hoodP.group.add(crease2);
  var ornament=starEmblem(0.07,M.goldBright);ornament.position.set(2.02,0.92,0);ornament.rotation.y=Math.PI/2;hoodP.group.add(ornament);
})();

/* ---- panoramic roof + glasshouse: the whole glass canopy lifts off ---- */
var roofP=part('roof','Panoramic Roof',V3(0,1.28,0),V3(0,1,0),1.6,-100);
(function(){
  var glassProfile=[[-1.35,0.78],[-1.15,1.02],[-0.65,1.22],[0.40,1.24],[0.95,1.02],[1.05,0.80],[1.0,0.76],[-1.3,0.74]];
  var glass=extrudeProfile(glassProfile,1.5,M.glass,false);
  roofP.group.add(glass);
  var roofPanel=box(1.75,0.05,1.32,M.glass);roofPanel.position.set(-0.12,1.26,0);roofP.group.add(roofPanel);
  [-0.68,0.68].forEach(function(z){
    var rail=box(1.9,0.04,0.05,M.gold);rail.position.set(-0.12,1.29,z);roofP.group.add(rail);
  });
  var pillarF=box(0.06,0.5,0.06,M.paint);pillarF.position.set(0.98,1.0,0.72);pillarF.rotation.z=0.5;roofP.group.add(pillarF);
  var pillarF2=pillarF.clone();pillarF2.position.z=-0.72;roofP.group.add(pillarF2);
  var pillarR=box(0.06,0.5,0.06,M.paint);pillarR.position.set(-1.18,1.0,0.72);pillarR.rotation.z=-0.45;roofP.group.add(pillarR);
  var pillarR2=pillarR.clone();pillarR2.position.z=-0.72;roofP.group.add(pillarR2);
})();

/* ---- headlights ---- */
var lightsP=part('headlights','LED Headlights',V3(2.4,0.66,0.55),V3(1,0.15,0).normalize(),1.25,-70);
[0.55,-0.55].forEach(function(z){
  var lamp=new THREE.Group();lamp.position.set(2.36,0.66,z);
  var housing=box(0.10,0.10,0.42,M.black);lamp.add(housing);
  var strip=box(0.03,0.035,0.38,M.led);strip.position.set(0.06,0.01,0);lamp.add(strip);
  var dot=cyl(0.028,0.028,0.03,M.led,20);dot.rotation.z=Math.PI/2;dot.position.set(0.06,-0.02,0.12);lamp.add(dot);
  var dot2=dot.clone();dot2.position.z=-0.12;lamp.add(dot2);
  lightsP.group.add(lamp);
  var beam=new THREE.PointLight(0xffe9b0,6,5,1.8);beam.position.set(2.6,0.66,z);lightsP.group.add(beam);
});

/* ---- chrome grille + three-pointed star ---- */
var grilleP=part('grille','Chrome Grille',V3(2.48,0.55,0),V3(1,0,0),1.65,20);
(function(){
  var panel=box(0.08,0.44,1.05,M.chrome);panel.position.set(2.42,0.52,0);grilleP.group.add(panel);
  for(var i=0;i<6;i++){
    var slat=box(0.03,0.38,0.035,M.gold);
    slat.position.set(2.47,0.52,-0.42+i*0.168);grilleP.group.add(slat);
  }
  var star=starEmblem(0.11,M.goldBright);star.position.set(2.48,0.55,0);star.rotation.y=Math.PI/2;grilleP.group.add(star);
  var surround=new THREE.Mesh(new THREE.TorusGeometry(0.30,0.018,10,48),M.gold);
  surround.position.set(2.47,0.52,0);surround.rotation.y=Math.PI/2;surround.scale.set(1,1.45,1);grilleP.group.add(surround);
})();

/* ---- engine ---- */
var engineP=part('engine','Engine',V3(1.45,0.62,0),V3(0,1,0),0.95,40);
(function(){
  var block=box(0.75,0.32,0.85,M.steelDark);block.position.set(1.45,0.55,0);engineP.group.add(block);
  var cover=box(0.6,0.06,0.7,M.gold);cover.position.set(1.45,0.74,0);engineP.group.add(cover);
  var pipe=cyl(0.07,0.07,0.8,M.chrome,20);pipe.rotation.z=Math.PI/2;pipe.position.set(1.45,0.68,0.42);engineP.group.add(pipe);
  var pipe2=pipe.clone();pipe2.position.z=-0.42;engineP.group.add(pipe2);
  for(var i=0;i<4;i++){
    var head=cyl(0.06,0.06,0.1,M.black,16);head.position.set(1.2+i*0.17,0.78,0);engineP.group.add(head);
  }
})();

/* ---- interior: seats, dashboard, steering ---- */
var interiorP=part('interior','Interior',V3(0,0.95,0.42),V3(0,1,0),0.75,-20);
(function(){
  var floor=box(3.4,0.06,1.35,M.black);floor.position.set(0,0.42,0);interiorP.group.add(floor);
  [[0.55,0.42],[0.55,-0.42],[-0.55,0.42],[-0.55,-0.42]].forEach(function(pos){
    var seat=new THREE.Group();seat.position.set(pos[0],0.45,pos[1]);
    var base=box(0.45,0.12,0.45,M.leather);seat.add(base);
    var back=box(0.12,0.52,0.45,M.leather);back.position.set(-0.2,0.28,0);back.rotation.z=0.18;seat.add(back);
    var piping=box(0.46,0.02,0.46,M.gold);piping.position.set(0,0.07,0);seat.add(piping);
    var headrest=box(0.1,0.12,0.3,M.leather);headrest.position.set(-0.28,0.58,0);seat.add(headrest);
    interiorP.group.add(seat);
  });
  var dash=box(0.25,0.18,1.3,M.black);dash.position.set(0.98,0.86,0);interiorP.group.add(dash);
  var screen=box(0.03,0.22,0.5,M.glass);screen.position.set(0.86,0.98,0);interiorP.group.add(screen);
  var wheel=new THREE.Group();wheel.position.set(0.72,0.92,0.42);wheel.rotation.z=-0.5;wheel.rotation.y=0.15;
  var rimT=new THREE.Mesh(new THREE.TorusGeometry(0.16,0.018,10,48),M.leather);wheel.add(rimT);
  var spoke=box(0.02,0.3,0.02,M.gold);wheel.add(spoke);
  var spoke2=box(0.28,0.02,0.02,M.gold);wheel.add(spoke2);
  var hubC=cyl(0.04,0.04,0.04,M.goldBright,16);hubC.rotation.x=Math.PI/2;wheel.add(hubC);
  interiorP.group.add(wheel);
  var consoleB=box(0.9,0.12,0.3,M.black);consoleB.position.set(0.1,0.55,0);interiorP.group.add(consoleB);
})();

/* ---- chassis ---- */
var chassisP=part('chassis','Chassis',V3(0,0.3,-0.55),V3(0,-1,0),0.18,80);
(function(){
  [-0.55,0.55].forEach(function(z){
    var rail=box(4.4,0.12,0.12,M.steelDark);rail.position.set(0,0.30,z);chassisP.group.add(rail);
  });
  [-1.5,0,1.5].forEach(function(x){
    var cross=box(0.12,0.1,1.3,M.steelDark);cross.position.set(x,0.30,0);chassisP.group.add(cross);
  });
  var pan=box(3.6,0.06,1.4,M.black);pan.position.set(0,0.36,0);chassisP.group.add(pan);
})();

/* ---- trunk ---- */
var trunkP=part('trunk','Trunk',V3(-1.95,0.8,0),V3(-0.6,0.7,0).normalize(),1.0,30);
(function(){
  var deck=box(0.75,0.05,1.45,M.paint);deck.position.set(-1.95,0.78,0);trunkP.group.add(deck);
  var spoiler=box(0.12,0.04,1.4,M.gold);spoiler.position.set(-2.3,0.82,0);trunkP.group.add(spoiler);
  [0.55,-0.55].forEach(function(z){
    var tail=box(0.04,0.05,0.42,M.amber);tail.position.set(-2.42,0.66,z);trunkP.group.add(tail);
  });
})();

var labelBox=document.getElementById('car-labels');
parts.forEach(function(p){
  if(!p.label){p.el=null;return;}
  var el=document.createElement('div');el.className='car-label';el.textContent=p.label;
  labelBox.appendChild(el);p.el=el;
});

var explode=0,explodeTarget=0,scrollDriven=true,autoDemo=0,autoT0=0,interacted=false;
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
window.addEventListener('scroll',function(){if(autoDemo!==2){autoDemo=2;scrollDriven=true;}interacted=true;},{passive:true});
window.addEventListener('pointerdown',function(){interacted=true;if(autoDemo!==2){autoDemo=2;scrollDriven=true;}});
var slider=document.getElementById('car-explode');
if(slider){slider.addEventListener('input',function(){
  scrollDriven=false;explodeTarget=slider.value/1000;interacted=true;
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
    var dt=Math.min((nowMs-lastNow)/1000,0.05);lastNow=nowMs;elapsed+=dt;var t=elapsed;
    var p=sectionProgress(),mobile=innerWidth<821;
    if(scrollDriven){explodeTarget=keyframe(p,EXP_KEYS);}
    if(autoDemo===0&&!reduced&&!interacted&&sectionInView()&&elapsed>2){autoDemo=1;autoT0=elapsed;}
    if(autoDemo===1){var at=elapsed-autoT0;if(at>5.2){autoDemo=2;scrollDriven=true;}else{scrollDriven=false;explodeTarget=at<2.2?at/2.2:(at<3.4?1:Math.max(0,1-(at-3.4)/1.8));}}
    explode+=(explodeTarget-explode)*Math.min(1,dt*4.2);
    if(slider&&document.activeElement!==slider)slider.value=Math.round(explode*1000);
    var e=easeInOut(Math.max(0,Math.min(1,explode)));
    parts.forEach(function(part,i){
      var local=Math.max(0,Math.min(1,e*1.25-i*0.035)),le=easeInOut(local);
      part.group.position.copy(part.base).addScaledVector(part.dir,part.dist*le);
    });
    /* Wheels explode outward sideways + slightly up, never below the disc: the old (0,-1,0) drop put two wheels under the turntable. */
    var _wle=easeInOut(Math.max(0,Math.min(1,e*1.25)));
    wheels.forEach(function(w){w.position.set(w.userData.bx+Math.sign(w.userData.bx)*0.6*_wle,0.36+0.3*_wle,w.userData.bz+Math.sign(w.userData.bz)*0.5*_wle);});
    wheels.forEach(function(w){w.rotation.z-=dt*1.2*(reduced?0:1);});
    if(!dragging){dragY+=velY;velY*=0.94;dragX+=velX;velX*=0.94;dragX=Math.max(-0.6,Math.min(0.6,dragX));if(spinOn&&!reduced&&elapsed-lastDragEnd>1.5){autoAngle+=dt*0.3;}}
    car.rotation.y=autoAngle+dragY;
    car.rotation.x=dragX*0.4;
    car.position.y=Math.sin(t*1.1)*0.015;
    camera.position.z=(mobile?15.5:11.5)-e*0.8;
    camera.lookAt(0,0.62,0);
    renderer.render(scene,camera);
    var showLabels=e>0.45&&!mobile&&sectionInView();
    var _lw=stage.clientWidth,_lh=stage.clientHeight;
    var _vis=[];
    parts.forEach(function(part){
      if(!part.el)return;
      if(!showLabels){part.el.style.opacity='0';return;}
      tmpV.copy(part.anchor).add(part.group.position);
      car.localToWorld(tmpV);tmpV.project(camera);
      if(tmpV.z>1){part.el.style.opacity='0';return;}
      /* Clamp the raw row inside the stage first: #car-labels has
         overflow:hidden, so a label projected past an edge was cut
         (CHASSIS sat on the disc rim, partly cut). */
      var _top=Math.max(14,Math.min(_lh-14,(-tmpV.y*0.5+0.5)*_lh-26+(part.labelDy||0)));
      _vis.push({part:part,top:_top,left:(tmpV.x*0.5+0.5)*_lw});
    });
    /* Label de-collision (28 Dec 2026): labels are DOM pills over a
       rotating 3D scene, so two anchors can project onto the same screen
       row at some explode level / turntable angle even though their
       labelDy rows differ -- real-browser check 11:20 IST found TRUNK
       printed over LED HEADLIGHTS at mid explode (494) while full
       explode was clean. Sort by row and enforce a minimum 26px vertical
       gap (pill height ~22px), then shift the whole stack up if the
       last row would run past the stage bottom. This holds at every
       explode level 0.25/0.5/0.75/1.0 and every angle, not just full. */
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
