
function __bootWatch(){
"use strict";
var errBox=document.getElementById('err');
function showErr(m){errBox.style.display='block';errBox.textContent='3D scene note: '+m;}
window.addEventListener('error',function(e){if(e.message)showErr(e.message);});
if(!window.THREE){showErr('Three.js failed to load. The portfolio content is fully readable.');document.querySelectorAll('.reveal').forEach(function(el){el.classList.add('in');});return;}
var reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
var stage=document.getElementById('stage');
var bg=stage&&stage.dataset&&stage.dataset.mode==='bg';
var pageMotion=(document.body&&document.body.dataset&&document.body.dataset.motion)||'home';
var PAGE_WATCH={home:{x:5.8,y:0,scale:0.62,spin:1,sway:1,yaw:0,pitch:0,gear:1,explode:'scroll',explodeCap:1,camZ:0},about:{x:2.3,y:-0.4,scale:0.92,spin:0.5,sway:1.4,yaw:-0.35,pitch:0.06,gear:0.8,explode:'gentle',explodeCap:0.3,camZ:0.6},skills:{x:-1.4,y:0.3,scale:0.96,spin:-0.7,sway:0.6,yaw:0.5,pitch:-0.05,gear:1.6,explode:'pulse',explodeCap:0.4,camZ:-0.4},projects:{x:3,y:-0.2,scale:1.05,spin:1.6,sway:0.8,yaw:0.25,pitch:0.08,gear:1.3,explode:'scroll',explodeCap:0.5,camZ:0.9},ventures:{x:1.8,y:0.5,scale:0.9,spin:0.35,sway:1.8,yaw:-0.2,pitch:-0.1,gear:0.7,explode:'gentle',explodeCap:0.12,camZ:0.3},experience:{x:-2.1,y:-0.3,scale:0.88,spin:0.8,sway:1,yaw:0.6,pitch:0.04,gear:1.1,explode:'scroll',explodeCap:0.4,camZ:0.5},research:{x:2.8,y:0.2,scale:0.85,spin:0.25,sway:0.4,yaw:0.15,pitch:0.12,gear:0.6,explode:'none',explodeCap:0,camZ:0.8},videos:{x:0.4,y:-0.6,scale:1.1,spin:1.2,sway:2,yaw:-0.5,pitch:-0.06,gear:1.8,explode:'pulse',explodeCap:0.55,camZ:-0.8},success:{x:-0.9,y:0.4,scale:1,spin:2,sway:0.5,yaw:0.4,pitch:-0.08,gear:1.4,explode:'scroll',explodeCap:0.35,camZ:-0.3},contact:{x:2.4,y:0.1,scale:0.9,spin:-0.4,sway:1.2,yaw:-0.45,pitch:0.1,gear:0.9,explode:'gentle',explodeCap:0.15,camZ:0.4},privacy:{x:3.4,y:0,scale:0.8,spin:0,sway:0.2,yaw:0.7,pitch:0,gear:0.5,explode:'none',explodeCap:0,camZ:1.2},terms:{x:-2.6,y:0.2,scale:0.82,spin:0.15,sway:0.3,yaw:-0.7,pitch:0.15,gear:0.6,explode:'none',explodeCap:0,camZ:1},resume:{x:1,y:-0.5,scale:0.98,spin:0.6,sway:0.9,yaw:0.3,pitch:-0.04,gear:1,explode:'gentle',explodeCap:0.2,camZ:0}};
var pageWatch=PAGE_WATCH[pageMotion]||PAGE_WATCH.home;
function stageSize(){return{w:innerWidth,h:innerHeight};}
var renderer=new THREE.WebGLRenderer({antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.25));
var _ss0=stageSize();renderer.setSize(_ss0.w,_ss0.h);
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.18;
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
stage.appendChild(renderer.domElement);
var scene=new THREE.Scene();
scene.fog=new THREE.FogExp2(0x070708,0.02);
var camera=new THREE.PerspectiveCamera(38,_ss0.w/_ss0.h,0.1,100);
camera.position.set(0,0.4,13.5);
try{var pmrem=new THREE.PMREMGenerator(renderer);
  var studio=new THREE.Scene();
  function studioPlane(w,h,r,g,b,x,y,z,ry){var m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({side:THREE.DoubleSide}));m.material.color.setRGB(r,g,b);m.position.set(x,y,z);m.rotation.y=ry||0;studio.add(m);return m;}
  studioPlane(11,6.5,6.2,5.3,4.1,-7,8,7,0.6);
  studioPlane(2.2,11,3.4,2.9,2.2,9,2,4,-1.2);
  studioPlane(9,2.4,4.4,3.8,2.9,0,10,2,0);
  studioPlane(12,5,2.2,1.8,1.2,0,-6,6,0);
  studioPlane(2.5,9,2.6,2.0,1.0,-8,3,-7,0.9);
  studioPlane(8,6,1.2,1.0,0.8,0,2,-9,0);
  studioPlane(13,8,1.6,1.4,1.1,0,0,10,0);
  scene.environment=pmrem.fromScene(studio,0.04).texture;}catch(e){}
var key=new THREE.DirectionalLight(0xfff0d8,2.9);key.position.set(4.5,7.5,12);key.castShadow=true;
key.shadow.mapSize.set(2048,2048);key.shadow.radius=5;key.shadow.bias=-0.0004;key.shadow.normalBias=0.02;scene.add(key);
var rim=new THREE.DirectionalLight(0xe8c98a,1.7);rim.position.set(-9,3,-6);scene.add(rim);
var fill=new THREE.DirectionalLight(0xffe9c4,0.45);fill.position.set(-6,-2,9);scene.add(fill);
var warm=new THREE.PointLight(0xc9a45c,42,42,1.9);warm.position.set(-4,-5,7);scene.add(warm);
scene.add(new THREE.AmbientLight(0x2e2a22,0.85));
var catcher=new THREE.Mesh(new THREE.PlaneGeometry(30,30),new THREE.ShadowMaterial({opacity:0.22}));
catcher.position.z=-5.6;catcher.receiveShadow=true;scene.add(catcher);

var genevaTex=canvasTex(512,function(ctx,s){ctx.fillStyle='#e8e2d4';ctx.fillRect(0,0,s,s);for(var i=-s;i<s*2;i+=26){ctx.beginPath();ctx.moveTo(i,0);ctx.lineTo(i+s,s);ctx.lineTo(i+s+13,s);ctx.lineTo(i+13,0);ctx.closePath();ctx.fillStyle='rgba(120,100,60,.16)';ctx.fill();}for(var i=-s;i<s*2;i+=26){ctx.beginPath();ctx.moveTo(i+13,0);ctx.lineTo(i+s+13,s);ctx.lineTo(i+s+26,s);ctx.lineTo(i+26,0);ctx.closePath();ctx.fillStyle='rgba(255,250,235,.10)';ctx.fill();}});
var brushedTex=canvasTex(512,function(ctx,s){ctx.fillStyle='#8a8a8a';ctx.fillRect(0,0,s,s);for(var y=0;y<s;y+=2){ctx.fillStyle='rgba(255,255,255,'+(Math.random()*0.07)+')';ctx.fillRect(0,y,s,1);}for(var y=1;y<s;y+=3){ctx.fillStyle='rgba(0,0,0,'+(Math.random()*0.07)+')';ctx.fillRect(0,y,s,1);}});
var M={
  steel:new THREE.MeshPhysicalMaterial({color:0x17171a,metalness:0.92,roughness:0.2,clearcoat:0.65,clearcoatRoughness:0.25,envMapIntensity:1.05}),
  steelBrush:new THREE.MeshPhysicalMaterial({color:0x1d1c1a,metalness:1,roughness:0.42,bumpMap:brushedTex,bumpScale:0.015,envMapIntensity:0.95}),
  steelDark:new THREE.MeshStandardMaterial({color:0x2a2723,metalness:0.9,roughness:0.38,envMapIntensity:0.9}),
  gold:new THREE.MeshPhysicalMaterial({color:0xd2a856,metalness:1,roughness:0.14,clearcoat:0.35,clearcoatRoughness:0.2,envMapIntensity:1.4}),
  goldBright:new THREE.MeshPhysicalMaterial({color:0xe8cf9a,metalness:1,roughness:0.08,clearcoat:0.8,clearcoatRoughness:0.12,envMapIntensity:1.35}),
  brass:new THREE.MeshStandardMaterial({color:0x9a7434,metalness:1,roughness:0.27,envMapIntensity:1.2}),
  plate:new THREE.MeshStandardMaterial({color:0xffffff,metalness:0.95,roughness:0.36,map:genevaTex,envMapIntensity:1.1}),
  screw:new THREE.MeshPhysicalMaterial({color:0xd8b264,metalness:1,roughness:0.16,clearcoat:0.4,clearcoatRoughness:0.2,envMapIntensity:1.45}),
  jewel:new THREE.MeshPhysicalMaterial({color:0xd98a1f,metalness:0.1,roughness:0.1,clearcoat:1,clearcoatRoughness:0.05,emissive:0x5a3205,emissiveIntensity:0.55}),
  black:new THREE.MeshStandardMaterial({color:0x101014,metalness:0.6,roughness:0.5}),
  crystal:new THREE.MeshPhysicalMaterial({color:0xffffff,metalness:0,roughness:0.03,transparent:true,opacity:0.08,clearcoat:1,clearcoatRoughness:0.06,side:THREE.DoubleSide,depthWrite:false})
};
function latheZ(points,mat,seg){
  var pts=points.map(function(p){return new THREE.Vector2(p[0],p[1]);});
  var m=new THREE.Mesh(new THREE.LatheGeometry(pts,seg||96),mat);
  m.rotation.x=Math.PI/2;m.castShadow=true;m.receiveShadow=true;return m;
}
function disc(r,depth,mat,seg){
  var m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,depth,seg||96),mat);
  m.rotation.x=Math.PI/2;m.castShadow=true;m.receiveShadow=true;return m;
}
function ring(rIn,rOut,depth,mat){return latheZ([[rIn,-depth/2],[rOut,-depth/2],[rOut,depth/2],[rIn,depth/2],[rIn,-depth/2]],mat);}
function gearGeo(radius,teeth,depth,toothH,holeR){
  var s=new THREE.Shape(),step=Math.PI*2/teeth;
  for(var i=0;i<teeth;i++){var a=i*step;
    var seq=[[a,radius],[a+step*0.28,radius],[a+step*0.4,radius+toothH],[a+step*0.62,radius+toothH],[a+step*0.74,radius]];
    for(var j=0;j<seq.length;j++){var x=Math.cos(seq[j][0])*seq[j][1],y=Math.sin(seq[j][0])*seq[j][1];
      if(i===0&&j===0)s.moveTo(x,y);else s.lineTo(x,y);}}
  s.closePath();
  var hole=new THREE.Path();hole.absarc(0,0,holeR,0,Math.PI*2,true);s.holes.push(hole);
  if(radius>0.42){for(var k=0;k<5;k++){var ca=k/5*Math.PI*2,cut=new THREE.Path();
    cut.absarc(Math.cos(ca)*radius*0.58,Math.sin(ca)*radius*0.58,radius*0.2,0,Math.PI*2,true);s.holes.push(cut);}}
  var g=new THREE.ExtrudeGeometry(s,{depth:depth,bevelEnabled:true,bevelThickness:0.012,bevelSize:0.012,bevelSegments:1,curveSegments:6});
  g.translate(0,0,-depth/2);return g;
}
function gear(radius,teeth,depth,mat,toothH){
  var m=new THREE.Mesh(gearGeo(radius,teeth,depth,toothH||radius*0.12,Math.max(0.05,radius*0.16)),mat);
  m.castShadow=true;return m;
}
function screw(r){
  var g=new THREE.Group();
  g.add(disc(r,0.05,M.screw,32));
  var slot=new THREE.Mesh(new THREE.BoxGeometry(r*1.7,r*0.32,0.02),M.black);
  slot.position.z=0.028;slot.rotation.z=Math.random()*Math.PI;g.add(slot);
  var shaft=disc(r*0.55,0.16,M.steelDark,20);shaft.position.z=-0.1;g.add(shaft);
  return g;
}
function canvasTex(size,draw){
  var c=document.createElement('canvas');c.width=c.height=size;
  draw(c.getContext('2d'),size);
  var t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;
}
var dialTex=canvasTex(1024,function(ctx,s){
  var cx=s/2,cy=s/2;
  var grad=ctx.createRadialGradient(cx,cy,60,cx,cy,cx);
  grad.addColorStop(0,'#171410');grad.addColorStop(0.62,'#0e0c0a');grad.addColorStop(1,'#060505');
  ctx.fillStyle=grad;ctx.fillRect(0,0,s,s);
  for(var r=40;r<cx;r+=4){ctx.beginPath();ctx.arc(cx,cy,r,0,Math.PI*2);
    ctx.strokeStyle='rgba(201,164,92,'+(r%28<7?0.13:0.05)+')';ctx.lineWidth=1;ctx.stroke();}
  for(var i=0;i<360;i+=1){var a=i*Math.PI/180;
    ctx.beginPath();ctx.moveTo(cx,cy);ctx.lineTo(cx+Math.cos(a)*cx,cy+Math.sin(a)*cx);
    ctx.strokeStyle='rgba(255,255,255,'+(i%4===0?0.028:0.008)+')';ctx.stroke();}
  for(var m=0;m<60;m++){var ma=m/60*Math.PI*2,big=m%5===0;
    var r1=cx*0.9,r2=cx*(big?0.845:0.872);
    ctx.beginPath();ctx.moveTo(cx+Math.sin(ma)*r1,cy-Math.cos(ma)*r1);
    ctx.lineTo(cx+Math.sin(ma)*r2,cy-Math.cos(ma)*r2);
    ctx.strokeStyle=big?'#e8cf9a':'rgba(236,229,216,.55)';ctx.lineWidth=big?5:2;ctx.stroke();}
  ctx.strokeStyle='rgba(201,164,92,.75)';ctx.lineWidth=2;
  ctx.beginPath();ctx.arc(cx,cy,cx*0.915,0,Math.PI*2);ctx.stroke();
  var sx=cx,sy=cy+cx*0.44,sr=cx*0.21;
  ctx.beginPath();ctx.arc(sx,sy,sr,0,Math.PI*2);ctx.fillStyle='rgba(0,0,0,.4)';ctx.fill();
  ctx.strokeStyle='rgba(201,164,92,.8)';ctx.lineWidth=2.5;ctx.stroke();
  for(var q=0;q<12;q++){var qa=q/12*Math.PI*2;ctx.beginPath();
    ctx.moveTo(sx+Math.sin(qa)*sr*0.92,sy-Math.cos(qa)*sr*0.92);
    ctx.lineTo(sx+Math.sin(qa)*sr*0.78,sy-Math.cos(qa)*sr*0.78);
    ctx.strokeStyle='#e8cf9a';ctx.lineWidth=3;ctx.stroke();}
  ctx.fillStyle='#ece5d8';ctx.textAlign='center';
  ctx.font='600 54px Georgia, serif';ctx.fillText('S A Q U E',cx,cy-cx*0.34);
  ctx.font='500 25px Helvetica, Arial, sans-serif';ctx.fillStyle='#c9a45c';
  ctx.fillText('A U T O M A T I C',cx,cy-cx*0.24);
  ctx.font='400 21px Helvetica, Arial, sans-serif';ctx.fillStyle='rgba(236,229,216,.6)';
  ctx.fillText('27 JEWELS',cx,cy+cx*0.78);
});
var backTex=canvasTex(1024,function(ctx,s){
  var cx=s/2;
  var g=ctx.createRadialGradient(cx,cx,80,cx,cx,cx);
  g.addColorStop(0,'#2a211a');g.addColorStop(1,'#12100c');
  ctx.fillStyle=g;ctx.fillRect(0,0,s,s);
  for(var r=30;r<cx;r+=5){ctx.beginPath();ctx.arc(cx,cx,r,0,Math.PI*2);
    ctx.strokeStyle='rgba(255,255,255,'+(r%25<5?0.08:0.03)+')';ctx.lineWidth=1;ctx.stroke();}
  ctx.fillStyle='#e8cf9a';ctx.textAlign='center';
  ctx.font='700 92px Georgia, serif';ctx.fillText('S',cx,cx+34);
  ctx.font='500 30px Helvetica, Arial, sans-serif';ctx.fillStyle='rgba(236,229,216,.85)';
  ctx.fillText('MOHAMMED SAQUE N',cx,cx+128);
  ctx.font='400 24px Helvetica, Arial, sans-serif';ctx.fillStyle='rgba(201,164,92,.9)';
  ctx.fillText('SAPPHIRE · 5 ATM · No. 001',cx,cx+172);
});

var watch=new THREE.Group();scene.add(watch);
var R=2.05,parts=[];
function V3(x,y,z){return new THREE.Vector3(x,y,z);}
function part(name,label,anchor,dir,dist,spin){
  var g=new THREE.Group();watch.add(g);
  var p={name:name,label:label,group:g,base:new THREE.Vector3(),dir:dir,dist:dist,spin:spin||0,anchor:anchor};
  parts.push(p);return p;
}
var strapP=part('strap','Steel Bracelet',V3(0,3.4,-0.4),V3(0,0,-1),0.7,0);
(function(){
  var linkGeo=new THREE.BoxGeometry(0.56,0.27,0.13);
  var centerGeo=new THREE.BoxGeometry(0.44,0.29,0.17);
  [1,-1].forEach(function(sign){
    for(var i=0;i<12;i++){
      var t=i/11,ang=t*1.38;
      var y=sign*(R*0.9+Math.sin(ang)*2.15);
      var z=-0.08-(1-Math.cos(ang))*2.15;
      var w=1-t*0.22;
      [-0.58,0.58].forEach(function(xo){
        var link=new THREE.Mesh(linkGeo,M.steelBrush);
        link.position.set(xo*w,y,z);link.scale.x=w;
        link.rotation.x=sign*ang*0.92;link.castShadow=true;strapP.group.add(link);
      });
      var c=new THREE.Mesh(centerGeo,M.gold);
      c.position.set(0,y,z+0.015);c.scale.x=w;c.rotation.x=sign*ang*0.92;c.castShadow=true;
      strapP.group.add(c);
    }
    [-0.85,0.85].forEach(function(xo){
      var lug=new THREE.Mesh(new THREE.BoxGeometry(0.34,0.85,0.42),M.steel);
      lug.position.set(xo,sign*(R*0.98),-0.02);lug.rotation.x=sign*0.32;lug.castShadow=true;
      strapP.group.add(lug);
    });
  });
})();
var caseP=part('case','Polished Case',V3(-2.1,0.9,0),V3(0,0,-1),0.55,0);
(function(){
  caseP.group.add(latheZ([[1.86,-0.34],[2.02,-0.3],[R,-0.1],[R,0.16],[1.97,0.3],[1.86,0.34],[1.86,-0.34]],M.steel));
  var crown=new THREE.Group();crown.position.set(R+0.24,0,0);crown.rotation.z=Math.PI/2;
  var barrel=new THREE.Mesh(new THREE.CylinderGeometry(0.21,0.21,0.3,36),M.gold);
  barrel.castShadow=true;crown.add(barrel);
  for(var i=0;i<18;i++){var a=i/18*Math.PI*2;
    var rib=new THREE.Mesh(new THREE.BoxGeometry(0.045,0.3,0.045),M.goldBright);
    rib.position.set(Math.cos(a)*0.215,0,Math.sin(a)*0.215);crown.add(rib);}
  var cap=new THREE.Mesh(new THREE.CylinderGeometry(0.15,0.19,0.07,36),M.goldBright);
  cap.position.y=0.18;crown.add(cap);caseP.group.add(crown);
  var stem=new THREE.Mesh(new THREE.CylinderGeometry(0.07,0.07,0.3,20),M.steelDark);
  stem.rotation.z=Math.PI/2;stem.position.set(R+0.02,0,0);caseP.group.add(stem);
  [0.78,-0.78].forEach(function(y){
    var pusher=new THREE.Mesh(new THREE.CylinderGeometry(0.11,0.13,0.34,28),M.steel);
    pusher.rotation.z=Math.PI/2-Math.sign(y)*0.38;
    pusher.position.set(R*0.96,y,0);pusher.castShadow=true;caseP.group.add(pusher);
  });
})();
var backP=part('back','Case Back',V3(1.5,-1.6,-0.4),V3(0,0,-1),1.9,-0.5);
(function(){
  backP.group.add(latheZ([[0.01,-0.16],[1.5,-0.16],[1.88,-0.1],[1.97,0.05],[1.9,0.16],[0.01,0.16]],M.steelBrush));
  var engraved=new THREE.Mesh(new THREE.CircleGeometry(1.52,72),
    new THREE.MeshStandardMaterial({map:backTex,metalness:0.85,roughness:0.35}));
  engraved.position.z=-0.165;engraved.rotation.y=Math.PI;backP.group.add(engraved);
  for(var i=0;i<6;i++){var a=i/6*Math.PI*2+0.26;
    var sc=screw(0.075);sc.position.set(Math.cos(a)*1.72,Math.sin(a)*1.72,-0.12);
    sc.rotation.y=Math.PI;backP.group.add(sc);}
})();
var moveP=part('movement','Movement · 27 Jewels',V3(-1.7,-1.2,0.1),V3(0,0,-1),0.15,0);
moveP.base.z=-0.42;
var gears=[],balance;
(function(){
  var plate=disc(1.84,0.14,M.plate);plate.position.z=-0.14;moveP.group.add(plate);
  var ringDeco=ring(1.55,1.8,0.05,M.brass);ringDeco.position.z=-0.05;moveP.group.add(ringDeco);
  function addGear(x,y,z,r,teeth,mat,speed){
    var g=gear(r,teeth,0.1,mat);g.position.set(x,y,z);
    var hub=disc(Math.max(0.06,r*0.16),0.2,M.screw,24);hub.position.set(x,y,z);
    var jewel=new THREE.Mesh(new THREE.SphereGeometry(0.055,20,16),M.jewel);
    jewel.position.set(x,y,z+0.11);jewel.scale.z=0.55;
    moveP.group.add(g);moveP.group.add(hub);moveP.group.add(jewel);
    gears.push({mesh:g,speed:speed});return g;
  }
  var barrel=disc(0.62,0.22,M.brass,64);barrel.position.set(-0.72,0.78,-0.02);moveP.group.add(barrel);
  var barrelTeeth=gear(0.62,48,0.12,M.gold,0.05);barrelTeeth.position.set(-0.72,0.78,-0.06);
  moveP.group.add(barrelTeeth);gears.push({mesh:barrelTeeth,speed:0.05});
  var spiral=new THREE.Mesh(new THREE.TorusGeometry(0.34,0.035,10,64),M.steelDark);
  spiral.position.set(-0.72,0.78,0.1);moveP.group.add(spiral);
  addGear(0.15,0.95,0.02,0.42,36,M.gold,-0.22);
  addGear(0.95,0.45,0.04,0.5,40,M.brass,0.16);
  addGear(0.55,-0.25,0.06,0.36,30,M.gold,-0.4);
  addGear(-0.25,0.1,0.08,0.3,26,M.steel,0.55);
  addGear(-1.05,-0.35,0.04,0.44,34,M.brass,-0.18);
  addGear(0.08,-0.85,0.08,0.27,20,M.screw,1.4);
  function bridge(x,y,w,h,rot){
    var s=new THREE.Shape();
    s.moveTo(-w/2,-h/2);s.quadraticCurveTo(0,-h*0.95,w/2,-h/2);
    s.quadraticCurveTo(w*0.72,0,w/2,h/2);s.quadraticCurveTo(0,h*0.95,-w/2,h/2);
    s.quadraticCurveTo(-w*0.72,0,-w/2,-h/2);
    var geo=new THREE.ExtrudeGeometry(s,{depth:0.09,bevelEnabled:true,bevelThickness:0.02,bevelSize:0.02,bevelSegments:2,curveSegments:24});
    var m=new THREE.Mesh(geo,M.plate);m.position.set(x,y,0.14);m.rotation.z=rot;m.castShadow=true;
    moveP.group.add(m);
    [-1,1].forEach(function(sg){var sc=screw(0.07);
      sc.position.set(x+Math.cos(rot)*sg*w*0.38,y+Math.sin(rot)*sg*w*0.38,0.26);moveP.group.add(sc);});
    var j=new THREE.Mesh(new THREE.SphereGeometry(0.07,20,16),M.jewel);
    j.position.set(x,y,0.26);j.scale.z=0.55;moveP.group.add(j);
  }
  bridge(0.72,0.72,1.5,0.62,-0.5);
  bridge(-0.85,-0.95,1.35,0.58,0.35);
  balance=new THREE.Group();balance.position.set(-0.55,-0.72,0.16);
  var rimT=new THREE.Mesh(new THREE.TorusGeometry(0.46,0.055,14,72),M.gold);
  rimT.castShadow=true;balance.add(rimT);
  [0,Math.PI/2].forEach(function(a){
    var spoke=new THREE.Mesh(new THREE.BoxGeometry(0.9,0.06,0.05),M.gold);
    spoke.rotation.z=a;balance.add(spoke);});
  for(var i=0;i<8;i++){var ba=i/8*Math.PI*2;
    var weight=new THREE.Mesh(new THREE.CylinderGeometry(0.05,0.05,0.09,16),M.screw);
    weight.rotation.x=Math.PI/2;weight.position.set(Math.cos(ba)*0.46,Math.sin(ba)*0.46,0);balance.add(weight);}
  balance.add(disc(0.06,0.24,M.steel,20));
  var hairspring=new THREE.Mesh(new THREE.TorusGeometry(0.2,0.016,8,64),M.screw);
  hairspring.position.z=0.12;balance.add(hairspring);
  moveP.group.add(balance);
  for(var k=0;k<7;k++){var ja=k/7*Math.PI*2+0.4;
    var jj=new THREE.Mesh(new THREE.SphereGeometry(0.05,18,14),M.jewel);
    jj.position.set(Math.cos(ja)*1.42,Math.sin(ja)*1.42,0);jj.scale.z=0.55;moveP.group.add(jj);}
})();
var dialP=part('dial','Dial & Hands',V3(1.8,1.15,0.35),V3(0,0,1),1.15,0.35);
var hourHand,minHand,secHand;
(function(){
  var dial=disc(1.84,0.07,M.steelDark);dial.position.z=0.16;dialP.group.add(dial);
  var face=new THREE.Mesh(new THREE.CircleGeometry(1.84,96),
    new THREE.MeshStandardMaterial({map:dialTex,metalness:0.4,roughness:0.3}));
  face.position.z=0.198;face.receiveShadow=true;dialP.group.add(face);
  for(var i=0;i<12;i++){
    if(i===6||i===3)continue;
    var a=i/12*Math.PI*2;
    var marker=new THREE.Mesh(new THREE.BoxGeometry(i%3===0?0.11:0.07,i%3===0?0.34:0.24,0.06),i===0?M.goldBright:M.gold);
    marker.position.set(Math.sin(a)*1.42,Math.cos(a)*1.42,0.225);
    marker.rotation.z=-a;marker.castShadow=true;dialP.group.add(marker);
    var pip=new THREE.Mesh(new THREE.SphereGeometry(0.035,14,10),
      new THREE.MeshStandardMaterial({color:0xf5ecd4,emissive:0xcfb87a,emissiveIntensity:0.55,roughness:0.4}));
    pip.position.set(Math.sin(a)*1.63,Math.cos(a)*1.63,0.22);dialP.group.add(pip);
  }
  function hand(len,wid,mat,tail){
    var s=new THREE.Shape();
    s.moveTo(-wid/2,-tail);s.lineTo(wid/2,-tail);s.lineTo(wid*0.16,len*0.82);
    s.lineTo(0,len);s.lineTo(-wid*0.16,len*0.82);s.closePath();
    var g=new THREE.ExtrudeGeometry(s,{depth:0.035,bevelEnabled:true,bevelThickness:0.008,bevelSize:0.008,bevelSegments:1});
    var m=new THREE.Mesh(g,mat);m.castShadow=true;
    var grp=new THREE.Group();grp.add(m);return grp;
  }
  hourHand=hand(0.92,0.17,M.goldBright,0.22);hourHand.position.z=0.27;dialP.group.add(hourHand);
  minHand=hand(1.42,0.13,M.goldBright,0.26);minHand.position.z=0.32;dialP.group.add(minHand);
  secHand=new THREE.Group();secHand.position.set(0,-0.81,0.27);
  var needle=new THREE.Mesh(new THREE.BoxGeometry(0.028,0.42,0.02),M.screw);
  needle.position.y=0.1;secHand.add(needle);
  var counter=new THREE.Mesh(new THREE.CylinderGeometry(0.055,0.055,0.025,24),M.screw);
  counter.rotation.x=Math.PI/2;counter.position.y=-0.13;secHand.add(counter);
  dialP.group.add(secHand);
  var pin=disc(0.09,0.12,M.gold,32);pin.position.z=0.33;dialP.group.add(pin);
  var dateC=document.createElement('canvas');dateC.width=128;dateC.height=96;
  var dctx=dateC.getContext('2d');dctx.fillStyle='#ece5d8';dctx.fillRect(0,0,128,96);
  dctx.fillStyle='#14161c';dctx.font='700 56px Georgia, serif';dctx.textAlign='center';
  dctx.fillText(String(new Date().getDate()),64,68);
  var dateTex=new THREE.CanvasTexture(dateC);dateTex.colorSpace=THREE.SRGBColorSpace;
  var dateWin=new THREE.Mesh(new THREE.BoxGeometry(0.34,0.26,0.03),
    new THREE.MeshStandardMaterial({map:dateTex,roughness:0.5,metalness:0.1}));
  dateWin.position.set(1.18,0,0.21);dialP.group.add(dateWin);
})();
var bezelP=part('bezel','Gold Bezel',V3(-1.95,1.5,0.45),V3(0,0,1),2.15,-0.3);
(function(){
  bezelP.group.add(latheZ([[1.8,0.18],[1.98,0.22],[2.08,0.34],[2.02,0.48],[1.86,0.5],[1.8,0.42],[1.8,0.18]],M.gold));
  for(var i=0;i<60;i++){
    var a=i/60*Math.PI*2,big=i%5===0;
    var tick=new THREE.Mesh(new THREE.BoxGeometry(0.035,big?0.16:0.09,0.03),big?M.black:M.steelDark);
    tick.position.set(Math.sin(a)*1.94,Math.cos(a)*1.94,0.5);
    tick.rotation.z=-a;bezelP.group.add(tick);
  }
  var pearl=new THREE.Mesh(new THREE.SphereGeometry(0.07,20,16),
    new THREE.MeshStandardMaterial({color:0xf5ecd4,emissive:0xcfb87a,emissiveIntensity:0.7,roughness:0.35}));
  pearl.position.set(0,1.94,0.52);bezelP.group.add(pearl);
})();
var crystalP=part('crystal','Sapphire Crystal',V3(1.4,1.95,0.6),V3(0,0,1),3.15,0.18);
(function(){
  var dome=latheZ([[0.01,0.72],[0.7,0.7],[1.3,0.64],[1.7,0.55],[1.86,0.44],[1.86,0.36],[0.01,0.36]],M.crystal,96);
  dome.castShadow=false;dome.renderOrder=5;crystalP.group.add(dome);
  var edge=new THREE.Mesh(new THREE.TorusGeometry(1.86,0.028,12,96),M.goldBright);
  edge.position.z=0.42;crystalP.group.add(edge);
})();
var flyScrews=[];
for(var fs=0;fs<8;fs++){
  var fa=fs/8*Math.PI*2+0.2;
  var sc2=screw(0.08);
  sc2.position.set(Math.cos(fa)*1.95,Math.sin(fa)*1.95,0.3);
  watch.add(sc2);
  flyScrews.push({mesh:sc2,base:sc2.position.clone(),dir:V3(Math.cos(fa),Math.sin(fa),0.9).normalize(),spin:2+fs});
}
/* watch particle cloud removed: clean, dot-free portfolio */

var labelBox=document.getElementById('labels');
parts.forEach(function(p){
  if(p.name==='strap')return;
  var el=document.createElement('div');el.className='part-label';el.textContent=p.label;
  labelBox.appendChild(el);p.el=el;
});

var explode=0,explodeTarget=0,scrollDriven=true,autoDemo=0,autoT0=0;
window.addEventListener('scroll',function(){if(autoDemo!==2){autoDemo=2;scrollDriven=true;}},{passive:true});
window.addEventListener('pointerdown',function(){if(autoDemo!==2){autoDemo=2;scrollDriven=true;}});
var slider=document.getElementById('explode');
var clockEl=document.getElementById('clock');
var dragY=0,dragX=0,velY=0,velX=0,dragging=false,lastPX=0,lastPY=0,autoAngle=0,spinOn=true,lastDragEnd=-99;
window.__resumeScrollDrive=function(){scrollDriven=true;};
slider.addEventListener('input',function(){
  if(bg)return;scrollDriven=false;explodeTarget=slider.value/1000;
});
var spinBtn=document.getElementById('spinToggle');
if(spinBtn){spinBtn.addEventListener('click',function(){spinOn=!spinOn;spinBtn.textContent=spinOn?'\u21bb 360\u00b0: on':'\u21bb 360\u00b0: paused';spinBtn.setAttribute('aria-pressed',String(spinOn));});}
renderer.domElement.addEventListener('pointerdown',function(e){
  dragging=true;lastPX=e.clientX;lastPY=e.clientY;
});
window.addEventListener('pointerdown',function(e){
  if(dragging||e.pointerType!=='mouse')return;
  if(e.target&&e.target.closest&&e.target.closest('a,button,input,select,textarea,nav,footer,.controls,dialog,label'))return;
  dragging=true;lastPX=e.clientX;lastPY=e.clientY;
});
window.addEventListener('pointermove',function(e){
  if(!dragging)return;
  var dx=e.clientX-lastPX,dy=e.clientY-lastPY;
  lastPX=e.clientX;lastPY=e.clientY;
  dragY+=dx*0.008;velY=dx*0.008;
  dragX=Math.max(-1.15,Math.min(1.15,dragX+dy*0.005));velX=dy*0.005;
});
window.addEventListener('pointerup',function(){dragging=false;lastDragEnd=elapsed;});
window.addEventListener('pointermove',function(e){mouseX=(e.clientX/innerWidth-0.5)*2;mouseY=(e.clientY/innerHeight-0.5)*2;},{passive:true});

function scrollProgress(){
  var max=document.documentElement.scrollHeight-innerHeight;
  return max>0?Math.min(1,Math.max(0,scrollY/max)):0;
}
function keyframe(p,keys){
  for(var i=0;i<keys.length-1;i++){
    var a=keys[i],b=keys[i+1];
    if(p>=a[0]&&p<=b[0]){var t=(p-a[0])/Math.max(0.0001,b[0]-a[0]);
      t=t*t*(3-2*t);return a[1]+(b[1]-a[1])*t;}
  }
  return keys[keys.length-1][1];
}
var EXP_KEYS=[[0,0],[0.14,0.45],[0.34,1],[0.6,1],[0.8,0.4],[0.94,0],[1,0]];
var X_KEYS=[[0,1],[0.2,-1],[0.42,1],[0.62,-1],[0.82,1],[1,1]];
function easeInOut(t){return t<0.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;}

var revealIO=new IntersectionObserver(function(entries){
  entries.forEach(function(en){if(en.isIntersecting)en.target.classList.add('in');});
},{threshold:0.18});
document.querySelectorAll('.reveal').forEach(function(el){revealIO.observe(el);});
window.addEventListener('resize',function(){
  var _sr=stageSize();camera.aspect=_sr.w/_sr.h;camera.updateProjectionMatrix();
  renderer.setSize(_sr.w,_sr.h);
});
var firstFrame=true,lastNow=performance.now(),elapsed=0,tmpV=new THREE.Vector3(),lastRender=0,slowFrames=0,degraded=false,mouseX=0,mouseY=0;
function pad(n){return (n<10?'0':'')+n;}
function frame(){
  requestAnimationFrame(frame);
  try{
    var nowMs=performance.now();
    if(nowMs-lastRender<32)return;
    var frameGap=nowMs-lastRender;lastRender=nowMs;
    if(!degraded&&frameGap>90&&elapsed>2){if(++slowFrames>24){degraded=true;renderer.setPixelRatio(0.72);var _sd=stageSize();renderer.setSize(_sd.w,_sd.h);}}
    var dt=Math.min((nowMs-lastNow)/1000,0.05);lastNow=nowMs;elapsed+=dt;var t=elapsed;
    var p=scrollProgress(),mobile=innerWidth<821;
    if(bg){explodeTarget=0;}else if(scrollDriven){explodeTarget=keyframe(p,EXP_KEYS);}
    var bandEl=document.querySelector('.watch-band');
    var bandInView=false;
    if(bandEl){var br=bandEl.getBoundingClientRect();var bandVis=Math.max(0,Math.min(br.bottom,innerHeight)-Math.max(br.top,0));bandInView=bandVis>innerHeight*0.55&&br.top<innerHeight*0.5&&br.bottom>innerHeight*0.5;}
    if(bg){explodeTarget=!bandInView?0:pageWatch.explode==='pulse'?(reduced?0:Math.max(0,Math.min(0.5,0.22+0.16*Math.sin(t*0.55)))):pageWatch.explode==='none'?0:keyframe(p,EXP_KEYS)*Math.max(pageWatch.explodeCap,0.35);}
    if(!bg&&autoDemo===0&&!reduced&&scrollDriven&&elapsed>5&&scrollY<10){autoDemo=1;autoT0=elapsed;}
    if(autoDemo===1){var at=elapsed-autoT0;if(at>5.2){autoDemo=2;scrollDriven=true;}else{scrollDriven=false;explodeTarget=at<2.2?at/2.2:(at<3.4?1:Math.max(0,1-(at-3.4)/1.8));}}
    explode+=(explodeTarget-explode)*Math.min(1,dt*4.2);
    if(document.activeElement!==slider)slider.value=Math.round(explode*1000);
    var e=easeInOut(Math.max(0,Math.min(1,explode)));
    parts.forEach(function(part,i){
      var local=Math.max(0,Math.min(1,e*1.25-i*0.035)),le=easeInOut(local);
      part.group.position.copy(part.base).addScaledVector(part.dir,part.dist*le);
      part.group.rotation.z=part.spin*le;
    });
    flyScrews.forEach(function(s){
      s.mesh.position.copy(s.base).addScaledVector(s.dir,1.1*e);
      s.mesh.rotation.z=s.spin*e;s.mesh.rotation.x=e*2.2;
    });
    gears.forEach(function(g){g.mesh.rotation.z+=g.speed*dt*(reduced?0.3:1)*(1+e*1.4)*pageWatch.gear;});
    if(balance)balance.rotation.z=Math.sin(t*9)*0.85+Math.sin(t*4.3)*0.12;
    var now=new Date();
    var sec=now.getSeconds()+now.getMilliseconds()/1000;
    var min=now.getMinutes()+sec/60,hr=(now.getHours()%12)+min/60;
    hourHand.rotation.z=-hr/12*Math.PI*2;
    minHand.rotation.z=-min/60*Math.PI*2;
    secHand.rotation.z=-sec/60*Math.PI*2;
    clockEl.innerHTML='Your time <b>'+pad(now.getHours())+':'+pad(now.getMinutes())+':'+pad(now.getSeconds())+'</b>';
    if(!dragging){dragY+=velY;velY*=0.94;dragX+=velX;velX*=0.94;dragX=Math.max(-1.15,Math.min(1.15,dragX));if(spinOn&&!reduced&&elapsed-lastDragEnd>1.5){autoAngle+=dt*0.35*pageWatch.spin;}}
    var side=1;/* parked right on Home: no side travel, never straddles a card border */
    var intro=reduced?1:Math.min(1,elapsed/3.0),introE=1-Math.pow(1-intro,3);
    var camZNow=(mobile?16:13.4)-e*1.1+(1-introE)*3.2+pageWatch.camZ;
    var halfHNow=Math.tan(19*Math.PI/180)*camZNow;
    var halfWNow=halfHNow*camera.aspect;
    var pxPerUnitNow=innerHeight/(2*halfHNow);
    var targetX=0,targetY=0,frameS=0.5;
    if(mobile){targetX=0;targetY=3.2;frameS=0.46;}
    else{
      var contentRight=innerWidth*0.5,surfList=document.querySelectorAll('main .col,main .panel,main .product,main .proj,main .layer,main .skill-detail,main .timeline .row,main .stat,main .next-card,main .anim-stage,main .venture-head,main .pillar,main .step,main .journey,main .carousel,main .founder-strip,main .play-disc,main .feature-demo,main .search-box,main .venture>p,main .domain-anim,main .proj-visual,main .form-field');
      for(var si=0;si<surfList.length;si++){
        var sR=surfList[si].getBoundingClientRect();
        if(sR.bottom<0||sR.top>innerHeight||sR.width<4||sR.height<4)continue;
        if(sR.right>contentRight)contentRight=sR.right;
      }
      var slotL=contentRight+14,slotR=innerWidth-14;
      if(bandInView){slotL=innerWidth*0.52;slotR=innerWidth-14;}
      var slotW=Math.max(0,slotR-slotL);
      var radW=Math.max(2.55,Math.sqrt(1.86*1.86+Math.pow(0.72+3.15*e,2)))*1.06;
      var fitS=Math.min(slotW/(2*radW*pxPerUnitNow),(innerHeight*0.92)/(8.2*pxPerUnitNow));
      frameS=Math.max(0.10,Math.min(0.85*pageWatch.scale,fitS));
      var _Rw=radW*frameS*1.03;
      var _persp=camZNow/Math.max(4,camZNow-_Rw);
      fitS=Math.min(slotW/(2*radW*_persp*pxPerUnitNow),(innerHeight*0.92)/(8.2*pxPerUnitNow));
      frameS=Math.max(0.10,Math.min(0.85*pageWatch.scale,fitS));
      _Rw=radW*frameS*1.03;_persp=camZNow/Math.max(4,camZNow-_Rw);
      var halfPx=radW*frameS*pxPerUnitNow*_persp;
      if(2*halfPx>slotW-4){slotL=14;slotR=innerWidth-14;slotW=slotR-slotL;fitS=Math.min(slotW/(2*radW*_persp*pxPerUnitNow),(innerHeight*0.92)/(8.2*pxPerUnitNow));frameS=Math.max(0.10,Math.min(0.85*pageWatch.scale,fitS));_Rw=radW*frameS*1.03;_persp=camZNow/Math.max(4,camZNow-_Rw);halfPx=radW*frameS*pxPerUnitNow*_persp;}
      var slotC=(slotL+slotR)/2+pageWatch.x*6;
      slotC=Math.max(slotL+halfPx,Math.min(slotR-halfPx,slotC));
      targetX=((slotC/innerWidth)*2-1)*halfWNow;
      targetY=0;
    }
    var sway=reduced?0:Math.sin(t*0.45)*0.22*pageWatch.sway;
    if(firstFrame){watch.position.x=targetX;watch.position.y=targetY;firstFrame=false;}
    else{watch.position.x+=(targetX-watch.position.x)*Math.min(1,dt*2.4);watch.position.y+=(targetY+Math.sin(t*0.8)*0.07-watch.position.y)*Math.min(1,dt*2.4);}
    if(!mobile){var _cx=(watch.position.x/halfWNow+1)/2*innerWidth;_cx=Math.max(halfPx+8,Math.min(innerWidth-8-halfPx,_cx));watch.position.x=((_cx/innerWidth)*2-1)*halfWNow;}
    var intro=reduced?1:Math.min(1,elapsed/3.0),introE=1-Math.pow(1-intro,3);
    watch.scale.setScalar(frameS*(0.62+0.38*introE)*(1+Math.sin(t*1.1)*0.03));
    watch.rotation.y=-0.38+e*0.55+autoAngle+dragY+sway+(1-introE)*-1.1+mouseX*0.14;
    watch.rotation.x=0.14-e*0.22+dragX+mouseY*0.08;
    watch.rotation.y+=pageWatch.yaw;
    watch.rotation.x+=pageWatch.pitch;
    watch.rotation.z=Math.sin(t*0.3)*0.015;
    camera.position.z=(mobile?16:13.4)-e*1.1+(1-introE)*3.2;
    camera.position.z+=pageWatch.camZ;
    camera.lookAt(0,mobile?0.2:watch.position.y*0.6,0);
    var targetOp=bg?(bandInView?0.95:(pageMotion==='ventures'?0.30:0.45)):Math.max(0.85,1-0.15*e);
    var curOp=(typeof stage._op==='number')?stage._op:targetOp;
    stage._op=curOp+(targetOp-curOp)*Math.min(1,dt*8);
    stage.style.visibility='visible';
    stage.style.opacity=String(stage._op);
    renderer.render(scene,camera);
    var showLabels=!bg&&e>0.45&&!mobile&&scrollY<innerHeight;
    var _lw=innerWidth,_lh=innerHeight;
    var _labels=[];
    parts.forEach(function(part){
      if(!part.el)return;
      if(!showLabels){part.el.style.opacity='0';return;}
      tmpV.copy(part.anchor).add(part.group.position);
      watch.localToWorld(tmpV);tmpV.project(camera);
      if(tmpV.z>1){part.el.style.opacity='0';return;}
      _labels.push({el:part.el,x:(tmpV.x*0.5+0.5)*_lw,y:(-tmpV.y*0.5+0.5)*_lh-26});
    });
    _labels.sort(function(a,b){return a.y-b.y;});
    var _li,_minY=19,_maxY=_lh-19;
    for(_li=1;_li<_labels.length;_li++){if(_labels[_li].y-_labels[_li-1].y<26)_labels[_li].y=_labels[_li-1].y+26;}
    if(_labels.length&&_labels[_labels.length-1].y>_maxY){var _sh=_labels[_labels.length-1].y-_maxY;for(_li=0;_li<_labels.length;_li++)_labels[_li].y-=_sh;}
    if(_labels.length&&_labels[0].y<_minY){var _sh2=_minY-_labels[0].y;for(_li=0;_li<_labels.length;_li++)_labels[_li].y+=_sh2;}
    for(_li=0;_li<_labels.length;_li++){var _L=_labels[_li];_L.y=Math.max(_minY,Math.min(_maxY,_L.y));_L.x=Math.max(90,Math.min(_lw-90,_L.x));_L.el.style.left=_L.x+'px';_L.el.style.top=_L.y+'px';_L.el.style.opacity=String(Math.min(1,(e-0.45)*2.4));}
  }catch(err){showErr(err.message||String(err));}
}
frame();
}
if(window.__threeReady && typeof window.__threeReady.then==='function'){window.__threeReady.then(function(){setTimeout(__bootWatch,30);}).catch(function(){var e=document.getElementById('err');if(e){e.style.display='block';e.textContent='3D scene note: Three.js failed to load. The portfolio content is fully readable.';}document.querySelectorAll('.reveal').forEach(function(el){el.classList.add('in');});});}else{window.addEventListener('load',function(){setTimeout(__bootWatch,30);});}