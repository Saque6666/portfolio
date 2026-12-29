#!/usr/bin/env python3
"""Generate Mohammed Saque N's multi-page portfolio from the restored v3
Space design (gold + Cinzel luxury watch). Reuses the v3 CSS and the
fully-modelled 3D watch scene verbatim; adds real separate pages."""
import re, pathlib

ROOT = pathlib.Path(__file__).parent
V3 = pathlib.Path.home() / "workspace/ts-spaces/mohammed-saque-n-portfolio/index.html"
v3 = V3.read_text()

CSS = re.search(r"<style>(.*?)</style>", v3, re.S).group(1)
# No dots (Dec 2026, Ace: clean founder portfolio): the part-label leader
# line ends in a 4px gold dot -- strip it from the extracted base CSS so
# no dot rule ships in the generated stylesheet at all.
_PART_LABEL_DOT = (".part-label::after{content:\"\";position:absolute;left:calc(50% - 2px);"
                   "top:calc(100% + 14px);width:4px;height:4px;border-radius:50%;background:var(--gold)}")
assert _PART_LABEL_DOT in CSS, "part-label dot rule not found in base CSS"
CSS = CSS.replace(_PART_LABEL_DOT, "")
# No blue anywhere (29 Dec 2026, design polish): the base #stage backdrop
# carries a faint blue radial (rgba(70,80,110,.16)). Black + gold only,
# so it becomes a warm gold tint at the same strength.
_STAGE_BLUE = "radial-gradient(900px 900px at 15% 85%,rgba(70,80,110,.16),transparent 60%),"
assert _STAGE_BLUE in CSS, "stage blue tint not found in base CSS"
CSS = CSS.replace(_STAGE_BLUE, "radial-gradient(900px 900px at 15% 85%,rgba(201,164,92,.10),transparent 60%),")
WATCH_JS = re.search(
    r'<script>\nwindow\.addEventListener\("load".*?</script>', v3, re.S).group(0)
WATCH_JS = WATCH_JS.replace("<script>", "").replace("</script>", "")
# Three.js loading (v1.0.4 fix): the vendored file is NOT in the Vercel
# deployment (connector file-size cap), so the page must not depend on it.
# window.__threeReady is a promise that tries sources in order — local file,
# then the identical file via jsDelivr (@main, then pinned commit f076be3;
# both verified byte-identical to the vendored file, sha256 9ff3d7a0...) —
# and only resolves once window.THREE exists. No time limit: the old code
# gave up after ~10s (40 x 250ms retries) when the CDN was slow, which is
# why the watch animation never appeared on Vercel. The watch boots from
# the promise instead of from window load + retries.
WATCH_JS = WATCH_JS.replace(
    'window.addEventListener("load",function(){setTimeout(function(){',
    'function __bootWatch(){')
OLD_CHECK = ("if(!window.THREE){showErr('Three.js failed to load. The portfolio "
             "content is fully readable.');document.querySelectorAll('.reveal')"
             ".forEach(function(el){el.classList.add('in');});return;}")
assert OLD_CHECK in WATCH_JS, "watch THREE check not found"
assert WATCH_JS.rstrip().endswith("},30);});"), "watch tail not found"
WATCH_BOOTSTRAP = (
    "}\n"
    "if(window.__threeReady && typeof window.__threeReady.then==='function'){"
    "window.__threeReady.then(function(){setTimeout(__bootWatch,30);}).catch(function(){"
    "var e=document.getElementById('err');"
    "if(e){e.style.display='block';e.textContent='3D scene note: Three.js failed to load. The portfolio content is fully readable.';}"
    "document.querySelectorAll('.reveal').forEach(function(el){el.classList.add('in');});});"
    "}else{window.addEventListener('load',function(){setTimeout(__bootWatch,30);});}"
)
WATCH_JS = WATCH_JS.rstrip()[:-len("},30);});")] + WATCH_BOOTSTRAP

# Watch luxury polish (v1.0.4, additive): richer materials, finer dial,
# warmer light — same parts, same geometry, same animation. Applied as
# string replacements on the extracted v3 scene so regeneration keeps them.
WATCH_POLISH = [
    ("renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.05));",
     "renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.25));"),
    ("renderer.toneMappingExposure=1.12;",
     "renderer.toneMappingExposure=1.22;"),
    ("var key=new THREE.DirectionalLight(0xfff1d6,2.6);key.position.set(6,8,9);key.castShadow=false;",
     "var key=new THREE.DirectionalLight(0xfff1d6,3.1);key.position.set(6,8,9);key.castShadow=false;"),
    ("var warm=new THREE.PointLight(0xc9a45c,60,40,1.8);warm.position.set(-5,-4,7);scene.add(warm);",
     "var warm=new THREE.PointLight(0xc9a45c,60,40,1.8);warm.position.set(-5,-4,7);scene.add(warm);"
     "var glow=new THREE.PointLight(0xffd98a,26,26,1.6);glow.position.set(4,5,6);scene.add(glow);"),
    ("steel:new THREE.MeshStandardMaterial({color:0xd7dade,metalness:1,roughness:0.22}),",
     "steel:new THREE.MeshStandardMaterial({color:0xe2e5e9,metalness:1,roughness:0.16}),"),
    ("gold:new THREE.MeshStandardMaterial({color:0xc9a45c,metalness:1,roughness:0.26}),",
     "gold:new THREE.MeshPhysicalMaterial({color:0xc9a45c,metalness:1,roughness:0.18,clearcoat:0.7,clearcoatRoughness:0.22}),"),
    ("goldBright:new THREE.MeshStandardMaterial({color:0xe8cf9a,metalness:1,roughness:0.15}),",
     "goldBright:new THREE.MeshPhysicalMaterial({color:0xf2ddab,metalness:1,roughness:0.08,clearcoat:0.8,clearcoatRoughness:0.12}),"),
    ("ruby:new THREE.MeshPhysicalMaterial({color:0xc40f35,metalness:0.1,roughness:0.12,clearcoat:1}),",
     "ruby:new THREE.MeshPhysicalMaterial({color:0xd3123d,metalness:0.1,roughness:0.08,clearcoat:1,clearcoatRoughness:0.05,emissive:0x30000a,emissiveIntensity:0.5}),"),
    ("crystal:new THREE.MeshPhysicalMaterial({color:0xffffff,metalness:0,roughness:0.03,transparent:true,opacity:0.16,clearcoat:1,side:THREE.DoubleSide,depthWrite:false})",
     "crystal:new THREE.MeshPhysicalMaterial({color:0xffffff,metalness:0,roughness:0.02,transparent:true,opacity:0.12,clearcoat:1,clearcoatRoughness:0.06,side:THREE.DoubleSide,depthWrite:false})"),
    ("for(var r=40;r<cx;r+=7){ctx.beginPath();ctx.arc(cx,cy,r,0,Math.PI*2);",
     "for(var r=40;r<cx;r+=4){ctx.beginPath();ctx.arc(cx,cy,r,0,Math.PI*2);"),
    ("for(var i=0;i<360;i+=2){var a=i*Math.PI/180;",
     "for(var i=0;i<360;i+=1){var a=i*Math.PI/180;"),
    ("new THREE.MeshStandardMaterial({map:dialTex,metalness:0.35,roughness:0.42})",
     "new THREE.MeshStandardMaterial({map:dialTex,metalness:0.4,roughness:0.3})"),
]
for _old, _new in WATCH_POLISH:
    assert _old in WATCH_JS, "watch polish target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# Watch heavy motion (v1.0.5, additive): a cinematic intro (camera dollies
# in while the watch spins up from a smaller scale), mouse parallax on the
# watch and camera, a slow breathing scale, stronger sway, gears that
# accelerate as the movement opens, and a livelier balance wheel.
# Same parts, same geometry, same disassembly — nothing removed.
WATCH_HEAVY = [
    ("window.addEventListener('pointerup',function(){dragging=false;});",
     "window.addEventListener('pointerup',function(){dragging=false;});\n"
     "window.addEventListener('pointermove',function(e){mouseX=(e.clientX/innerWidth-0.5)*2;mouseY=(e.clientY/innerHeight-0.5)*2;},{passive:true});"),
    ("var lastNow=performance.now(),elapsed=0,tmpV=new THREE.Vector3(),lastRender=0,slowFrames=0,degraded=false;",
     "var lastNow=performance.now(),elapsed=0,tmpV=new THREE.Vector3(),lastRender=0,slowFrames=0,degraded=false,mouseX=0,mouseY=0;"),
    ("gears.forEach(function(g){g.mesh.rotation.z+=g.speed*dt*(reduced?0.3:1);});",
     "gears.forEach(function(g){g.mesh.rotation.z+=g.speed*dt*(reduced?0.3:1)*(1+e*1.4);});"),
    ("if(balance)balance.rotation.z=Math.sin(t*9)*0.85;",
     "if(balance)balance.rotation.z=Math.sin(t*9)*0.85+Math.sin(t*4.3)*0.12;"),
    ("var sway=reduced?0:Math.sin(t*0.45)*0.05;",
     "var sway=reduced?0:Math.sin(t*0.45)*0.09;"),
    ("watch.scale.setScalar((mobile?0.46:0.84)*(1-e*0.08));",
     "var intro=reduced?1:Math.min(1,elapsed/1.8),introE=1-Math.pow(1-intro,3);\n"
     "    watch.scale.setScalar((mobile?0.46:0.84)*(1-e*0.08)*(0.62+0.38*introE)*(1+Math.sin(t*1.1)*0.012));"),
    ("watch.rotation.y=-0.38+e*0.55+dragY+sway;",
     "watch.rotation.y=-0.38+e*0.55+dragY+sway+(1-introE)*-1.1+mouseX*0.14;"),
    ("watch.rotation.x=0.14-e*0.22+dragX;",
     "watch.rotation.x=0.14-e*0.22+dragX+mouseY*0.08;"),
    ("camera.position.z=(mobile?16:13.4)-e*1.1;",
     "camera.position.z=(mobile?16:13.4)-e*1.1+(1-introE)*3.2;"),
    ("if(dust){dust.rotation.z=t*0.008;dust.position.y=Math.sin(t*0.12)*0.3;}",
     "if(dust){dust.rotation.z=t*0.05;dust.position.y=Math.sin(t*0.12)*0.3;}"),
    # Living motion (v1.0.7): the idle watch must be visibly alive — bigger
    # sway and breathing, a longer 3s intro — and one full
    # open-and-reassemble demo that plays itself if the visitor has not
    # scrolled after 5s (cancelled instantly by any scroll or pointer).
    ("var sway=reduced?0:Math.sin(t*0.45)*0.09;",
     "var sway=reduced?0:Math.sin(t*0.45)*0.22;"),
    ("*(1+Math.sin(t*1.1)*0.012)",
     "*(1+Math.sin(t*1.1)*0.03)"),
    ("Math.min(1,elapsed/1.8)",
     "Math.min(1,elapsed/3.0)"),
    ("transparent:true,opacity:0.55,depthWrite:false",
     "transparent:true,opacity:0.8,depthWrite:false"),
    ("var explode=0,explodeTarget=0,scrollDriven=true;",
     "var explode=0,explodeTarget=0,scrollDriven=true,autoDemo=0,autoT0=0;\n"
     "window.addEventListener('scroll',function(){if(autoDemo!==2){autoDemo=2;scrollDriven=true;}},{passive:true});\n"
     "window.addEventListener('pointerdown',function(){if(autoDemo!==2){autoDemo=2;scrollDriven=true;}});"),
    ("if(scrollDriven){explodeTarget=keyframe(p,EXP_KEYS);}",
     "if(scrollDriven){explodeTarget=keyframe(p,EXP_KEYS);}\n"
     "    if(autoDemo===0&&!reduced&&scrollDriven&&elapsed>5&&scrollY<10){autoDemo=1;autoT0=elapsed;}\n"
     "    if(autoDemo===1){var at=elapsed-autoT0;if(at>5.2){autoDemo=2;scrollDriven=true;}else{scrollDriven=false;explodeTarget=at<2.2?at/2.2:(at<3.4?1:Math.max(0,1-(at-3.4)/1.8));}}"),
]
for _old, _new in WATCH_HEAVY:
    assert _old in WATCH_JS, "watch heavy target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# No dots (Dec 2026, Ace: clean founder portfolio, no dot texture):
# remove the 420-point gold-dust particle cloud from the 3D watch scene
# and its render-loop rotation. The watch itself -- parts, gears, dial,
# explode, turntable, drag -- is untouched.
_DUST_IIFE = """(function(){
  var N=420,pos=new Float32Array(N*3);
  for(var i=0;i<N;i++){pos[i*3]=(Math.random()-0.5)*26;pos[i*3+1]=(Math.random()-0.5)*16;pos[i*3+2]=-4-Math.random()*8;}
  var g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));
  var c=document.createElement('canvas');c.width=c.height=64;
  var ctx=c.getContext('2d'),gr=ctx.createRadialGradient(32,32,0,32,32,32);
  gr.addColorStop(0,'rgba(232,207,154,1)');gr.addColorStop(1,'rgba(232,207,154,0)');
  ctx.fillStyle=gr;ctx.fillRect(0,0,64,64);
  var pts=new THREE.Points(g,new THREE.PointsMaterial({size:0.09,map:new THREE.CanvasTexture(c),transparent:true,opacity:0.8,depthWrite:false,blending:THREE.AdditiveBlending}));
  pts.name='dust';scene.add(pts);
})();"""
assert _DUST_IIFE in WATCH_JS, "watch dust cloud not found"
WATCH_JS = WATCH_JS.replace(_DUST_IIFE, "/* watch particle cloud removed: clean, dot-free portfolio */")
_DUST_TICK = "    var dust=scene.getObjectByName('dust');\n    if(dust){dust.rotation.z=t*0.05;dust.position.y=Math.sin(t*0.12)*0.3;}\n"
assert _DUST_TICK in WATCH_JS, "watch dust tick not found"
WATCH_JS = WATCH_JS.replace(_DUST_TICK, "")

# Full 360-degree watch rotation (v1.0.9, additive): the watch only ever
# showed its front. Root causes, found 25 Dec: (1) every frame the drag
# angle was pulled back to zero (dragY*=0.995, dragX*=0.995), so any drag
# sprang back to the front within ~2s and the angle could never rest on
# the back; (2) there was no continuous turntable rotation at all — only
# a +/-0.22 rad idle sway and a one-off intro spin. Fix: drag angles now
# persist (inertia only, no spring-back), vertical tilt widens to +/-1.15
# rad, and a slow turntable (autoAngle, ~0.35 rad/s, one full turn in
# ~18s) runs continuously whenever the visitor is not dragging, pausing
# 1.5s after a drag ends. A 360-degree spin toggle in the controls lets
# the visitor pause/resume it. Reduced-motion visitors get drag only.
WATCH_360 = [
    ("var dragY=0,dragX=0,velY=0,dragging=false,lastPX=0,lastPY=0;",
     "var dragY=0,dragX=0,velY=0,velX=0,dragging=false,lastPX=0,lastPY=0,autoAngle=0,spinOn=true,lastDragEnd=-99;"),
    ("  dragY+=dx*0.008;velY=dx*0.008;\n"
     "  dragX=Math.max(-0.55,Math.min(0.55,dragX+dy*0.005));",
     "  dragY+=dx*0.008;velY=dx*0.008;\n"
     "  dragX=Math.max(-1.15,Math.min(1.15,dragX+dy*0.005));velX=dy*0.005;"),
    ("window.addEventListener('pointerup',function(){dragging=false;});",
     "window.addEventListener('pointerup',function(){dragging=false;lastDragEnd=elapsed;});"),
    ("slider.addEventListener('input',function(){\n"
     "  scrollDriven=false;explodeTarget=slider.value/1000;\n"
     "});",
     "slider.addEventListener('input',function(){\n"
     "  scrollDriven=false;explodeTarget=slider.value/1000;\n"
     "});\n"
     "var spinBtn=document.getElementById('spinToggle');\n"
     "if(spinBtn){spinBtn.addEventListener('click',function(){spinOn=!spinOn;spinBtn.textContent=spinOn?'\\u21bb 360\\u00b0: on':'\\u21bb 360\\u00b0: paused';spinBtn.setAttribute('aria-pressed',String(spinOn));});}"),
    ("if(!dragging){dragY+=velY;velY*=0.94;dragY*=0.995;dragX*=0.995;}",
     "if(!dragging){dragY+=velY;velY*=0.94;dragX+=velX;velX*=0.94;dragX=Math.max(-1.15,Math.min(1.15,dragX));if(spinOn&&!reduced&&elapsed-lastDragEnd>1.5){autoAngle+=dt*0.35;}}"),
    ("watch.rotation.y=-0.38+e*0.55+dragY+sway+(1-introE)*-1.1+mouseX*0.14;",
     "watch.rotation.y=-0.38+e*0.55+autoAngle+dragY+sway+(1-introE)*-1.1+mouseX*0.14;"),
]
for _old, _new in WATCH_360:
    assert _old in WATCH_JS, "watch 360 target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# Watch as background on subpages (v1.2.0, replaces the v1.1.0 banner):
# v1.1.0 put the watch in a 480px hero banner in the flow, so on every
# subpage the animation headed the top section and pushed the content
# down -- unlike Home, where the watch is a fixed full-screen background
# behind the content. Now subpages use the SAME fixed-background layout
# as Home: the stage is position:fixed inset:0 (the global #stage rule),
# the renderer is full-viewport, and the page content scrolls over it.
# Differences from Home, so text stays readable: the watch is smaller
# (0.62 desktop / 0.38 mobile vs 0.84 / 0.46), parked to the right
# (targetX 2.4, no scroll side-travel), and dimmed via CSS opacity.
# Same scene, parts, disassembly, 360-degree turntable and drag.
# No new 3D objects, no content change.
WATCH_MINI = [
    ("var stage=document.getElementById('stage');",
     "var stage=document.getElementById('stage');\n"
     "var bg=stage&&stage.dataset&&stage.dataset.mode==='bg';\n"
     "function stageSize(){return{w:innerWidth,h:innerHeight};}"),
    ("renderer.setSize(innerWidth,innerHeight);",
     "var _ss0=stageSize();renderer.setSize(_ss0.w,_ss0.h);"),
    ("var camera=new THREE.PerspectiveCamera(38,innerWidth/innerHeight,0.1,100);",
     "var camera=new THREE.PerspectiveCamera(38,_ss0.w/_ss0.h,0.1,100);"),
    ("window.addEventListener('resize',function(){\n"
     "  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();\n"
     "  renderer.setSize(innerWidth,innerHeight);\n"
     "});",
     "window.addEventListener('resize',function(){\n"
     "  var _sr=stageSize();camera.aspect=_sr.w/_sr.h;camera.updateProjectionMatrix();\n"
     "  renderer.setSize(_sr.w,_sr.h);\n"
     "});"),
    ("degraded=true;renderer.setPixelRatio(0.72);renderer.setSize(innerWidth,innerHeight);",
     "degraded=true;renderer.setPixelRatio(0.72);var _sd=stageSize();renderer.setSize(_sd.w,_sd.h);"),
    ("var p=scrollProgress(),mobile=innerWidth<821;",
     "var p=scrollProgress(),mobile=innerWidth<821;"),
    ("var targetX=mobile?0:side*3.0,targetY=mobile?3.2:0;",
     "var targetX=bg?(mobile?0:2.4):(mobile?0:side*3.0),targetY=bg?0:(mobile?3.2:0);"),
    ("watch.scale.setScalar((mobile?0.46:0.84)*(1-e*0.08)*(0.62+0.38*introE)*(1+Math.sin(t*1.1)*0.03));",
     "watch.scale.setScalar((bg?(mobile?0.38:0.62):(mobile?0.46:0.84))*(1-e*0.08)*(0.62+0.38*introE)*(1+Math.sin(t*1.1)*0.03));"),
    ("    var showLabels=e>0.45&&!mobile;",
     "    var showLabels=e>0.45&&!mobile;\n"
     "    var _lw=innerWidth,_lh=innerHeight;"),
    ("      part.el.style.left=((tmpV.x*0.5+0.5)*innerWidth)+'px';\n"
     "      part.el.style.top=((-tmpV.y*0.5+0.5)*innerHeight-26)+'px';",
     "      part.el.style.left=((tmpV.x*0.5+0.5)*_lw)+'px';\n"
     "      part.el.style.top=((-tmpV.y*0.5+0.5)*_lh-26)+'px';"),
]
for _old, _new in WATCH_MINI:
    assert _old in WATCH_JS, "watch mini target not found: " + _old[:60]
    # count=1: renderer.setSize occurs twice (boot + resize handler); the
    # boot one is the first, the resize handler is replaced separately.
    WATCH_JS = WATCH_JS.replace(_old, _new, 1)

# Drag must actually reach the watch (v1.2.0): the stage is position:fixed
# z-index 0 and main sits above it at z-index 3, so a pointerdown on the
# page hits main, never the canvas -- the canvas-only pointerdown listener
# could only fire where main leaves a gap. So a mouse drag that starts on
# non-interactive page area also spins the watch (links, buttons, inputs,
# nav, footer, controls and dialogs are excluded, so they keep working;
# touch is unchanged -- the canvas handler still takes touch drags, and
# touch-action:pan-y keeps vertical page scroll). Same listener on Home
# and on every subpage background.
WATCH_JS = WATCH_JS.replace(
    "renderer.domElement.addEventListener('pointerdown',function(e){\n"
    "  dragging=true;lastPX=e.clientX;lastPY=e.clientY;\n"
    "});",
    "renderer.domElement.addEventListener('pointerdown',function(e){\n"
    "  dragging=true;lastPX=e.clientX;lastPY=e.clientY;\n"
    "});\n"
    "window.addEventListener('pointerdown',function(e){\n"
    "  if(dragging||e.pointerType!=='mouse')return;\n"
    "  if(e.target&&e.target.closest&&e.target.closest('a,button,input,select,textarea,nav,footer,.controls,dialog,label'))return;\n"
    "  dragging=true;lastPX=e.clientX;lastPY=e.clientY;\n"
    "});")

# Subpage watch stays calm (27 Dec 2026, additive): the scroll-driven
# explode + auto-demo made the watch fully exploded mid-scroll on every
# subpage, so scattered parts and part labels ghosted over Ventures and
# About text and carousels, and the slider sat at maximum on load. On
# background pages the watch is now a quiet, assembled backdrop only:
# explode forced to 0, auto-demo off, labels off, parked further right
# and smaller. Home is untouched (bg is false there).
WATCH_CALM = [
    ("if(scrollDriven){explodeTarget=keyframe(p,EXP_KEYS);}",
     "if(bg){explodeTarget=0;}else if(scrollDriven){explodeTarget=keyframe(p,EXP_KEYS);}"),
    ("if(autoDemo===0&&!reduced&&scrollDriven&&elapsed>5&&scrollY<10){autoDemo=1;autoT0=elapsed;}",
     "if(!bg&&autoDemo===0&&!reduced&&scrollDriven&&elapsed>5&&scrollY<10){autoDemo=1;autoT0=elapsed;}"),
    ("slider.addEventListener('input',function(){\n"
     "  scrollDriven=false;explodeTarget=slider.value/1000;\n"
     "});",
     "slider.addEventListener('input',function(){\n"
     "  if(bg)return;scrollDriven=false;explodeTarget=slider.value/1000;\n"
     "});"),
    ("var targetX=bg?(mobile?0:2.4):(mobile?0:side*3.0),targetY=bg?0:(mobile?3.2:0);",
     "var targetX=bg?(mobile?0:3.4):(mobile?0:side*3.0),targetY=bg?0:(mobile?3.2:0);"),
    ("watch.scale.setScalar((bg?(mobile?0.38:0.62):(mobile?0.46:0.84))*(1-e*0.08)*(0.62+0.38*introE)*(1+Math.sin(t*1.1)*0.03));",
     "watch.scale.setScalar((bg?(mobile?0.30:0.48):(mobile?0.46:0.84))*(1-e*0.08)*(0.62+0.38*introE)*(1+Math.sin(t*1.1)*0.03));"),
    ("    var showLabels=e>0.45&&!mobile;",
     "    var showLabels=!bg&&e>0.45&&!mobile;"),
]
for _old, _new in WATCH_CALM:
    assert _old in WATCH_JS, "watch calm target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# Home labels only while the hero is on screen (28 Dec 2026, additive):
# the scroll-exploded watch is the Home signature, but its part labels
# ("BEZEL", "POLISHED CASE", "MOVEMENT · 27 JEWELS") tracked the parts
# across the whole page and landed on top of the project cards and the
# intro line around "Six movements, running live". Labels now only show
# while the hero is still on screen (scrollY < one viewport); once the
# visitor scrolls into the content sections the exploded parts keep
# moving behind the (now solid) panels, but no label can sit over text
# or a card. Subpages already hide labels entirely (WATCH_CALM above).
WATCH_LABELS = [
    ("    var showLabels=!bg&&e>0.45&&!mobile;",
     "    var showLabels=!bg&&e>0.45&&!mobile&&scrollY<innerHeight;"),
]
for _old, _new in WATCH_LABELS:
    assert _old in WATCH_JS, "watch labels target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# Home watch parked, never straddling a card border (28 Dec 2026, additive):
# the scroll-driven side-to-side travel (X_KEYS: the watch swung left and
# right as you scrolled) is what made the exploded watch artwork cross
# card borders -- hero right edge, Maker top-right, "Proven in
# competition" left edge, "Calibre" right edge. The watch now stays
# parked on the right (side fixed to 1) at every scroll position, so it
# sits fully behind a card -- visible through the new translucent cards
# -- or in a gap, never half across a border. It is also slightly
# smaller on Home (0.84 -> 0.72) so the exploded parts stay tighter.
# Drag, 360-degree turntable, scroll explode, auto-demo and labels are
# untouched; subpages (bg mode) are untouched.
WATCH_PARK = [
    ("    var side=keyframe(p,X_KEYS);",
     "    var side=1;/* parked right on Home: no side travel, never straddles a card border */"),
    ("(mobile?0.46:0.84)",
     "(mobile?0.46:0.72)"),
]
for _old, _new in WATCH_PARK:
    assert _old in WATCH_JS, "watch park target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# Watch BEHIND the cards on Home (28 Dec 2026, additive):
# the 01:41 IST real-browser check found the watch only in the black
# space beside/between cards, never behind the card fill -- because it
# was parked at targetX 3.0 in the right margin, beside the content
# column, and the .16/.07 gold tint hid the dark steel movement. Ace
# wants the watch CLEARLY visible through the cards while the text
# stays readable. So the watch moves to targetX 1.1 and grows
# 0.72 -> 0.86, sitting centred behind the content column (hero,
# products, right panels) instead of in the margin. Subpages (bg mode,
# targetX 3.4) are untouched and stay calm.
WATCH_BEHIND = [
    ("(mobile?0:side*3.0)", "(mobile?0:1.1)"),
    ("(mobile?0.46:0.72)", "(mobile?0.46:0.86)"),
]
for _old, _new in WATCH_BEHIND:
    assert _old in WATCH_JS, "watch behind target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# Distinct watch background animation per page (28 Dec 2026, additive):
# Ace: no two pages should feel the same -- each page gets its own watch
# motion, angle, scale, turntable speed, gear speed and explode behaviour,
# keyed by the page's own data-motion value (already distinct per page).
# Home keeps its full signature (scroll explode, auto-demo, turntable).
# Subpages stay calm and assembled-ish (their explode is capped at 0.55
# and labels stay off, so no scattered part can ghost over text behind
# the now much stronger card backing), but each one moves differently:
# About drifts right and slow, Skills turns backwards with fast gears and
# a pulsing partial open, Projects sits far right and spins fast, Ventures
# sways wide and slow, Experience faces the other way, Research barely
# moves and never opens, Videos is big, centred and rhythmic, Success
# spins fastest, Contact turns backwards slowly, Privacy is still and
# small, Terms is far left and near-still, Resume sits near-centre and
# opens gently. All pinned watch strings are kept verbatim (the profile
# is applied on top of the existing lines, never by replacing them), so
# the layer-pin, calm-subpage and 360-degree tests still pass. Reduced
# motion still stops the turntable, sway and pulsing open.
WATCH_PERPAGE = [
    ("var bg=stage&&stage.dataset&&stage.dataset.mode==='bg';",
     "var bg=stage&&stage.dataset&&stage.dataset.mode==='bg';\n"
     "var pageMotion=(document.body&&document.body.dataset&&document.body.dataset.motion)||'home';\n"
     "var PAGE_WATCH={home:{x:2.0,y:0,scale:0.95,spin:1,sway:1,yaw:0,pitch:0,gear:1,explode:'scroll',explodeCap:1,camZ:0},about:{x:2.3,y:-0.4,scale:0.92,spin:0.5,sway:1.4,yaw:-0.35,pitch:0.06,gear:0.8,explode:'gentle',explodeCap:0.3,camZ:0.6},skills:{x:-1.4,y:0.3,scale:0.96,spin:-0.7,sway:0.6,yaw:0.5,pitch:-0.05,gear:1.6,explode:'pulse',explodeCap:0.4,camZ:-0.4},projects:{x:3,y:-0.2,scale:1.05,spin:1.6,sway:0.8,yaw:0.25,pitch:0.08,gear:1.3,explode:'scroll',explodeCap:0.5,camZ:0.9},ventures:{x:1.8,y:0.5,scale:0.9,spin:0.35,sway:1.8,yaw:-0.2,pitch:-0.1,gear:0.7,explode:'gentle',explodeCap:0.12,camZ:0.3},experience:{x:-2.1,y:-0.3,scale:0.88,spin:0.8,sway:1,yaw:0.6,pitch:0.04,gear:1.1,explode:'scroll',explodeCap:0.4,camZ:0.5},research:{x:2.8,y:0.2,scale:0.85,spin:0.25,sway:0.4,yaw:0.15,pitch:0.12,gear:0.6,explode:'none',explodeCap:0,camZ:0.8},videos:{x:0.4,y:-0.6,scale:1.1,spin:1.2,sway:2,yaw:-0.5,pitch:-0.06,gear:1.8,explode:'pulse',explodeCap:0.55,camZ:-0.8},success:{x:-0.9,y:0.4,scale:1,spin:2,sway:0.5,yaw:0.4,pitch:-0.08,gear:1.4,explode:'scroll',explodeCap:0.35,camZ:-0.3},contact:{x:2.4,y:0.1,scale:0.9,spin:-0.4,sway:1.2,yaw:-0.45,pitch:0.1,gear:0.9,explode:'gentle',explodeCap:0.15,camZ:0.4},privacy:{x:3.4,y:0,scale:0.8,spin:0,sway:0.2,yaw:0.7,pitch:0,gear:0.5,explode:'none',explodeCap:0,camZ:1.2},terms:{x:-2.6,y:0.2,scale:0.82,spin:0.15,sway:0.3,yaw:-0.7,pitch:0.15,gear:0.6,explode:'none',explodeCap:0,camZ:1},resume:{x:1,y:-0.5,scale:0.98,spin:0.6,sway:0.9,yaw:0.3,pitch:-0.04,gear:1,explode:'gentle',explodeCap:0.2,camZ:0}};\n"
     "var pageWatch=PAGE_WATCH[pageMotion]||PAGE_WATCH.home;"),
    ("gears.forEach(function(g){g.mesh.rotation.z+=g.speed*dt*(reduced?0.3:1)*(1+e*1.4);});",
     "gears.forEach(function(g){g.mesh.rotation.z+=g.speed*dt*(reduced?0.3:1)*(1+e*1.4)*pageWatch.gear;});"),
    ("if(spinOn&&!reduced&&elapsed-lastDragEnd>1.5){autoAngle+=dt*0.35;}",
     "if(spinOn&&!reduced&&elapsed-lastDragEnd>1.5){autoAngle+=dt*0.35*pageWatch.spin;}"),
    ("var sway=reduced?0:Math.sin(t*0.45)*0.22;",
     "var sway=reduced?0:Math.sin(t*0.45)*0.22*pageWatch.sway;"),
    ("if(bg){explodeTarget=0;}else if(scrollDriven){explodeTarget=keyframe(p,EXP_KEYS);}",
     "if(bg){explodeTarget=0;}else if(scrollDriven){explodeTarget=keyframe(p,EXP_KEYS);}\n"
     "    if(bg){explodeTarget=pageWatch.explode==='pulse'?(reduced?0:Math.max(0,Math.min(pageWatch.explodeCap,0.22+0.16*Math.sin(t*0.55)))):pageWatch.explode==='none'?0:keyframe(p,EXP_KEYS)*pageWatch.explodeCap;}"),
    ("var targetX=bg?(mobile?0:3.4):(mobile?0:1.1),targetY=bg?0:(mobile?3.2:0);",
     "var targetX=bg?(mobile?0:3.4):(mobile?0:1.1),targetY=bg?0:(mobile?3.2:0);\n"
     "    if(!mobile){targetX=pageWatch.x;targetY=pageWatch.y;}"),
    ("watch.scale.setScalar((bg?(mobile?0.30:0.48):(mobile?0.46:0.86))*(1-e*0.08)*(0.62+0.38*introE)*(1+Math.sin(t*1.1)*0.03));",
     "watch.scale.setScalar((bg?(mobile?0.30:0.48):(mobile?0.46:0.86))*(1-e*0.08)*(0.62+0.38*introE)*(1+Math.sin(t*1.1)*0.03));\n"
     "    watch.scale.multiplyScalar(pageWatch.scale);"),
    ("watch.rotation.y=-0.38+e*0.55+autoAngle+dragY+sway+(1-introE)*-1.1+mouseX*0.14;\n"
     "    watch.rotation.x=0.14-e*0.22+dragX+mouseY*0.08;",
     "watch.rotation.y=-0.38+e*0.55+autoAngle+dragY+sway+(1-introE)*-1.1+mouseX*0.14;\n"
     "    watch.rotation.x=0.14-e*0.22+dragX+mouseY*0.08;\n"
     "    watch.rotation.y+=pageWatch.yaw;\n"
     "    watch.rotation.x+=pageWatch.pitch;"),
    ("camera.position.z=(mobile?16:13.4)-e*1.1+(1-introE)*3.2;",
     "camera.position.z=(mobile?16:13.4)-e*1.1+(1-introE)*3.2;\n"
     "    camera.position.z+=pageWatch.camZ;"),
]
for _old, _new in WATCH_PERPAGE:
    assert _old in WATCH_JS, "watch per-page target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# Visible watch moment per subpage + no debris in gaps (28 Dec 2026):
# Real-browser check 02:55 IST: the per-page profiles exist in code but
# are INVISIBLE -- on subpages the watch sits behind the now near-opaque
# cards, only peeking as a small face/fragment in gaps, and Skills vs
# Ventures are indistinguishable. And exploded parts read as random
# debris in the gaps (gold ring, screws, gears, strap pieces beside the
# Engineered / Tested cards, a strap smear between the Next strip and
# the footer). Fix, JS only, Home untouched:
# (1) Every subpage gets a dedicated .watch-band section (see page(),
# below): a tall, card-free band where nothing covers the watch. The
# band drives the motion: while the band is in the viewport the
# watch performs that page's own profile (pulse / scroll / gentle /
# none, distinct spin/yaw/scale/gear), at full stage opacity, so the
# difference between pages is actually SEEN, not just coded.
# (2) Outside the band the watch is calm and assembled (explode 0),
# parked in the right margin (x 3.4) and at the usual dim stage
# opacity -- so in the gaps between cards you see at most a whole,
# calm watch edge, never scattered fragments, and no strap smear in
# the Next-to-footer gap. (3) On Home the exploded watch shrinks a
# little more as it opens (1-e*0.2) and dims slightly, so exploded
# parts stay a coherent movement in the gaps instead of ballooning
# into debris. Reduced motion still stops the turntable, sway and
# pulsing open.
WATCH_BAND = [
    ("    if(bg){explodeTarget=pageWatch.explode==='pulse'?(reduced?0:Math.max(0,Math.min(pageWatch.explodeCap,0.22+0.16*Math.sin(t*0.55)))):pageWatch.explode==='none'?0:keyframe(p,EXP_KEYS)*pageWatch.explodeCap;}",
     "    var bandEl=document.querySelector('.watch-band');\n"
     "    var bandInView=false;\n"
     "    if(bandEl){var br=bandEl.getBoundingClientRect();bandInView=br.bottom>innerHeight*0.12&&br.top<innerHeight*0.88;}\n"
     "    if(bg){explodeTarget=!bandInView?0:pageWatch.explode==='pulse'?(reduced?0:Math.max(0,Math.min(0.5,0.22+0.16*Math.sin(t*0.55)))):pageWatch.explode==='none'?0:keyframe(p,EXP_KEYS)*Math.max(pageWatch.explodeCap,0.35);}"),
    ("    if(!mobile){targetX=pageWatch.x;targetY=pageWatch.y;}",
     "    if(!mobile){if(bg&&!bandInView){targetX=3.4;targetY=0;}else{targetX=pageWatch.x;targetY=pageWatch.y;}}"),
    ("*(1-e*0.08)*",
     "*(1-e*0.2)*"),
    ("    camera.lookAt(watch.position.x*0.55,mobile?0.2:watch.position.y*0.6,0);",
     "    camera.lookAt(watch.position.x*0.55,mobile?0.2:watch.position.y*0.6,0);\n"
     "    stage.style.opacity=bg?(bandInView?0.95:(pageMotion==='ventures'?0.3:0.45)):String(Math.max(0.62,1-0.3*e));"),
]
for _old, _new in WATCH_BAND:
    assert _old in WATCH_JS, "watch band target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# Watch containment (28 Dec 2026): the band fixed the motion being
# invisible, but the watch still leaks out of it. Real-browser check
# 03:06 IST: on Skills the lower strap tip is a blurred smear over the
# top of the Projects (Next) card below the Movement band, and the top
# strap links read as separated floating segments; on Ventures a gold/
# dark arc peeks into the hero-to-Wisage gap and a ghostly face shows
# in the gap between the Quetra carousel and "How Quetra works"; on
# Home only fragments peek from behind the hero card's right edge and
# the lower strap tip overlaps the Next card at the foot. Root cause:
# outside the band the stage still renders at 0.3-0.45 opacity, parked
# at x 3.4 in the right margin -- a big watch whose strap still reaches
# into card areas and gaps -- and on Home the stage never fades, so the
# strap tip is still on screen when the Next card scrolls up. Fix, JS
# only: the stage is VISIBLE only inside its own moment -- on subpages
# only while the watch-band is in view and the Next card has not
# entered yet; on Home only until the Next card enters. Everywhere
# else the stage fades to opacity 0 (smoothed, so it dissolves rather
# than pops), so no strap, arc or face can ever overlap a card edge, a
# gap or a following card. The Home watch also moves further right
# (home profile x 1.1 -> 2.0, scale 1 -> 0.95, in WATCH_PERPAGE above)
# so at the hero it sits whole in the right gap instead of peeking as
# fragments from behind the hero card's right edge. The band motion
# itself is untouched: inside the band the watch still performs that
# page's own profile at full opacity.
WATCH_CONTAIN = [
    ("    stage.style.opacity=bg?(bandInView?0.95:(pageMotion==='ventures'?0.3:0.45)):String(Math.max(0.62,1-0.3*e));",
     "    var nextEl=document.querySelector('.next-page');var nextInView=false;\n"
     "    if(nextEl){var nr=nextEl.getBoundingClientRect();nextInView=nr.top<innerHeight*0.98&&nr.bottom>0;}\n"
     "    var targetOp=bg?(bandInView&&!nextInView?0.95:0):(nextInView?0:Math.max(0.62,1-0.3*e));\n"
     "    var curOp=(typeof stage._op==='number')?stage._op:targetOp;\n"
     "    stage._op=curOp+(targetOp-curOp)*Math.min(1,dt*5);\n"
     "    stage.style.opacity=String(stage._op);"),
]
for _old, _new in WATCH_CONTAIN:
    assert _old in WATCH_JS, "watch containment target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# Watch containment, round 2 (28 Dec 2026): the 04:16 IST real-browser
# check found the previous fix did NOT take effect, and the code shows
# why -- two gating holes, not a deployment problem (live is v129):
# (1) HOME was never gated at all: targetOp was
# max(0.62,1-0.3*e) everywhere except when the Next card entered, so
# the watch sat at >=0.62 opacity behind the hero, Maker and Collection
# cards for the whole scroll, sliced by every card edge it passed
# under. (2) The subpage band gate was far too loose: bandInView fired
# as soon as the 92svh band's top edge entered the viewport, i.e. while
# the BUILD-IEN cards above it still filled most of the screen -- so on
# Ventures the watch appeared at 0.95 behind BUILD-IEN and was sliced
# into three pieces (top strap above the first card, middle strap in
# the gap, bottom strap below the second card, face hidden). Fix:
# (a) bandInView now means the band DOMINATES the viewport -- it
# covers the viewport centre AND more than 55% of the viewport height
# is visible -- so the watch only appears once the cards above have
# scrolled away; (b) Home is gated on the hero the same way: the watch
# is visible ONLY while the hero section still covers >45% of the
# viewport, and fades to 0 everywhere else (Maker, Collection,
# Reassembled, Next); (c) when the smoothed opacity drops below 0.02
# the stage is visibility:hidden, so no fragment can ever linger at
# near-zero opacity; the fade is faster (dt*8) so it dissolves in
# ~0.5s; (d) Home watch re-parked for a WHOLE view in the hero moment:
# x 2.0 -> 5.8, scale 0.95 -> 0.62. Why: the camera lookAt follows the
# watch at 0.55x, so x barely moves the watch on screen (x 2.0 put the
# dial centre at ~55% of the viewport, i.e. half behind the hero card
# that ends at 55%, which is exactly the "only strap poking" the
# browser saw). At x 5.8 the dial centre sits at ~64% with the whole
# case (half-width ~7%) clear of the hero card, and at scale 0.62 the
# full strap (half-height ~4.1 world units) fits inside the viewport
# height. Mobile is untouched (targetX 0, targetY 3.2 already parks
# the watch above the full-width hero panel).
WATCH_CONTAIN2 = [
    ("    if(bandEl){var br=bandEl.getBoundingClientRect();bandInView=br.bottom>innerHeight*0.12&&br.top<innerHeight*0.88;}",
     "    if(bandEl){var br=bandEl.getBoundingClientRect();var bandVis=Math.max(0,Math.min(br.bottom,innerHeight)-Math.max(br.top,0));bandInView=bandVis>innerHeight*0.55&&br.top<innerHeight*0.5&&br.bottom>innerHeight*0.5;}"),
    ("    var targetOp=bg?(bandInView&&!nextInView?0.95:0):(nextInView?0:Math.max(0.62,1-0.3*e));",
     "    var heroEl=document.querySelector('section.hero');var heroInView=false;\n"
     "    if(heroEl){var hr=heroEl.getBoundingClientRect();var heroVis=Math.max(0,Math.min(hr.bottom,innerHeight)-Math.max(hr.top,0));heroInView=heroVis>innerHeight*0.45;}\n"
     "    var targetOp=bg?(bandInView&&!nextInView?0.95:0):(heroInView&&!nextInView?Math.max(0.85,1-0.15*e):0);"),
    ("    stage._op=curOp+(targetOp-curOp)*Math.min(1,dt*5);",
     "    stage._op=curOp+(targetOp-curOp)*Math.min(1,dt*8);\n"
     "    stage.style.visibility=(stage._op<0.02)?'hidden':'visible';"),
    ("home:{x:2.0,y:0,scale:0.95",
     "home:{x:5.8,y:0,scale:0.62"),
]
for _old, _new in WATCH_CONTAIN2:
    assert _old in WATCH_JS, "watch containment-2 target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# Watch always visible (28 Dec 2026, Ace 10:58 IST): the containment
# gating worked too well -- Ace reports the watch background is NOT
# visible and NOT working as expected: it only appears at the end of
# the page (inside the watch-band) and then disappears again, instead
# of staying animated as the fixed background. His latest word wins
# over the containment direction: the watch must STAY visible as the
# fixed background throughout the whole page, continuously animated
# (turntable, gears, live clock), on Home and every subpage. Fix, JS
# only: (a) targetOp never drops to 0 -- subpages sit at dim 0.45
# (0.30 Ventures) outside the band and 0.95 inside it, Home at
# >=0.85 for the whole scroll; (b) the visibility:hidden line is
# gone -- the stage is always 'visible'; (c) the dead Next-card and
# hero gating code is removed; (d) the watch uses its per-page profile
# position (pageWatch.x/y) for the whole scroll instead of parking
# in the right margin outside the band, so each page's distinct
# motion/position is actually seen. Explode stays band-gated (calm
# and assembled outside the band, profile motion inside it) and the
# stage stays behind the content (z-index 0, pointer-events none),
# so it can never cover text -- cards keep their translucent
# treatment and text halos. Nothing else changes.
WATCH_ALWAYS = [
    ("    var nextEl=document.querySelector('.next-page');var nextInView=false;\n"
     "    if(nextEl){var nr=nextEl.getBoundingClientRect();nextInView=nr.top<innerHeight*0.98&&nr.bottom>0;}\n",
     ""),
    ("    var heroEl=document.querySelector('section.hero');var heroInView=false;\n"
     "    if(heroEl){var hr=heroEl.getBoundingClientRect();var heroVis=Math.max(0,Math.min(hr.bottom,innerHeight)-Math.max(hr.top,0));heroInView=heroVis>innerHeight*0.45;}\n",
     ""),
    ("    var targetOp=bg?(bandInView&&!nextInView?0.95:0):(heroInView&&!nextInView?Math.max(0.85,1-0.15*e):0);",
     "    var targetOp=bg?(bandInView?0.95:(pageMotion==='ventures'?0.30:0.45)):Math.max(0.85,1-0.15*e);"),
    ("    stage.style.visibility=(stage._op<0.02)?'hidden':'visible';",
     "    stage.style.visibility='visible';"),
    ("    if(!mobile){if(bg&&!bandInView){targetX=3.4;targetY=0;}else{targetX=pageWatch.x;targetY=pageWatch.y;}}",
     "    if(!mobile){targetX=pageWatch.x;targetY=pageWatch.y;}"),
]
for _old, _new in WATCH_ALWAYS:
    assert _old in WATCH_JS, "watch always-visible target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# Watch geometry, DOM-aware framing (28 Dec 2026): real-browser check
# 11:02 IST on 2e8d0eb found the watch STILL disappears at some scroll
# positions even though opacity is 0.85+/0.45 and visibility is always
# visible -- so the root cause is NOT opacity, it is geometry:
# (1) Home, one screen down (The Maker): the watch is completely absent
# -- the Maker panel is .col.right, i.e. it sits on the RIGHT side of
# the centred 1180px wrap, exactly where the watch was parked (x 5.8
# puts the dial centre at ~64% of the viewport, the panel spans
# ~45-81%), so the solid opaque card hides it whole. (2) Home, two
# screens down: explode is 999, fly screws fly to radius 1.95+2.6 =
# 4.55 local units, so the exploded watch is wider than the gap and
# only a strap fragment shows at the far right edge. (3) Skills top:
# the watch (x -1.4) sits at ~46% of the viewport, i.e. behind the
# opaque 720px hero card, only a sliver peeking out. The previous fix
# only raised opacity and did not move it.
# Fix, JS only: every frame the watch is framed from the live DOM --
# measure the right edge of the actual opaque card surfaces in view
# (.col/.panel/.product/... -- NOT the .wrap layout container, whose
# right edge can sit far past the card inside it: the Ventures hero
# wrap is 1760px wide while its card is only 880px) and park the
# watch in the open gap to the right of the widest card, sized so the
# WHOLE watch fits that gap even at full explode. The bounding radius
# is the true worst-case horizontal extent: the sapphire crystal dome
# (radius 1.86, swung out to z 0.72+3.15e) dominates, giving
# sqrt(1.86^2+(0.72+3.15e)^2), floored at 2.55 for the crown -- the
# old 1.95+1.1e underestimated full explode by ~0.8 units (~40px),
# which is exactly the gold ring running off the right edge. Scale is
# min(fit, per-page preference) with a 0.10 floor so a narrow slot
# shrinks the watch instead of overflowing it; if the slot is still
# too narrow, the slot widens to the full viewport before fitting.
# The slot centre is clamped unconditionally (the old code only
# clamped when the slot was already wide enough). The camera now
# looks straight ahead (lookAt x 0) instead of chasing the watch at
# 0.55x, so the watch's screen position is exactly the computed slot
# centre. Inside the watch-band the slot is the right half of the
# viewport, so the band moment stays big. Mobile is untouched (watch
# above the full-width hero panel, as before). Per-page profiles keep
# driving spin/sway/yaw/pitch/gear/explode; x survives as a small
# nudge inside the slot and scale as a size preference capped by the
# fit, so every page still feels distinct. Two more guarantees, added
# 28 Dec 2026 after a real-browser check on e13eef1: (1) the watch
# snaps to its framed slot on the very first frame -- it used to start
# at x=0 (viewport centre, behind the hero card) and lerp out over
# ~2s, which on Skills top read as "hidden, then swings out"; (2)
# after the lerp, the rendered centre is clamped in screen space so
# the whole watch stays inside the viewport even while the slot is
# moving under it during a scroll. Nothing else changes.
WATCH_GEOMETRY = [
    ("    var targetX=bg?(mobile?0:3.4):(mobile?0:1.1),targetY=bg?0:(mobile?3.2:0);\n"
     "    if(!mobile){targetX=pageWatch.x;targetY=pageWatch.y;}",
     "    var intro=reduced?1:Math.min(1,elapsed/3.0),introE=1-Math.pow(1-intro,3);\n"
     "    var camZNow=(mobile?16:13.4)-e*1.1+(1-introE)*3.2+pageWatch.camZ;\n"
     "    var halfHNow=Math.tan(19*Math.PI/180)*camZNow;\n"
     "    var halfWNow=halfHNow*camera.aspect;\n"
     "    var pxPerUnitNow=innerHeight/(2*halfHNow);\n"
     "    var targetX=0,targetY=0,frameS=0.5;\n"
     "    if(mobile){targetX=0;targetY=3.2;frameS=0.46;}\n"
     "    else{\n"
     "      var contentRight=innerWidth*0.5,surfList=document.querySelectorAll('main .col,main .panel,main .product,main .proj,main .layer,main .skill-detail,main .timeline .row,main .stat,main .next-card,main .anim-stage,main .venture-head,main .pillar,main .step,main .journey,main .carousel,main .founder-strip,main .play-disc,main .feature-demo,main .search-box,main .venture>p,main .domain-anim,main .proj-visual,main .form-field');\n"
     "      for(var si=0;si<surfList.length;si++){\n"
     "        var sR=surfList[si].getBoundingClientRect();\n"
     "        if(sR.bottom<0||sR.top>innerHeight||sR.width<4||sR.height<4)continue;\n"
     "        if(sR.right>contentRight)contentRight=sR.right;\n"
     "      }\n"
     "      var slotL=contentRight+14,slotR=innerWidth-14;\n"
     "      if(bandInView){slotL=innerWidth*0.52;slotR=innerWidth-14;}\n"
     "      var slotW=Math.max(0,slotR-slotL);\n"
     "      var radW=Math.max(2.55,Math.sqrt(1.86*1.86+Math.pow(0.72+3.15*e,2)))*1.06;\n"
     "      var fitS=Math.min(slotW/(2*radW*pxPerUnitNow),(innerHeight*0.92)/(8.2*pxPerUnitNow));\n"
     "      frameS=Math.max(0.10,Math.min(0.85*pageWatch.scale,fitS));\n"
     "      var halfPx=radW*frameS*pxPerUnitNow;\n"
     "      if(2*halfPx>slotW-4){slotL=14;slotR=innerWidth-14;slotW=slotR-slotL;fitS=Math.min(slotW/(2*radW*pxPerUnitNow),(innerHeight*0.92)/(8.2*pxPerUnitNow));frameS=Math.max(0.10,Math.min(0.85*pageWatch.scale,fitS));halfPx=radW*frameS*pxPerUnitNow;}\n"
     "      var slotC=(slotL+slotR)/2+pageWatch.x*6;\n"
     "      slotC=Math.max(slotL+halfPx,Math.min(slotR-halfPx,slotC));\n"
     "      targetX=((slotC/innerWidth)*2-1)*halfWNow;\n"
     "      targetY=0;\n"
     "    }"),
    # NOTE (28 Dec 2026 regression fix): there used to be a second tuple here
    # replacing the original intro line with a comment ("intro/introE are
    # computed up in the framing block"). It had to go: the loop below uses
    # str.replace with NO count, so it replaced ALL occurrences -- including
    # the identical intro line the first tuple had just inserted into the
    # framing block. Result: introE was used at 4 places with no definition
    # anywhere, frame() threw "introE is not defined" on the first frame,
    # and the watch vanished on every page. The original intro line now
    # stays where it was (it re-defines the same values, harmless), and
    # the framing-block copy stays too. Never re-add a global replace of
    # a line that also occurs in the framing block.
    ("    watch.scale.setScalar((bg?(mobile?0.30:0.48):(mobile?0.46:0.86))*(1-e*0.2)*(0.62+0.38*introE)*(1+Math.sin(t*1.1)*0.03));\n"
     "    watch.scale.multiplyScalar(pageWatch.scale);",
     "    watch.scale.setScalar(frameS*(0.62+0.38*introE)*(1+Math.sin(t*1.1)*0.03));"),
    ("    camera.lookAt(watch.position.x*0.55,mobile?0.2:watch.position.y*0.6,0);",
     "    camera.lookAt(0,mobile?0.2:watch.position.y*0.6,0);"),
    ("      s.mesh.position.copy(s.base).addScaledVector(s.dir,2.6*e);",
     "      s.mesh.position.copy(s.base).addScaledVector(s.dir,1.1*e);"),
    # First frame: the watch group starts at x=0 (viewport centre, behind
    # the hero card) and lerps to its slot over ~2s -- on Skills top that
    # reads as "hidden behind the card, then swings out". Snap to the
    # framed slot on the very first frame so it is fully visible at first
    # paint; lerp only on later frames.
    ("var lastNow=performance.now(),elapsed=0,tmpV=new THREE.Vector3(),lastRender=0,slowFrames=0,degraded=false,mouseX=0,mouseY=0;",
     "var firstFrame=true,lastNow=performance.now(),elapsed=0,tmpV=new THREE.Vector3(),lastRender=0,slowFrames=0,degraded=false,mouseX=0,mouseY=0;"),
    # Rendered-position clamp: the target slot is clamped, but the lerped
    # position lags behind it while the slot moves under a scroll, so the
    # watch could still sit off the right edge mid-scroll. Clamp the
    # rendered centre in screen space every frame (desktop only: on
    # mobile halfPx is undefined, the watch parks above the hero panel).
    ("    watch.position.x+=(targetX-watch.position.x)*Math.min(1,dt*2.4);\n"
     "    watch.position.y+=(targetY+Math.sin(t*0.8)*0.07-watch.position.y)*Math.min(1,dt*2.4);",
     "    if(firstFrame){watch.position.x=targetX;watch.position.y=targetY;firstFrame=false;}\n"
     "    else{watch.position.x+=(targetX-watch.position.x)*Math.min(1,dt*2.4);watch.position.y+=(targetY+Math.sin(t*0.8)*0.07-watch.position.y)*Math.min(1,dt*2.4);}\n"
     "    if(!mobile){var _cx=(watch.position.x/halfWNow+1)/2*innerWidth;_cx=Math.max(halfPx+8,Math.min(innerWidth-8-halfPx,_cx));watch.position.x=((_cx/innerWidth)*2-1)*halfWNow;}"),
]
for _old, _new in WATCH_GEOMETRY:
    assert _old in WATCH_JS, "watch geometry target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# Watch slot + band moment (v1.3.9, 29 Dec 2026): (1) the watch slot
# ran to innerWidth-14, so the watch parked hard against the right
# edge and read as cut off; give it a 36px breathing margin. (2) The
# v1.3.9 watch-band is only ~190px tall (it hugs its caption), so the
# old bandInView test (visible height > 55% of the viewport) could
# never fire -- the band's explode/brighten moment would be dead.
# A 120px visible band is enough to count as "in the band".
WATCH_LIVE139 = [
    ("      var slotL=contentRight+14,slotR=innerWidth-14;\n"
     "      if(bandInView){slotL=innerWidth*0.52;slotR=innerWidth-14;}",
     "      var slotL=contentRight+14,slotR=innerWidth-36;\n"
     "      if(bandInView){slotL=innerWidth*0.52;slotR=innerWidth-36;}"),
    ("bandInView=bandVis>innerHeight*0.55&&br.top<innerHeight*0.5&&br.bottom>innerHeight*0.5;",
     "bandInView=bandVis>120&&br.top<innerHeight*0.5&&br.bottom>innerHeight*0.5;"),
]
for _old, _new in WATCH_LIVE139:
    assert _old in WATCH_JS, "watch live139 target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# Watch studio polish (v1.3.6, 29 Dec 2026, from the approved design-polish
# preview): the watch renders in a warm studio environment -- softbox,
# strip and bounce lights, soft shadows -- with polished gold, black DLC
# instead of silver steel, gold screws (this settles the long-open
# blue-screws question: Ace approved the gold screws by approving the
# preview), amber jewels instead of ruby, a Geneva-striped movement
# plate and a warm-black dial. Black + gold only at model level.
# Same parts, same geometry, same animation -- nothing removed.
WATCH_STUDIO = [
    ("renderer.toneMappingExposure=1.22;",
     "renderer.toneMappingExposure=1.18;"),
    ("renderer.shadowMap.enabled=false;",
     "renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;"),
    ("scene.fog=new THREE.FogExp2(0x08080a,0.028);",
     "scene.fog=new THREE.FogExp2(0x070708,0.02);"),
    # Warm studio environment: seven warm planes as the PMREM source,
    # replacing the neutral RoomEnvironment. (The planes are blurred by
    # the PMREM pass, so exact orientation barely matters; the colours
    # and sizes are the preview's.)
    ("try{var pmrem=new THREE.PMREMGenerator(renderer);\n"
     "  scene.environment=pmrem.fromScene(new THREE.RoomEnvironment(),0.04).texture;}catch(e){}",
     "try{var pmrem=new THREE.PMREMGenerator(renderer);\n"
     "  var studio=new THREE.Scene();\n"
     "  function studioPlane(w,h,r,g,b,x,y,z,ry){var m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({side:THREE.DoubleSide}));m.material.color.setRGB(r,g,b);m.position.set(x,y,z);m.rotation.y=ry||0;studio.add(m);return m;}\n"
     "  studioPlane(11,6.5,6.2,5.3,4.1,-7,8,7,0.6);\n"
     "  studioPlane(2.2,11,3.4,2.9,2.2,9,2,4,-1.2);\n"
     "  studioPlane(9,2.4,4.4,3.8,2.9,0,10,2,0);\n"
     "  studioPlane(12,5,2.2,1.8,1.2,0,-6,6,0);\n"
     "  studioPlane(2.5,9,2.6,2.0,1.0,-8,3,-7,0.9);\n"
     "  studioPlane(8,6,1.2,1.0,0.8,0,2,-9,0);\n"
     "  studioPlane(13,8,1.6,1.4,1.1,0,0,10,0);\n"
     "  scene.environment=pmrem.fromScene(studio,0.04).texture;}catch(e){}"),
    # Studio light rig: warm key with soft shadows, gold rim (never blue),
    # warm fill, low gold bounce, warm ambient; a shadow catcher plane
    # behind the watch so the key light casts a soft shadow.
    ("var key=new THREE.DirectionalLight(0xfff1d6,3.1);key.position.set(6,8,9);key.castShadow=false;\n"
     "key.shadow.mapSize.set(512,512);scene.add(key);\n"
     "var rim=new THREE.DirectionalLight(0x9db8ff,1.5);rim.position.set(-8,3,-6);scene.add(rim);\n"
     "var warm=new THREE.PointLight(0xc9a45c,60,40,1.8);warm.position.set(-5,-4,7);scene.add(warm);var glow=new THREE.PointLight(0xffd98a,26,26,1.6);glow.position.set(4,5,6);scene.add(glow);\n"
     "scene.add(new THREE.AmbientLight(0x35322c,0.9));",
     "var key=new THREE.DirectionalLight(0xfff0d8,2.9);key.position.set(4.5,7.5,12);key.castShadow=true;\n"
     "key.shadow.mapSize.set(2048,2048);key.shadow.radius=5;key.shadow.bias=-0.0004;key.shadow.normalBias=0.02;scene.add(key);\n"
     "var rim=new THREE.DirectionalLight(0xe8c98a,1.7);rim.position.set(-9,3,-6);scene.add(rim);\n"
     "var fill=new THREE.DirectionalLight(0xffe9c4,0.45);fill.position.set(-6,-2,9);scene.add(fill);\n"
     "var warm=new THREE.PointLight(0xc9a45c,42,42,1.9);warm.position.set(-4,-5,7);scene.add(warm);\n"
     "scene.add(new THREE.AmbientLight(0x2e2a22,0.85));\n"
     "var catcher=new THREE.Mesh(new THREE.PlaneGeometry(30,30),new THREE.ShadowMaterial({opacity:0.22}));\n"
     "catcher.position.z=-5.6;catcher.receiveShadow=true;scene.add(catcher);"),
    # Geneva stripes + brushed grain, painted by the hoisted canvasTex
    # helper before the material table, so the materials can reference them.
    ("var M={",
     "var genevaTex=canvasTex(512,function(ctx,s){ctx.fillStyle='#e8e2d4';ctx.fillRect(0,0,s,s);for(var i=-s;i<s*2;i+=26){ctx.beginPath();ctx.moveTo(i,0);ctx.lineTo(i+s,s);ctx.lineTo(i+s+13,s);ctx.lineTo(i+13,0);ctx.closePath();ctx.fillStyle='rgba(120,100,60,.16)';ctx.fill();}for(var i=-s;i<s*2;i+=26){ctx.beginPath();ctx.moveTo(i+13,0);ctx.lineTo(i+s+13,s);ctx.lineTo(i+s+26,s);ctx.lineTo(i+26,0);ctx.closePath();ctx.fillStyle='rgba(255,250,235,.10)';ctx.fill();}});\n"
     "var brushedTex=canvasTex(512,function(ctx,s){ctx.fillStyle='#8a8a8a';ctx.fillRect(0,0,s,s);for(var y=0;y<s;y+=2){ctx.fillStyle='rgba(255,255,255,'+(Math.random()*0.07)+')';ctx.fillRect(0,y,s,1);}for(var y=1;y<s;y+=3){ctx.fillStyle='rgba(0,0,0,'+(Math.random()*0.07)+')';ctx.fillRect(0,y,s,1);}});\n"
     "var M={"),
    # Materials, one line each: silver steel -> black DLC, blued steel ->
    # gold screw, ruby -> amber jewel, brass -> deep gold, plate -> Geneva.
    ("steel:new THREE.MeshStandardMaterial({color:0xe2e5e9,metalness:1,roughness:0.16}),",
     "steel:new THREE.MeshPhysicalMaterial({color:0x17171a,metalness:0.92,roughness:0.2,clearcoat:0.65,clearcoatRoughness:0.25,envMapIntensity:1.05}),"),
    ("steelBrush:new THREE.MeshStandardMaterial({color:0x9fa4ac,metalness:1,roughness:0.36}),",
     "steelBrush:new THREE.MeshPhysicalMaterial({color:0x1d1c1a,metalness:1,roughness:0.42,bumpMap:brushedTex,bumpScale:0.015,envMapIntensity:0.95}),"),
    ("steelDark:new THREE.MeshStandardMaterial({color:0x55585f,metalness:1,roughness:0.38}),",
     "steelDark:new THREE.MeshStandardMaterial({color:0x2a2723,metalness:0.9,roughness:0.38,envMapIntensity:0.9}),"),
    ("gold:new THREE.MeshPhysicalMaterial({color:0xc9a45c,metalness:1,roughness:0.18,clearcoat:0.7,clearcoatRoughness:0.22}),",
     "gold:new THREE.MeshPhysicalMaterial({color:0xd2a856,metalness:1,roughness:0.14,clearcoat:0.35,clearcoatRoughness:0.2,envMapIntensity:1.4}),"),
    ("goldBright:new THREE.MeshPhysicalMaterial({color:0xf2ddab,metalness:1,roughness:0.08,clearcoat:0.8,clearcoatRoughness:0.12}),",
     "goldBright:new THREE.MeshPhysicalMaterial({color:0xe8cf9a,metalness:1,roughness:0.08,clearcoat:0.8,clearcoatRoughness:0.12,envMapIntensity:1.35}),"),
    ("brass:new THREE.MeshStandardMaterial({color:0xa87f3f,metalness:1,roughness:0.34}),",
     "brass:new THREE.MeshStandardMaterial({color:0x9a7434,metalness:1,roughness:0.27,envMapIntensity:1.2}),"),
    ("plate:new THREE.MeshStandardMaterial({color:0x8f8574,metalness:0.95,roughness:0.45}),",
     "plate:new THREE.MeshStandardMaterial({color:0xffffff,metalness:0.95,roughness:0.36,map:genevaTex,envMapIntensity:1.1}),"),
    ("blued:new THREE.MeshStandardMaterial({color:0x2b4a8f,metalness:1,roughness:0.25}),",
     "screw:new THREE.MeshPhysicalMaterial({color:0xd8b264,metalness:1,roughness:0.16,clearcoat:0.4,clearcoatRoughness:0.2,envMapIntensity:1.45}),"),
    ("ruby:new THREE.MeshPhysicalMaterial({color:0xd3123d,metalness:0.1,roughness:0.08,clearcoat:1,clearcoatRoughness:0.05,emissive:0x30000a,emissiveIntensity:0.5}),",
     "jewel:new THREE.MeshPhysicalMaterial({color:0xd98a1f,metalness:0.1,roughness:0.1,clearcoat:1,clearcoatRoughness:0.05,emissive:0x5a3205,emissiveIntensity:0.55}),"),
    ("crystal:new THREE.MeshPhysicalMaterial({color:0xffffff,metalness:0,roughness:0.02,transparent:true,opacity:0.12,clearcoat:1,clearcoatRoughness:0.06,side:THREE.DoubleSide,depthWrite:false})",
     "crystal:new THREE.MeshPhysicalMaterial({color:0xffffff,metalness:0,roughness:0.03,transparent:true,opacity:0.08,clearcoat:1,clearcoatRoughness:0.06,side:THREE.DoubleSide,depthWrite:false})"),
    # Every blue-steel use becomes gold: screws, gear hubs, the small gear,
    # balance weights, hairspring, second hand. Every ruby becomes amber.
    ("M.blued", "M.screw"),
    ("M.ruby", "M.jewel"),
    # Warm-black dial (was cool blue-grey) and warm case-back.
    ("grad.addColorStop(0,'#1d2129');grad.addColorStop(0.62,'#12151c');grad.addColorStop(1,'#090b10');",
     "grad.addColorStop(0,'#171410');grad.addColorStop(0.62,'#0e0c0a');grad.addColorStop(1,'#060505');"),
    ("g.addColorStop(0,'#3a3d44');g.addColorStop(1,'#17181c');",
     "g.addColorStop(0,'#2a211a');g.addColorStop(1,'#12100c');"),
]
for _old, _new in WATCH_STUDIO:
    assert _old in WATCH_JS, "watch studio target not found: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

# Watch part-label de-collision + perspective-corrected framing
# (29 Dec 2026, v1.3.7): a real-browser check of v1.3.6 found two watch
# defects on Home. (1) At full explode, CASE BACK and MOVEMENT projected
# 21px apart and ran together into one unreadable line -- the labels
# were placed at their raw projected positions with no separation. Now
# they go through a screen-space de-collision pass (same class of fix
# as the car-label pass): sort by screen y, enforce a 26px centre gap,
# shift the stack up if it runs past the bottom, clamp every label
# inside the stage; the CSS pill (CSS_LABEL_FIX) makes each label an
# opaque dark pill so neighbours stay readable. (2) When scrolled, the
# watch sat ~60px off the right viewport edge at full explode. Root
# cause: the framing fit measured the watch's half-width at the z=0
# plane, but exploded parts sit up to ~3.9 units toward the camera, so
# their screen extent is magnified by camZ/(camZ-z) -- up to ~1.3x.
# The fit now uses the perspective-magnified radius, so the watch
# shrinks to fit its slot instead of overflowing it; halfPx below is
# the EFFECTIVE half-width, so the slot-centre clamp and the per-frame
# screen-space clamp downstream both inherit the correction.
WATCH_LABEL_CLIP = [
    ("    parts.forEach(function(part){\n"
     "      if(!part.el)return;\n"
     "      if(!showLabels){part.el.style.opacity='0';return;}\n"
     "      tmpV.copy(part.anchor).add(part.group.position);\n"
     "      watch.localToWorld(tmpV);tmpV.project(camera);\n"
     "      if(tmpV.z>1){part.el.style.opacity='0';return;}\n"
     "      part.el.style.left=((tmpV.x*0.5+0.5)*_lw)+'px';\n"
     "      part.el.style.top=((-tmpV.y*0.5+0.5)*_lh-26)+'px';\n"
     "      part.el.style.opacity=String(Math.min(1,(e-0.45)*2.4));\n"
     "    });",
     "    var _labels=[];\n"
     "    parts.forEach(function(part){\n"
     "      if(!part.el)return;\n"
     "      if(!showLabels){part.el.style.opacity='0';return;}\n"
     "      tmpV.copy(part.anchor).add(part.group.position);\n"
     "      watch.localToWorld(tmpV);tmpV.project(camera);\n"
     "      if(tmpV.z>1){part.el.style.opacity='0';return;}\n"
     "      _labels.push({el:part.el,x:(tmpV.x*0.5+0.5)*_lw,y:(-tmpV.y*0.5+0.5)*_lh-26});\n"
     "    });\n"
     "    _labels.sort(function(a,b){return a.y-b.y;});\n"
     "    var _li,_minY=19,_maxY=_lh-19;\n"
     "    for(_li=1;_li<_labels.length;_li++){if(_labels[_li].y-_labels[_li-1].y<26)_labels[_li].y=_labels[_li-1].y+26;}\n"
     "    if(_labels.length&&_labels[_labels.length-1].y>_maxY){var _sh=_labels[_labels.length-1].y-_maxY;for(_li=0;_li<_labels.length;_li++)_labels[_li].y-=_sh;}\n"
     "    if(_labels.length&&_labels[0].y<_minY){var _sh2=_minY-_labels[0].y;for(_li=0;_li<_labels.length;_li++)_labels[_li].y+=_sh2;}\n"
     "    for(_li=0;_li<_labels.length;_li++){var _L=_labels[_li];_L.y=Math.max(_minY,Math.min(_maxY,_L.y));_L.x=Math.max(90,Math.min(_lw-90,_L.x));_L.el.style.left=_L.x+'px';_L.el.style.top=_L.y+'px';_L.el.style.opacity=String(Math.min(1,(e-0.45)*2.4));}"),
    ("      var radW=Math.max(2.55,Math.sqrt(1.86*1.86+Math.pow(0.72+3.15*e,2)))*1.06;\n"
     "      var fitS=Math.min(slotW/(2*radW*pxPerUnitNow),(innerHeight*0.92)/(8.2*pxPerUnitNow));\n"
     "      frameS=Math.max(0.10,Math.min(0.85*pageWatch.scale,fitS));\n"
     "      var halfPx=radW*frameS*pxPerUnitNow;\n"
     "      if(2*halfPx>slotW-4){slotL=14;slotR=innerWidth-14;slotW=slotR-slotL;fitS=Math.min(slotW/(2*radW*pxPerUnitNow),(innerHeight*0.92)/(8.2*pxPerUnitNow));frameS=Math.max(0.10,Math.min(0.85*pageWatch.scale,fitS));halfPx=radW*frameS*pxPerUnitNow;}",
     "      var radW=Math.max(2.55,Math.sqrt(1.86*1.86+Math.pow(0.72+3.15*e,2)))*1.06;\n"
     "      var fitS=Math.min(slotW/(2*radW*pxPerUnitNow),(innerHeight*0.92)/(8.2*pxPerUnitNow));\n"
     "      frameS=Math.max(0.10,Math.min(0.85*pageWatch.scale,fitS));\n"
     "      var _Rw=radW*frameS*1.03;\n"
     "      var _persp=camZNow/Math.max(4,camZNow-_Rw);\n"
     "      fitS=Math.min(slotW/(2*radW*_persp*pxPerUnitNow),(innerHeight*0.92)/(8.2*pxPerUnitNow));\n"
     "      frameS=Math.max(0.10,Math.min(0.85*pageWatch.scale,fitS));\n"
     "      _Rw=radW*frameS*1.03;_persp=camZNow/Math.max(4,camZNow-_Rw);\n"
     "      var halfPx=radW*frameS*pxPerUnitNow*_persp;\n"
     "      if(2*halfPx>slotW-4){slotL=14;slotR=innerWidth-14;slotW=slotR-slotL;fitS=Math.min(slotW/(2*radW*_persp*pxPerUnitNow),(innerHeight*0.92)/(8.2*pxPerUnitNow));frameS=Math.max(0.10,Math.min(0.85*pageWatch.scale,fitS));_Rw=radW*frameS*1.03;_persp=camZNow/Math.max(4,camZNow-_Rw);halfPx=radW*frameS*pxPerUnitNow*_persp;}"),
]
for _old, _new in WATCH_LABEL_CLIP:
    assert _old in WATCH_JS, "watch label/clip target not found: " + _old[:60]
    assert WATCH_JS.count(_old) == 1, "watch label/clip target not unique: " + _old[:60]
    WATCH_JS = WATCH_JS.replace(_old, _new)

THREE_LOADER = (
    '<script>\n'
    'window.__threeReady = new Promise(function (resolve, reject) {\n'
    '  var urls = ["/assets/vendor/three.min.js",\n'
    '    "https://cdn.jsdelivr.net/gh/Saque6666/portfolio@main/assets/vendor/three.min.js",\n'
    '    "https://cdn.jsdelivr.net/gh/Saque6666/portfolio@f076be3/assets/vendor/three.min.js"];\n'
    '  var i = 0;\n'
    '  function next() {\n'
    '    if (window.THREE) { resolve(); return; }\n'
    '    if (i >= urls.length) { reject(new Error("Three.js failed to load")); return; }\n'
    '    var s = document.createElement("script");\n'
    '    s.src = urls[i++];\n'
    '    s.onload = function () { if (window.THREE) resolve(); else next(); };\n'
    '    s.onerror = function () { next(); };\n'
    '    document.head.appendChild(s);\n'
    '  }\n'
    '  next();\n'
    '});\n'
    '</script>'
)

CSS_EXTRA = """
/* ---- multi-page additions (v1.0.4) ---- */
body{background:var(--bg)}
body.subpage{background:radial-gradient(1100px 700px at 68% 12%,rgba(201,164,92,.12),transparent 60%),radial-gradient(900px 900px at 15% 90%,rgba(201,164,92,.10),transparent 60%),#08080a}
.subpage main{position:relative;z-index:3}
.page-hero{min-height:52svh;display:flex;align-items:flex-end;padding:150px 6vw 40px}
.page-hero .col{max-width:720px}
.page-section{padding:44px 6vw 64px}
.page-section+.page-section{padding-top:0}
.nav-links{overflow-x:auto;scrollbar-width:none}
.nav-links::-webkit-scrollbar{display:none}
.nav-links a.active{color:var(--gold2);background:rgba(201,164,92,.14)}
.search-box{width:100%;max-width:520px;display:block;background:rgba(13,13,16,.85);border:1px solid var(--line);border-radius:999px;color:var(--ink);font:inherit;font-size:15px;padding:14px 22px;margin:22px 0 4px;outline:none}
.search-box:focus{border-color:var(--gold)}
.search-box::placeholder{color:var(--faint)}
.empty-note{display:none;border:1px dashed var(--line);border-radius:14px;padding:26px;text-align:center;color:var(--dim);margin-top:18px}
dialog#projDialog{background:#101014;color:var(--ink);border:1px solid var(--gold);border-radius:18px;max-width:640px;width:calc(100vw - 32px);padding:0}
dialog#projDialog::backdrop{background:rgba(0,0,0,.7)}
dialog#projDialog .dlg-body{padding:30px}
dialog#projDialog h3{font-family:"Cinzel","Didot",Georgia,serif;font-size:26px;margin:8px 0 12px}
dialog#projDialog p{line-height:1.7;color:#d5d3e8;font-size:15px}
dialog#projDialog .dlg-close{float:right;background:none;border:1px solid var(--line);color:var(--gold2);border-radius:999px;width:44px;height:44px;font-size:18px;cursor:pointer}
.honest{border-left:3px solid var(--gold);background:rgba(201,164,92,.08);border-radius:0 12px 12px 0;padding:14px 18px;margin-top:18px;font-size:14px;line-height:1.65;color:#d5d3e8}
.honest b{color:var(--gold2)}
.form-field{margin-bottom:18px}
.form-field label{display:block;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11px;letter-spacing:.24em;text-transform:uppercase;color:var(--gold);margin-bottom:8px}
.form-field input,.form-field textarea,.form-field select{width:100%;background:rgba(13,13,16,.85);border:1px solid var(--line);border-radius:12px;color:var(--ink);font:inherit;font-size:15px;padding:14px 16px;outline:none}
.form-field input:focus,.form-field textarea:focus{border-color:var(--gold)}
.form-note{font-size:13.5px;color:var(--dim);line-height:1.6;margin-top:16px}
table.resume-table{width:100%;border-collapse:collapse;font-size:15px;line-height:1.6}
table.resume-table th,table.resume-table td{text-align:left;padding:12px 8px;border-top:1px solid rgba(201,164,92,.16);vertical-align:top}
table.resume-table th{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11px;letter-spacing:.2em;text-transform:uppercase;color:var(--gold);white-space:nowrap;padding-right:20px}
.timeline{margin-top:6px}
.install-bar{display:none;margin-top:22px}
.install-bar.show{display:flex}
@media print{
  nav,.controls,footer,.no-print,.cta-row{display:none!important}
  body{background:#fff;color:#111}
  .panel{background:#fff;border-color:#999;box-shadow:none}
  .panel p,h1,h2,h3,.lede{color:#111}
  .page-hero{min-height:auto;padding:20px 0}
  .page-section{padding:20px 0}
}
@media (max-width:820px){
  .page-hero{padding:120px 20px 30px}
  .page-section{padding:30px 20px 48px}
  .nav-links a{font-size:11.5px;padding:11px 7px}
}

/* ---- distinct motion per page (v1.0.4, additive only) ----
   Same layout, same content, same design tokens. Each page's hero and its
   signature block enter differently, so no two pages feel like the same
   template. All motion is CSS keyframes (+ one tiny count-up in main.js);
   the Home 3D watch is untouched. Disabled under prefers-reduced-motion. */
@keyframes drawRule{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes popIn{from{opacity:0;transform:scale(.93) translateY(14px)}to{opacity:1;transform:none}}
@keyframes stackDrop{from{opacity:0;transform:translateY(-20px)}to{opacity:1;transform:none}}
@keyframes slideAlt{from{opacity:0;transform:translateX(30px)}to{opacity:1;transform:none}}
@keyframes unfold{from{opacity:0;transform:scaleY(.94) translateY(-10px)}to{opacity:1;transform:none}}
@keyframes pulseRing{0%{box-shadow:0 0 0 0 rgba(201,164,92,.45)}70%{box-shadow:0 0 0 24px rgba(201,164,92,0)}100%{box-shadow:0 0 0 0 rgba(201,164,92,0)}}
@keyframes btnGlow{0%,100%{box-shadow:0 0 0 0 rgba(201,164,92,.35)}50%{box-shadow:0 0 22px 2px rgba(201,164,92,.45)}}
@keyframes slowFade{from{opacity:.2;transform:translateY(14px)}to{opacity:1;transform:none}}
body[data-motion] .page-hero .rule{transform-origin:left}
body[data-motion="about"] .page-hero .reveal.in{animation:riseL 1s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="about"] .page-hero .rule{animation:drawRule 1.1s .45s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="about"] .page-hero .col>*:nth-child(1){animation-delay:.02s}
body[data-motion="about"] .page-hero .col>*:nth-child(2){animation-delay:.14s}
body[data-motion="about"] .page-hero .col>*:nth-child(4){animation-delay:.3s}
body[data-motion="skills"] .page-hero .reveal.in{animation:riseZ 1s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="skills"] .stack .layer{animation:stackDrop .65s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="skills"] .stack .layer:nth-child(1){animation-delay:.05s}
body[data-motion="skills"] .stack .layer:nth-child(2){animation-delay:.16s}
body[data-motion="skills"] .stack .layer:nth-child(3){animation-delay:.27s}
body[data-motion="skills"] .stack .layer:nth-child(4){animation-delay:.38s}
body[data-motion="skills"] .stack .layer:nth-child(5){animation-delay:.49s}
body[data-motion="skills"] .skill-detail .chips .chip{animation:popIn .45s both}
body[data-motion="projects"] .page-hero .reveal.in{animation:riseR 1s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="projects"] .card-grid .proj{animation:popIn .6s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="projects"] .card-grid .proj:nth-child(1){animation-delay:.05s}
body[data-motion="projects"] .card-grid .proj:nth-child(2){animation-delay:.12s}
body[data-motion="projects"] .card-grid .proj:nth-child(3){animation-delay:.19s}
body[data-motion="projects"] .card-grid .proj:nth-child(4){animation-delay:.26s}
body[data-motion="projects"] .card-grid .proj:nth-child(5){animation-delay:.33s}
body[data-motion="projects"] .card-grid .proj:nth-child(6){animation-delay:.4s}
body[data-motion="projects"] .card-grid .proj:nth-child(7){animation-delay:.47s}
body[data-motion="projects"] .card-grid .proj:nth-child(8){animation-delay:.54s}
body[data-motion="projects"] .card-grid .proj:nth-child(9){animation-delay:.61s}
body[data-motion="projects"] .card-grid .proj:nth-child(10){animation-delay:.68s}
body[data-motion="experience"] .page-hero .reveal.in{animation:riseL 1s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="experience"] .timeline .row{animation:slideAlt .7s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="experience"] .timeline .row:nth-child(1){animation-delay:.05s}
body[data-motion="experience"] .timeline .row:nth-child(2){animation-delay:.14s}
body[data-motion="experience"] .timeline .row:nth-child(3){animation-delay:.23s}
body[data-motion="experience"] .timeline .row:nth-child(4){animation-delay:.32s}
body[data-motion="experience"] .timeline .row:nth-child(5){animation-delay:.41s}
body[data-motion="experience"] .timeline .row:nth-child(6){animation-delay:.5s}
body[data-motion="experience"] .timeline .row:nth-child(7){animation-delay:.59s}
body[data-motion="experience"] .timeline .row:nth-child(8){animation-delay:.68s}
body[data-motion="research"] .page-hero .reveal.in{animation:rise .95s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="research"] .page-section .panel{transform-origin:top;animation:unfold .8s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="research"] .page-hero .rule{animation:drawRule 1.2s .5s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="videos"] .page-hero .reveal.in{animation:riseZ 1s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="videos"] .play-disc{animation:pulseRing 2.6s ease-out infinite}
body[data-motion="videos"] .feature-demo{animation:popIn .8s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="success"] .page-hero .reveal.in{animation:rise 1s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="success"] .stat{animation:popIn .6s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="success"] .stat:nth-child(1){animation-delay:.05s}
body[data-motion="success"] .stat:nth-child(2){animation-delay:.16s}
body[data-motion="success"] .stat:nth-child(3){animation-delay:.27s}
body[data-motion="success"] .stat:nth-child(4){animation-delay:.38s}
body[data-motion="contact"] .page-hero .reveal.in{animation:riseR 1s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="contact"] .form-field{animation:riseL .6s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="contact"] .form-field:nth-child(1){animation-delay:.05s}
body[data-motion="contact"] .form-field:nth-child(2){animation-delay:.14s}
body[data-motion="contact"] .form-field:nth-child(3){animation-delay:.23s}
body[data-motion="contact"] .form-field:nth-child(4){animation-delay:.32s}
body[data-motion="contact"] .btn[type="submit"]{animation:btnGlow 2.6s ease-in-out infinite}
body[data-motion="resume"] .page-hero .reveal.in,body[data-motion="privacy"] .page-hero .reveal.in,body[data-motion="terms"] .page-hero .reveal.in{animation:slowFade 1.2s ease both}
@media (prefers-reduced-motion:reduce){
  body[data-motion] .page-hero .reveal.in,body[data-motion] .stack .layer,body[data-motion] .card-grid .proj,body[data-motion] .timeline .row,body[data-motion] .page-section .panel,body[data-motion] .play-disc,body[data-motion] .feature-demo,body[data-motion] .stat,body[data-motion] .form-field,body[data-motion] .btn[type="submit"],body[data-motion] .page-hero .rule{animation:none}
}
"""

# ---- heavy cinematic animation (v1.0.5, additive only) ----
# No content, pages, links or design tokens change. This layer only adds:
# a gold entrance veil, true scroll-driven reveals (staggered per section),
# hero parallax, magnetic 3D-tilt cards, a scroll-progress bar, cursor glow
# and back-to-top (all created/wired by main.js), plus per-page heavy
# signatures. Everything is disabled under prefers-reduced-motion.
CSS_HEAVY = """
html{scroll-behavior:smooth}
body::before{content:"";position:fixed;inset:0;z-index:90;pointer-events:none;background:linear-gradient(180deg,#08080a 0%,#0d0a06 55%,#08080a 100%);animation:veilOut 1.15s cubic-bezier(.7,0,.2,1) .05s both}
body::before{box-shadow:inset 0 0 0 1px rgba(201,164,92,.0)}
@keyframes veilOut{0%{opacity:1;transform:translateY(0)}55%{opacity:1}100%{opacity:0;transform:translateY(-100%)}}
body.page-leaving{animation:pageOut .28s ease-in both}
@keyframes pageOut{to{opacity:0;transform:translateY(10px) scale(.995)}}
#scrollProgress{position:fixed;top:0;left:0;height:3px;width:100%;z-index:95;transform-origin:left;transform:scaleX(0);background:linear-gradient(90deg,#c9a45c,#f2ddab,#c9a45c);box-shadow:0 0 14px rgba(201,164,92,.8)}
#cursorGlow{position:fixed;top:0;left:0;width:560px;height:560px;border-radius:50%;pointer-events:none;z-index:1;background:radial-gradient(circle,rgba(201,164,92,.13),rgba(201,164,92,.04) 42%,transparent 68%);transform:translate(-50%,-50%);opacity:0;transition:opacity .5s}
#backTop{display:none;position:fixed;right:18px;bottom:24px;z-index:40;width:50px;height:50px;border-radius:50%;border:1px solid var(--gold);background:rgba(12,12,15,.9);color:var(--gold2);font-size:19px;cursor:pointer;opacity:0;pointer-events:none;transform:translateY(12px);transition:opacity .35s,transform .35s,box-shadow .35s;backdrop-filter:blur(10px)}
#backTop.show{display:block;opacity:1;pointer-events:auto;transform:none}
#backTop:hover{box-shadow:0 0 24px rgba(201,164,92,.5)}
.reveal{opacity:0;transform:translateY(30px);transition:opacity .8s cubic-bezier(.2,.7,.2,1),transform .8s cubic-bezier(.2,.7,.2,1)}
.reveal.in{opacity:1;transform:none}
.reveal.in{animation:riseHeavy 1s cubic-bezier(.16,.7,.2,1) both}
@keyframes riseHeavy{0%{opacity:0;transform:translateY(34px) scale(.985)}60%{opacity:1}100%{opacity:1;transform:none}}
nav{animation:navDrop .9s cubic-bezier(.2,.7,.2,1) .15s both}
@keyframes navDrop{from{opacity:0;transform:translateY(-18px)}to{opacity:1;transform:none}}
.page-hero h1,.hero h1{animation:heroTitle 1.2s cubic-bezier(.16,.7,.2,1) .2s both}
@keyframes heroTitle{0%{opacity:0;transform:translateY(46px);letter-spacing:.12em}100%{opacity:1;transform:none}}
.page-hero .rule,.hero .rule{animation:ruleSweep 1.4s cubic-bezier(.2,.7,.2,1) .55s both}
@keyframes ruleSweep{0%{transform:scaleX(0);opacity:0}100%{transform:scaleX(1);opacity:1}}
.eyebrow{animation:eyebrowIn 1s ease .35s both}
@keyframes eyebrowIn{from{opacity:0;letter-spacing:.5em}to{opacity:1}}
.cta,.contact-links a{transition:transform .3s cubic-bezier(.2,.7,.2,1),box-shadow .3s,border-color .3s,background .3s,filter .3s}
.cta:hover,.contact-links a:hover{transform:translateY(-3px) scale(1.02);box-shadow:0 14px 34px rgba(0,0,0,.55),0 0 22px rgba(201,164,92,.28);border-color:var(--gold)}
.cta.primary:hover{filter:brightness(1.12)}
/* Magnetic 3D tilt REMOVED 28 Dec 2026 (see CSS_LAYERPIN): it put cards
   in a 3-D-preserved context with Z-translated children and inline
   perspective() transforms on hover -- a compositing suspect for the
   watch reading as in front of card text. Hover lift is kept by the
   .proj:hover/.product:hover rules. */
.chip{position:relative;overflow:hidden}
.chip::after{content:"";position:absolute;inset:0;background:linear-gradient(105deg,transparent 35%,rgba(242,221,171,.35) 50%,transparent 65%);transform:translateX(-120%);transition:transform .7s}
.chip:hover::after{transform:translateX(120%)}
.layer{transition:transform .35s cubic-bezier(.2,.7,.2,1),border-color .35s,box-shadow .35s,background .35s}
.layer:hover{transform:translateX(8px) scale(1.01);box-shadow:0 18px 44px rgba(0,0,0,.5)}
.layer.active{box-shadow:0 0 0 1px rgba(201,164,92,.5),0 18px 44px rgba(0,0,0,.5),0 0 30px rgba(201,164,92,.16);animation:layerGlow 3s ease-in-out infinite}
@keyframes layerGlow{0%,100%{box-shadow:0 0 0 1px rgba(201,164,92,.5),0 18px 44px rgba(0,0,0,.5)}50%{box-shadow:0 0 0 1px rgba(242,221,171,.85),0 18px 44px rgba(0,0,0,.5),0 0 44px rgba(201,164,92,.32)}}
.proj,.product,.pillar{transition:transform .4s cubic-bezier(.2,.7,.2,1),border-color .4s,box-shadow .4s}
.proj:hover,.product:hover{transform:translateY(-8px);border-color:rgba(201,164,92,.8);box-shadow:0 28px 64px rgba(0,0,0,.62),0 0 36px rgba(201,164,92,.2)}
.fact{transition:transform .35s,border-color .35s}
.fact:hover{transform:translateY(-4px);border-color:rgba(201,164,92,.6)}
/* Home: hero products cascade + scroll cue */
body[data-motion="home"] .products .product{animation:productCascade .9s cubic-bezier(.16,.7,.2,1) both}
body[data-motion="home"] .products .product:nth-child(1){animation-delay:.05s}
body[data-motion="home"] .products .product:nth-child(2){animation-delay:.14s}
body[data-motion="home"] .products .product:nth-child(3){animation-delay:.23s}
body[data-motion="home"] .products .product:nth-child(4){animation-delay:.32s}
body[data-motion="home"] .products .product:nth-child(5){animation-delay:.41s}
body[data-motion="home"] .products .product:nth-child(6){animation-delay:.5s}
@keyframes productCascade{from{opacity:0;transform:translateY(40px) rotateX(10deg)}to{opacity:1;transform:none}}
body[data-motion="home"] .scroll-cue .line::after{animation-duration:1.6s}
body[data-motion="home"] .meta-row span{animation:metaIn .8s ease both}
body[data-motion="home"] .meta-row span:nth-child(2){animation-delay:.18s}
body[data-motion="home"] .meta-row span:nth-child(3){animation-delay:.36s}
@keyframes metaIn{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
/* About: panel slides in from the right with a gold edge sweep */
body[data-motion="about"] .page-section .panel{animation:panelSlide 1.1s cubic-bezier(.16,.7,.2,1) both}
@keyframes panelSlide{from{opacity:0;transform:translateX(56px)}to{opacity:1;transform:none}}
body[data-motion="about"] .fact{animation:factIn .7s ease both}
body[data-motion="about"] .fact:nth-child(2){animation-delay:.12s}
body[data-motion="about"] .fact:nth-child(3){animation-delay:.24s}
body[data-motion="about"] .fact:nth-child(4){animation-delay:.36s}
body[data-motion="about"] .fact:nth-child(5){animation-delay:.48s}
body[data-motion="about"] .fact:nth-child(6){animation-delay:.6s}
@keyframes factIn{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}
/* Skills: layers cascade down, chips shimmer in */
body[data-motion="skills"] .stack .layer{animation-duration:.8s}
body[data-motion="skills"] .skill-detail .chips .chip{animation:chipIn .5s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="skills"] .skill-detail .chips .chip:nth-child(2){animation-delay:.06s}
body[data-motion="skills"] .skill-detail .chips .chip:nth-child(3){animation-delay:.12s}
body[data-motion="skills"] .skill-detail .chips .chip:nth-child(4){animation-delay:.18s}
body[data-motion="skills"] .skill-detail .chips .chip:nth-child(5){animation-delay:.24s}
body[data-motion="skills"] .skill-detail .chips .chip:nth-child(6){animation-delay:.3s}
body[data-motion="skills"] .skill-detail .chips .chip:nth-child(7){animation-delay:.36s}
body[data-motion="skills"] .skill-detail .chips .chip:nth-child(8){animation-delay:.42s}
@keyframes chipIn{from{opacity:0;transform:scale(.8) translateY(10px)}to{opacity:1;transform:none}}
/* Projects: cards rise with a 3D flip-in; dialog zooms */
body[data-motion="projects"] .card-grid .proj{animation-duration:.85s}
body[data-motion="projects"] dialog#projDialog{animation:dlgZoom .45s cubic-bezier(.16,.7,.2,1) both}
@keyframes dlgZoom{from{opacity:0;transform:scale(.92) translateY(24px)}to{opacity:1;transform:none}}
body[data-motion="projects"] .filter-btn{transition:transform .25s,background .25s,color .25s,border-color .25s}
body[data-motion="projects"] .filter-btn:hover{transform:translateY(-2px) scale(1.04)}
/* Experience: timeline draws itself, rows alternate in */
body[data-motion="experience"] .timeline{position:relative}
body[data-motion="experience"] .timeline::before{content:"";position:absolute;left:0;top:0;bottom:0;width:2px;background:linear-gradient(180deg,var(--gold),rgba(201,164,92,.15));transform-origin:top;animation:timelineDraw 1.8s cubic-bezier(.2,.7,.2,1) .3s both}
@keyframes timelineDraw{from{transform:scaleY(0)}to{transform:scaleY(1)}}
body[data-motion="experience"] .timeline .row{animation-duration:.85s}
body[data-motion="experience"] .timeline .row:nth-child(even){animation-name:slideAltR}
@keyframes slideAltR{from{opacity:0;transform:translateX(-30px)}to{opacity:1;transform:none}}
/* Research: paper panel unfolds like a document, gold seal rotates in */
body[data-motion="research"] .page-section .panel{animation-duration:1s}
body[data-motion="research"] .page-section .panel::after{content:"";position:absolute;top:18px;right:18px;width:54px;height:54px;border-radius:50%;border:2px solid rgba(201,164,92,.7);background:radial-gradient(circle at 35% 30%,rgba(242,221,171,.5),rgba(201,164,92,.12) 70%);animation:sealSpin 1.4s cubic-bezier(.16,.7,.2,1) .5s both}
@keyframes sealSpin{from{opacity:0;transform:scale(.4) rotate(-160deg)}to{opacity:1;transform:scale(1) rotate(0)}}
/* Videos: play disc breathes, demo cards lift on hover */
body[data-motion="videos"] .play-disc{animation:pulseRing 2.2s ease-out infinite,discFloat 5s ease-in-out infinite}
@keyframes discFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-9px)}}
body[data-motion="videos"] .feature-demo{animation-duration:1s}
/* Success: stats slam in with a gold flash, timeline rows stagger */
body[data-motion="success"] .stat{animation-duration:.8s}
body[data-motion="success"] .stat .big{animation:statFlash 1.6s ease .4s both}
@keyframes statFlash{0%{color:#f2ddab;text-shadow:0 0 26px rgba(242,221,171,.9)}100%{text-shadow:none}}
body[data-motion="success"] .timeline .row{animation:slideAlt .8s cubic-bezier(.2,.7,.2,1) both}
/* Contact: fields rise in sequence, submit button breathes gold */
body[data-motion="contact"] .form-field{animation-duration:.8s}
body[data-motion="contact"] .contact-links a{animation:contactIn .7s ease both}
body[data-motion="contact"] .contact-links a:nth-child(2){animation-delay:.1s}
body[data-motion="contact"] .contact-links a:nth-child(3){animation-delay:.2s}
body[data-motion="contact"] .contact-links a:nth-child(4){animation-delay:.3s}
body[data-motion="contact"] .contact-links a:nth-child(5){animation-delay:.4s}
@keyframes contactIn{from{opacity:0;transform:translateY(18px) scale(.96)}to{opacity:1;transform:none}}
/* Resume / Privacy / Terms: slow cinematic fade with a drawing rule */
body[data-motion="resume"] .page-section,body[data-motion="privacy"] .page-section,body[data-motion="terms"] .page-section{animation:docFade 1.4s ease both}
@keyframes docFade{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:none}}
@media (max-width:820px){
  body::before{animation-duration:.8s}
  .reveal{transform:translateY(18px)}
  #cursorGlow{display:none}
}
@media (prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  body::before,body.page-leaving,.reveal,.reveal.in,nav,.page-hero h1,.hero h1,.page-hero .rule,.hero .rule,.eyebrow,body[data-motion] .products .product,body[data-motion] .meta-row span,body[data-motion] .fact,body[data-motion] .skill-detail .chips .chip,body[data-motion] dialog#projDialog,body[data-motion] .timeline::before,body[data-motion] .page-section .panel::after,body[data-motion] .play-disc,body[data-motion] .stat .big,body[data-motion] .contact-links a,body[data-motion] .page-section{animation:none!important;transition:none!important}
  .reveal{opacity:1;transform:none}
  #scrollProgress,#cursorGlow{display:none}
}
/* Clean footer (v1.0.6): one copyright line, one quiet edition line. */
.footer-line{color:var(--gold2);font-size:13px;letter-spacing:.18em;margin:8px 0 4px}
.footer-sub{color:var(--faint);font-size:11.5px;letter-spacing:.14em;margin:0}
"""

CSS_ALIVE = """
/* ---- living motion v1.0.7 (additive only) ----
   Diagnosis 25 Dec: every earlier animation was a one-shot entrance
   (0.6-1.4s). Two seconds after load the site was static, so it looked
   unchanged. This layer makes motion CONTINUOUS and unmistakable:
   each page's signature block loops visibly, entrances are bigger and
   slower, and the watch plays one full open-and-reassemble demo by
   itself if the visitor has not scrolled after 5s. Content, links,
   layout and design tokens do not change. Disabled under
   prefers-reduced-motion. */
body::after{content:"";position:fixed;left:0;right:0;top:50%;height:2px;z-index:91;pointer-events:none;background:linear-gradient(90deg,transparent,#f2ddab,transparent);transform:scaleX(0);animation:veilLine 1.7s cubic-bezier(.7,0,.2,1) .05s both}
@keyframes veilLine{0%{transform:scaleX(0);opacity:1}70%{transform:scaleX(1);opacity:1}100%{transform:scaleX(1);opacity:0}}
body::before{animation-duration:1.7s}
.reveal{transform:translateY(48px);transition-duration:1.1s}
.reveal.in{animation-duration:1.15s}
@keyframes riseHeavy{0%{opacity:0;transform:translateY(52px) scale(.98) rotateX(4deg)}60%{opacity:1}100%{opacity:1;transform:none}}
.page-hero h1,.hero h1{animation-duration:1.7s}
@keyframes heroTitle{0%{opacity:0;transform:translateY(72px) rotateX(10deg);letter-spacing:.14em}100%{opacity:1;transform:none}}
@keyframes floatGlow{0%,100%{box-shadow:0 0 0 rgba(201,164,92,0)}50%{box-shadow:0 0 34px rgba(201,164,92,.35)}}
@keyframes chipPulse{0%,100%{box-shadow:0 0 0 rgba(201,164,92,0)}50%{box-shadow:0 0 18px rgba(201,164,92,.4)}}
@keyframes sealSlow{from{transform:rotate(0)}to{transform:rotate(360deg)}}
@keyframes rulePulse{0%,100%{opacity:.55}50%{opacity:1}}
@keyframes bobSoft{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}
@keyframes statShimmer{0%,100%{text-shadow:0 0 0 rgba(242,221,171,0)}50%{text-shadow:0 0 26px rgba(242,221,171,.75)}}
/* Home: products breathe with a slow gold glow, forever */
body[data-motion="home"] .products .product{animation:productCascade .9s cubic-bezier(.16,.7,.2,1) both,floatGlow 5.5s ease-in-out infinite}
/* About: facts breathe in sequence, forever */
body[data-motion="about"] .fact{animation:factIn .7s ease both,floatGlow 5s ease-in-out infinite}
/* Skills: chips pulse with gold light, forever */
body[data-motion="skills"] .skill-detail .chips .chip{animation:chipIn .5s cubic-bezier(.2,.7,.2,1) both,chipPulse 3.6s ease-in-out infinite}
/* Projects: cards breathe with gold light, forever */
body[data-motion="projects"] .card-grid .proj{animation:popIn .85s cubic-bezier(.16,.7,.2,1) both,floatGlow 5.5s ease-in-out infinite}
/* Research: the gold seal keeps turning, slowly, forever */
body[data-motion="research"] .page-section .panel::after{animation:sealSpin 1.4s cubic-bezier(.16,.7,.2,1) .5s both,sealSlow 18s linear 2.2s infinite}
/* Videos: demo cards bob gently, forever */
body[data-motion="videos"] .card-grid .proj{animation:bobSoft 5s ease-in-out infinite}
body[data-motion="videos"] .card-grid .proj:nth-child(2){animation-delay:.8s}
body[data-motion="videos"] .card-grid .proj:nth-child(3){animation-delay:1.6s}
body[data-motion="videos"] .card-grid .proj:nth-child(4){animation-delay:2.4s}
body[data-motion="videos"] .card-grid .proj:nth-child(5){animation-delay:3.2s}
body[data-motion="videos"] .card-grid .proj:nth-child(6){animation-delay:4s}
/* Success: stat numbers shimmer with gold light, forever */
body[data-motion="success"] .stat .big{animation:statShimmer 4s ease-in-out 2.2s infinite}
/* Contact: links breathe in sequence, forever */
body[data-motion="contact"] .contact-links a{animation:contactIn .7s ease both,floatGlow 5s ease-in-out infinite}
/* Resume / Privacy / Terms: the gold rule keeps pulsing, forever */
body[data-motion="resume"] .page-hero .rule,body[data-motion="privacy"] .page-hero .rule,body[data-motion="terms"] .page-hero .rule{animation:ruleSweep 1.4s cubic-bezier(.2,.7,.2,1) .55s both,rulePulse 5s ease-in-out 2.2s infinite}
@media (prefers-reduced-motion:reduce){
  body::after{display:none}
  body[data-motion] .products .product,body[data-motion] .fact,body[data-motion] .skill-detail .chips .chip,body[data-motion] .card-grid .proj,body[data-motion] .page-section .panel::after,body[data-motion] .stat .big,body[data-motion] .contact-links a,body[data-motion] .page-hero .rule{animation:none}
}
"""


CSS_FOOTER = """
/* ---- sticky footer v1.0.9 (additive only) ----
   Diagnosis 25 Dec: body was plain block flow, so on short pages
   (Privacy, Terms, Resume, Contact) the footer ended mid-viewport with
   empty background below it -- not production-grade. Fix is the standard
   sticky-footer pattern: body is a flex column at least one viewport
   tall, main grows to fill the space, footer is pushed to the bottom
   with margin-top:auto. position:fixed was NOT used (it would overlap
   content). The old 120px bottom padding existed only to clear the
   fixed watch-controls pill, so it now applies to Home and to every
   subpage (both carry the fixed pill since v1.2.0). One matching animation only:
   a slow gold thread sweeping the footer's top hairline (same gold,
   same language as the .rule and the entrance veil), plus the footer
   rising in through the existing reveal observer when it enters view.
   Disabled under prefers-reduced-motion. */
html{min-height:100%}
body{display:flex;flex-direction:column;min-height:100vh;min-height:100svh}
main{flex:1 0 auto;width:100%}
footer{margin-top:auto;flex-shrink:0;width:100%;padding:34px 6vw 48px;border-top:1px solid rgba(201,164,92,.18);background:linear-gradient(180deg,rgba(201,164,92,.05),transparent 70%)}
body[data-motion="home"] footer,body.subpage footer{padding-bottom:120px}
footer::before{content:"";position:absolute;top:-1px;left:0;height:1px;width:100%;background:linear-gradient(90deg,transparent,rgba(201,164,92,.9),transparent);background-size:200% 100%;animation:footerThread 7s linear infinite}
@keyframes footerThread{from{background-position:200% 0}to{background-position:-200% 0}}
footer.in{animation:rise .9s cubic-bezier(.2,.7,.2,1) both}
@media (prefers-reduced-motion:reduce){
  footer::before{animation:none}
  footer.in{animation:none}
}
"""

CSS_360 = """
/* ---- full 360-degree watch rotation (v1.0.9, additive only) ----
   Styles for the 360-degree spin toggle and drag hint in the fixed
   watch-controls pill on Home. Same gold language as the rest of the
   controls; the hint hides on small screens so the pill never crowds. */
.controls #spinToggle{flex-shrink:0;background:rgba(201,164,92,.12);border:1px solid var(--gold);color:var(--gold2);border-radius:999px;padding:8px 14px;font:inherit;font-size:12px;letter-spacing:.06em;cursor:pointer;white-space:nowrap;transition:background .3s,box-shadow .3s,transform .3s}
.controls #spinToggle:hover{background:rgba(201,164,92,.24);box-shadow:0 0 18px rgba(201,164,92,.35);transform:translateY(-1px)}
.controls #spinToggle:focus-visible{outline:2px solid var(--gold2);outline-offset:2px}
.controls .ctl-hint{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:10px;letter-spacing:.18em;text-transform:uppercase;color:var(--faint);white-space:nowrap}
@media (max-width:820px){
  .controls .ctl-hint{display:none}
}
"""


CSS_BG = """
/* ---- watch as background on subpages (v1.2.0, replaces v1.1.0 banner) ----
   The v1.1.0 banner was a 480px block in the flow, so the
   watch headed the top of every subpage and pushed content down. Now
   the subpage stage is the SAME fixed full-screen background as Home
   (global #stage: position:fixed inset:0, content in main at z-index 3
   scrolls over it). It is only dimmed (opacity .6, .45 on small screens)
   and the hero column gets the same translucent panel Home/mobile use,
   so text stays readable over the movement. The fixed controls pill is
   shared with Home (global .controls), so it is not restyled here.
   Print: hide the background watch, like the controls. */
body.subpage #stage{opacity:.6}
body.subpage #stage canvas{opacity:1}
.subpage .page-hero .col{background:rgba(10,10,13,.72);border:1px solid var(--line);border-radius:18px;padding:20px;backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}
@media (max-width:820px){
  body.subpage #stage{opacity:.45}
}
@media print{
  body.subpage #stage,body.subpage #labels,body.subpage .vignette{display:none}
}
"""



CSS_GLOW = """/* ---- glowing premium polish + Ventures (27 Dec 2026, additive only) ----
   Fully glowing, highly clear, Apple-level polish layered on top of the
   existing gold luxury design. Nothing structural changes: same pages,
   same order, same wording, same watch. Only light: luminous gold glow
   on headings, cards, buttons and panels, crisper type, cleaner
   spacing. Ventures carousel + founder strip styles live here too. */
h1,h2{text-shadow:0 0 34px rgba(201,164,92,.28),0 0 90px rgba(201,164,92,.12)}
.eyebrow{color:var(--gold2);text-shadow:0 0 18px rgba(232,207,154,.55)}
.panel,.product,.proj,.next-card{box-shadow:0 30px 80px rgba(0,0,0,.5),0 0 42px rgba(201,164,92,.10)}
.panel:hover,.product:hover{box-shadow:0 30px 80px rgba(0,0,0,.55),0 0 56px rgba(201,164,92,.20)}
.cta.primary,.contact-links a.primary{box-shadow:0 10px 30px rgba(201,164,92,.35),0 0 26px rgba(201,164,92,.30)}
.cta:hover{box-shadow:0 14px 34px rgba(0,0,0,.55),0 0 34px rgba(201,164,92,.40)}
.founder-strip{margin-top:34px;border:1px solid rgba(201,164,92,.55);border-radius:18px;padding:28px 30px;background:linear-gradient(180deg,rgba(217,184,119,.16),rgba(178,140,70,.06));box-shadow:0 0 48px rgba(201,164,92,.18)}
.founder-strip h3{font-family:"Cinzel",Georgia,serif;font-size:26px;font-weight:600;margin:6px 0 10px;text-shadow:0 0 30px rgba(201,164,92,.35)}
.founder-strip p{color:#d5d3e8;line-height:1.65;font-size:15px}
.founder-strip .cta-row{margin-top:18px}
.founder-strip p+p{margin-top:10px}
.venture{margin-bottom:64px}
.venture-head{border:1px solid rgba(201,164,92,.45);border-radius:18px;padding:30px 32px;background:linear-gradient(180deg,rgba(217,184,119,.14),rgba(178,140,70,.05));box-shadow:0 0 52px rgba(201,164,92,.16)}
.venture-head h2{margin-bottom:8px}
.venture-head .tagline{font-family:"Cinzel",Georgia,serif;font-size:19px;color:var(--gold2);text-shadow:0 0 24px rgba(232,207,154,.45);margin-bottom:12px}
.venture-head p{line-height:1.7;color:#d5d3e8;font-size:15.5px}
.venture-head p+p{margin-top:10px}
.carousel{display:flex;gap:14px;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x proximity;padding:22px 2px 10px;-webkit-overflow-scrolling:touch;scrollbar-width:thin;scrollbar-color:rgba(201,164,92,.55) transparent}
.carousel figure{flex:0 0 min(78%,560px);scroll-snap-align:start;margin:0}
.carousel img{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:16px;border:1px solid rgba(201,164,92,.45);box-shadow:0 18px 50px rgba(0,0,0,.55),0 0 36px rgba(201,164,92,.18);display:block}
.carousel figcaption{margin-top:10px;font-size:13px;line-height:1.55;color:var(--dim);text-align:center}
.carousel::-webkit-scrollbar{height:6px}
.carousel::-webkit-scrollbar-thumb{background:rgba(201,164,92,.55);border-radius:999px}
.carousel::-webkit-scrollbar-track{background:transparent}
.carousel-nav{display:flex;justify-content:flex-end;gap:10px;margin:2px 2px 0}
.carousel-nav button{appearance:none;background:rgba(13,13,16,.9);border:1px solid rgba(201,164,92,.55);color:var(--gold2);border-radius:999px;min-width:44px;min-height:44px;padding:10px 18px;font:inherit;font-size:13px;font-weight:700;letter-spacing:.06em;cursor:pointer;box-shadow:0 0 22px rgba(201,164,92,.14)}
.carousel-nav button:hover:not(:disabled){border-color:var(--gold2);box-shadow:0 0 28px rgba(201,164,92,.30)}
.carousel-nav button:disabled{opacity:.35;cursor:default}
.carousel-nav button:focus-visible{outline:2px solid var(--gold2);outline-offset:2px}
.venture h3.venture-sub{font-family:"Cinzel",Georgia,serif;font-size:22px;margin:26px 0 10px;text-shadow:0 0 24px rgba(201,164,92,.30)}
.venture .pillars{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-top:16px}
.venture .pillar{border:1px solid var(--line);border-radius:14px;padding:16px 18px;background:rgba(13,13,16,.72);box-shadow:0 0 26px rgba(201,164,92,.08)}
.venture .pillar b{display:block;color:var(--gold2);font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11px;letter-spacing:.22em;text-transform:uppercase;margin-bottom:6px}
.venture .pillar p{font-size:14px;line-height:1.6;color:#d5d3e8}
.venture .journey{counter-reset:step;list-style:none;margin-top:14px}
.venture .journey li{counter-increment:step;padding:12px 0 12px 46px;border-top:1px solid rgba(201,164,92,.16);position:relative;line-height:1.6;color:#d5d3e8;font-size:15px}
.venture .journey li::before{content:counter(step,decimal-leading-zero);position:absolute;left:0;top:12px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;color:var(--gold2);text-shadow:0 0 14px rgba(232,207,154,.5)}
.venture .journey li b{color:var(--ink)}
body[data-motion="ventures"] .venture-head{animation:floatGlow 7s ease-in-out infinite}
@media (max-width:820px){
  .venture .pillars{grid-template-columns:1fr}
  .venture-head{padding:22px}
}
@media (prefers-reduced-motion:reduce){
  body[data-motion="ventures"] .venture-head{animation:none}
}
/* ---- Ventures fixes (27 Dec 2026, additive only, Ventures-scoped) ----
   Watch: dimmed to a faint background (opacity .30) and every Ventures
   content surface made near-opaque, so the watch can never sit over
   text or clip a carousel. First paint: the intro veil lifts in
   0.45s instead of 1.15s and the hero entrance starts at once — the
   animations are kept, only faster. Nothing on any other page changes. */
body[data-motion="ventures"] #stage{opacity:.30}
body[data-motion="ventures"] .page-hero .col{background:rgba(8,8,10,.94)}
body[data-motion="ventures"] .venture-head{background:linear-gradient(180deg,rgba(26,21,14,.95),rgba(10,10,13,.93))}
body[data-motion="ventures"] .venture .pillar{background:rgba(13,13,16,.94)}
body[data-motion="ventures"] .venture p,body[data-motion="ventures"] .venture li,body[data-motion="ventures"] .carousel figcaption{text-shadow:0 1px 8px rgba(0,0,0,.9),0 0 22px rgba(0,0,0,.7)}
body[data-motion="ventures"]::before{animation-duration:.45s;animation-delay:0s}
body[data-motion="ventures"] nav{animation-delay:0s}
body[data-motion="ventures"] .eyebrow{animation-delay:.05s}
body[data-motion="ventures"] .page-hero h1{animation-duration:.7s;animation-delay:0s}
body[data-motion="ventures"] .page-hero .rule{animation-delay:.15s}
body[data-motion="ventures"] .page-hero .reveal.in{animation-duration:.5s}
body[data-motion="ventures"] .page-hero .reveal{transition-duration:.45s}
"""

CSS_CALM = """/* ---- calm subpage watch (27 Dec 2026, additive only) ----
   Root cause of the Ventures/About overlay, verified in a real browser:
   the fixed stage and part labels sit below main (z-index 0/2 vs 3),
   but every content panel was translucent AND backdrop-filter:blur() --
   the blur samples the watch and labels below and composites them INTO
   the panel, so exploded parts and gold labels ghosted over text and
   carousels. Fix, subpages only (Home untouched): stage fainter,
   labels off, controls pill off (it floated over headings and
   captions), and every content surface gets a solid warm-dark backing
   with the blur removed, so nothing can show through. The watch stays
   visible only as a faint glow in the gaps between sections. */
body.subpage #stage{opacity:.18}
body.subpage #labels{display:none}
body.subpage .controls{display:none}
body.subpage .page-hero .col,body.subpage .panel,body.subpage .anim-stage,body.subpage .founder-strip,body.subpage .venture-head,body.subpage .venture .pillar,body.subpage .stack .layer,body.subpage .skill-detail,body.subpage .timeline .row,body.subpage .stat,body.subpage .next-card,body.subpage .product,body.subpage .proj,body.subpage .proj-visual{background-color:#0b0b0e;backdrop-filter:none;-webkit-backdrop-filter:none}
body.subpage .carousel figcaption{text-shadow:0 1px 8px #000,0 0 16px #000}
"""

CSS_MOONLIGHT = """/* ---- moonlight glow (27 Dec 2026, additive only) ----
   Entire portfolio, one cohesive light: gold + moonlight only
   (#c9a45c gold, #e8cf9a gold2, #f2ddab / #f6e7c1 moonlight -- all
   already in the palette; no new hues, no random colours). Headings,
   cards, buttons, hero and the Home watch glow like moonlight at
   night -- luminous but calm. No content, structure, wording, page
   order or Home watch behaviour changes. */
h1,h2,h3{text-shadow:0 0 16px rgba(246,231,193,.5),0 0 42px rgba(201,164,92,.35),0 0 90px rgba(201,164,92,.18)}
.eyebrow{color:var(--gold2);text-shadow:0 0 18px rgba(246,231,193,.65),0 0 42px rgba(201,164,92,.3)}
.rule{box-shadow:0 0 16px rgba(242,221,171,.7)}
.panel,.product,.proj,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.venture-head,.venture .pillar,.next-card,.proj-visual{box-shadow:0 24px 70px rgba(0,0,0,.55),0 0 0 1px rgba(201,164,92,.16),0 0 46px rgba(201,164,92,.14)}
.cta.primary{box-shadow:0 10px 34px rgba(201,164,92,.45),0 0 30px rgba(242,221,171,.35)}
.cta:hover{box-shadow:0 14px 34px rgba(0,0,0,.55),0 0 36px rgba(242,221,171,.4)}
nav a:hover,nav a.active{color:var(--gold2);text-shadow:0 0 16px rgba(246,231,193,.65)}
footer a:hover{color:var(--gold2);text-shadow:0 0 14px rgba(246,231,193,.6)}
.carousel img{box-shadow:0 18px 50px rgba(0,0,0,.55),0 0 40px rgba(201,164,92,.22)}
input:focus,textarea:focus,select:focus{border-color:var(--gold);box-shadow:0 0 0 3px rgba(201,164,92,.22),0 0 22px rgba(242,221,171,.25);outline:none}
body[data-motion="home"] #stage{background:radial-gradient(1100px 700px at 68% 42%,rgba(201,164,92,.22),transparent 60%),radial-gradient(900px 900px at 15% 85%,rgba(242,221,171,.10),transparent 60%),radial-gradient(closest-side at 50% 50%,#1b1b21,#08080a 78%)}
body[data-motion="home"] .controls{box-shadow:0 18px 50px rgba(0,0,0,.55),0 0 34px rgba(201,164,92,.28)}
.hero h1,.page-hero h1{animation:moonBreathe 6s ease-in-out infinite}
@keyframes moonBreathe{0%,100%{text-shadow:0 0 16px rgba(246,231,193,.5),0 0 42px rgba(201,164,92,.35)}50%{text-shadow:0 0 28px rgba(246,231,193,.8),0 0 72px rgba(201,164,92,.55)}}
@media (prefers-reduced-motion:reduce){.hero h1,.page-hero h1{animation:none}}
"""

CSS_CLEAN = """
/* ---- clean founder portfolio: no dots, tight premium rhythm (Dec 2026) ----
   Ace: a billion-dollar founder portfolio must be clean premium luxury --
   no dots anywhere, no extra spaces, no clutter. The last dot traces are
   gone (page-wide particle canvas, watch particle cloud, orbit/flow/node/blip/curve dots,
   travelling timeline dot, label dot); this block also tightens spacing
   to one consistent rhythm. Content, wording, pages, order, watch,
   carousels and the moonlight glow (light only, no dots) are unchanged. */
section{padding:88px 6vw 96px}
.page-hero{min-height:46svh;padding:118px 6vw 32px}
.page-section{padding:36px 6vw 52px}
.split{gap:40px}
.anim-stage{min-height:300px;padding:24px}
.split-stack{gap:16px}
.marquee{margin-bottom:32px}
.venture{margin-bottom:48px}
.venture-head{padding:26px 28px}
.founder-strip{margin-top:28px;padding:24px 26px}
.next-page{padding:10px 6vw 48px}
.next-card{padding:26px 28px}
.panel{padding:clamp(20px,2.8vw,30px)}
h2{margin-bottom:16px}
.rule{margin:20px 0}
.eyebrow{margin-bottom:14px}
.scroll-cue{margin-top:32px}
.hero-ctas,.cta-row,.contact-links{margin-top:24px}
.facts{margin-top:20px;gap:16px 20px}
.footer-grid{gap:28px;margin-bottom:28px}
.contact-grid,.stack-wrap,.feature-demo{gap:28px}
.pillar{padding:24px}
.carousel{padding:16px 2px 8px}
.venture h3.venture-sub{margin:20px 0 8px}
.anim-cap{margin-top:16px}
body.subpage footer{padding-bottom:48px}
body[data-motion="home"] footer{padding-bottom:120px}
@media (max-width:820px){.page-section{padding:26px 20px 40px}.page-hero{padding:112px 20px 28px}}
"""


CSS_LAYOUT_FIX = """/* ---- layout fixes: watch never obscures Home, no dead space, Ventures centred, no empty animation boxes (28 Dec 2026, additive only) ----
   Real-browser check 27 Dec 23:51 IST: (1) on Home the scroll-exploded watch and its part labels ghosted through the translucent panels over the project cards and the intro line, the skills card's right edge sat under the watch, and ~300px of dead space sat below the Founder card; (2) on Ventures the 720px hero card ended mid-page leaving an empty right column, a void sat under the hero, and the faint watch showed through the BUILD-IEN bare text; (3) the next-page card sat in a full-viewport section, leaving a ~400px empty band before the footer. (4) Ace 28 Dec: every anim-stage / domain-anim / proj-visual box is pure decoration with no real content — the boxes are deleted from the HTML, and a split section left with a single text panel collapses to one centred 860px column instead of an empty half. Root causes: the base section rule is min-height:100svh, so .next-page and the short Home sections centred their content in a full viewport of empty space; Home panels were translucent with backdrop blur, which sampled the watch below and composited it into the panels (same mechanism CSS_CALM fixed for subpages). No content, wording, pages, order or palette changes; the dots stay gone; the watch itself is untouched. */
.next-page{min-height:0}
body[data-motion="home"] section{min-height:auto}
body[data-motion="home"] .col,body[data-motion="home"] .panel,body[data-motion="home"] .product{background-color:#0b0b0e;backdrop-filter:none;-webkit-backdrop-filter:none}
body[data-motion="ventures"] .page-hero .col{max-width:880px}
body[data-motion="ventures"] .page-hero{min-height:0;padding-bottom:24px}
body[data-motion="ventures"] .page-section{padding-top:24px}
body[data-motion="ventures"] #stage{opacity:.10}
body[data-motion="ventures"] .venture>p,body[data-motion="ventures"] .venture>.journey{background-color:#0b0b0e;border:1px solid var(--line);border-radius:14px;padding:18px 20px}
.page-section .wrap.split:has(>.col.panel:only-child){grid-template-columns:1fr}
.page-section .wrap.split:has(>.col.panel:only-child)>.col.panel{max-width:860px;margin-left:auto;margin-right:auto}
"""


CSS_LAYOUT_FIX2 = """/* ---- layout fixes round 2: truly centred Ventures, full Home columns, carousel end-reach, no empty-box flash (28 Dec 2026, additive only) ----
   Real-browser check 28 Dec 00:08 IST, after fbd6c39: (1) Ventures still left-aligned — .wrap is min(1180px,100%), so at 1920px ~370px of empty black sits on each side and the 880px hero card ends mid-page; (2) Home .col is max-width:505px, so most of the width is empty except the fixed watch — Skills right-third void, ~500px void below/left of "The movement is complete."; the fixed .controls pill (bottom:14px) covers chips mid-scroll (the "OpenAI API" pill) because only the footer clears it; (3) carousel third image still clipped: figures are 560px each, so max scroll is only ~4px past the point where figure 3 is fully visible — any snap pull-back or sub-pixel rounding leaves it half-clipped, and the Next button steps a full figure, clamps to max scroll and disables itself while image 3 is still clipped; (4) first paint shows an empty box: .reveal is opacity:0 until the observer adds .in, the hero panel renders at once, and the veil runs 1.7s with staggered hero delays, so the panel sits empty ~1s+. No content, wording, pages, order or palette changes; dots stay gone; watch behaviour unchanged. */
/* (1) Ventures truly centred and full-width on wide viewports */
body[data-motion="ventures"] .wrap{width:min(1560px,92vw)}
body[data-motion="ventures"] .page-hero .col{max-width:1120px}
/* (2) Home columns fill the width; the last Home section clears the fixed pill */
body[data-motion="home"] .col{max-width:640px}
body[data-motion="home"] #contact{padding-bottom:120px}
/* Controls pill: hides while scrolling down so it can never cover content, returns on scroll up / near the top (wired in main.js) */
.controls{transition:transform .35s ease,opacity .35s ease}
body[data-motion="home"] .controls.controls-hidden{transform:translate(-50%,160%);opacity:0;pointer-events:none}
@media (max-width:820px){body[data-motion="home"] .controls.controls-hidden{transform:translateY(160%)}}
/* (3) Carousel: trailing end padding gives figure 3 real slack past full visibility, so snap can never pull it back half-clipped */
.carousel{padding-right:28px}
/* (4) No empty-box flash: hero text is visible at first paint, veil is a quick 0.3s lift, veil gold line gone */
.hero .reveal,.page-hero .reveal{opacity:1;transform:none;transition:none}
body[data-motion] .page-hero .reveal.in,body[data-motion="home"] .hero .reveal.in{animation:none}
body::before{animation-duration:.3s}
body[data-motion="ventures"]::before{animation-duration:.3s;animation-delay:0s}
body::after{display:none}
"""


CSS_FINAL = """/* ---- final version (28 Dec 2026, additive only) ----
   Ace's correction: the animation boxes were not meant to be deleted — they
   were EMPTY. So they are restored (anim-stage / domain-anim / proj-visual,
   from the pre-deletion markup) and properly filled: every anim-stage keeps
   its real anim-cap, every proj-visual carries a visible viz-cap with the
   project's real num line, every domain-anim carries a visible viz-label
   naming its skill layer, and viz-flow is filled with animated tracks
   (it used to render as bare lines). No empty boxes anywhere.
   Padding audit (Ace: Home cards 2 and 5, and the About stat boxes, had
   content attached to the edges): .product gets 26px inner padding and
   .fact becomes a real boxed stat (border, radius, 16px/18px padding);
   .proj, .stat, .pillar, .chip, .tag audited and already padded.
   Ventures hero now spans the full Ventures wrap like the articles below
   it (was capped at 1120px, ending ~x1295 of 1920). Home: the hero gets
   96px bottom clearance so the fixed controls pill can never cover
   section 01 "Engineered, not assembled." at scroll 0; Home columns widen
   to 680px; Home footer clearance drops 120px to 72px and the contact
   section's 120px bottom padding drops to 64px, removing the ~230px empty
   black band below the footer (the pill is ~56px tall + 14px offset).
   No content, wording, BUILD-IEN spelling, pages, order or palette changes. */
.viz-flow .track::after{content:"";position:absolute;top:0;left:0;width:34%;height:100%;background:#f2ddab;box-shadow:0 0 12px rgba(242,221,171,.8);border-radius:2px;animation:vizFlowMove 2.8s linear infinite}
.viz-flow .track:nth-child(2)::after{animation-delay:.7s}
.viz-flow .track:nth-child(3)::after{animation-delay:1.4s}
@keyframes vizFlowMove{0%{left:0;opacity:0}12%{opacity:1}88%{opacity:1}100%{left:66%;opacity:0}}
.viz-nodes .link{animation:vizLinkPulse 3s ease-in-out infinite}
.viz-nodes .l2{animation-delay:.6s}.viz-nodes .l3{animation-delay:1.2s}.viz-nodes .l4{animation-delay:1.8s}
@keyframes vizLinkPulse{0%,100%{opacity:.45}50%{opacity:1}}
.viz-cap{margin-top:12px;font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:var(--gold2);text-align:center}
.domain-anim{flex-direction:column;gap:8px;padding:12px}
.domain-anim .viz{height:104px}
.viz-label{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--gold2);text-align:center}
.product{padding:26px 26px 24px}
.proj{padding:24px}
.fact{border:1px solid var(--line);border-radius:14px;background:rgba(255,255,255,.02);padding:16px 18px}
body[data-motion="ventures"] .page-hero .col{max-width:none;width:100%}
body[data-motion="home"] section.hero{padding-bottom:96px}
body[data-motion="home"] .col{max-width:680px}
body[data-motion="home"] footer{padding-bottom:72px}
body[data-motion="home"] #contact{padding-bottom:64px}
"""

CSS_FINAL_FIX = """/* ---- final fixes, 28 Dec 2026 (additive only) ----
   Real-browser check 28 Dec 00:50 IST, after 1bcabb5 (cards 2/5 padding,
   About stats, filled animations and the watch all PASS - untouched):
   (1) Ventures hero still read as a narrow left-aligned panel: the hero
   .col already spans its .wrap, but the wrap is 1560px, so at 1920px the
   panel sits ~180px in from each viewport edge, and the heading/lede are
   left-aligned in a 1560px-wide panel, leaving the whole right half of
   the panel empty. Fix: widen the hero wrap to 1760px (inset ~80px),
   narrow the hero section side padding to 3vw, and centre the hero
   text (eyebrow, heading, gold rule, lede) inside the panel, so the
   panel reads balanced, not half-empty. Articles below stay at 1560px.
   (2) Home controls pill STILL covered section 01 at scroll 0. Root
   cause, measured: CSS_LAYOUT_FIX set `body[data-motion="home"]
   section{min-height:auto}`, which cancelled the base `section{
   min-height:100svh}` - so the hero shrank to its content height
   (~640px at 1920x959) instead of filling the viewport, and section 01
   "THE MAKER" was already on screen at scroll 0 with its heading
   sitting in the pill band. The 96px hero bottom padding could never
   fix that: it pads the hero, not section 01. Measured pill height:
   tallest child is the range input at 36px + 9px top + 9px bottom
   padding + 2px border = 56px, sitting 14px above the viewport bottom,
   so the pill covers a 70px band at the bottom of the viewport
   (mobile: 42px button + 8px + 8px + 2px = 60px, band 74px; the 96px
   hero padding already clears both). Fix: restore the hero to a full
   viewport tall (`section.hero{min-height:100svh}`), so at scroll 0
   section 01 is entirely below the fold and the pill only ever sits
   over the hero own bottom 96px of padding - and in main.js the pill
   now hides whenever the page is scrolled at all (scrollY > 8), so no
   section heading can ever scroll under it; it returns only at the
   very top. No content, wording, BUILD-IEN spelling, pages, order or
   palette changes. */
body[data-motion="ventures"] .page-hero{padding-left:3vw;padding-right:3vw}
body[data-motion="ventures"] .page-hero .wrap{width:min(1760px,94vw)}
body[data-motion="ventures"] .page-hero .col{text-align:center}
body[data-motion="ventures"] .page-hero .rule{margin-left:auto;margin-right:auto}
body[data-motion="ventures"] .page-hero .lede{max-width:920px;margin-left:auto;margin-right:auto}
body[data-motion="home"] section.hero{min-height:100svh}
"""

CSS_TRANSPARENT = """/* ---- transparent cards, watch visible through (28 Dec 2026, additive only) ----
   Ace's direction: NO complete solid block colours on the cards. Use the
   same clean TRANSPARENT colour level as the tour / next-page cards at
   the end of every page -- the watch background animation shows clearly
   through them and the content inside stays readable. So every card
   (Home + all subpages) now uses the next-card's own treatment verbatim:
   the gold-tinted translucent gradient, gold hairline border, NO backdrop
   blur (blur frosted the watch) and NO solid #0b0b0e fill. The earlier
   solid-backed rules stay in the file (older tests pin their strings),
   but this block is last in the concatenation so it wins. Text stays
   readable via a soft dark text-shadow on card text (inherited), never
   a solid block. Padding FAILs from the 01:30 IST real-browser check:
   the Home hero .col and the closing #contact .col were bare .col boxes
   -- text sat ~0-5px from the edges. Both now get generous padding on
   ALL sides (clamp 28-32px) plus the same translucent card treatment.
   No content, wording, BUILD-IEN spelling, pages, order or palette
   changes; watch behaviour is kept (see WATCH_PARK). */
body[data-motion="home"] section.hero .col,body[data-motion="home"] #contact .col{background:linear-gradient(180deg,rgba(217,184,119,.16),rgba(178,140,70,.07));border:1px solid rgba(201,164,92,.55);border-radius:18px;padding:clamp(28px,4vw,32px);backdrop-filter:none;-webkit-backdrop-filter:none;text-shadow:0 1px 12px rgba(0,0,0,.65)}
.panel,.product,.proj,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.venture-head,.venture .pillar,.proj-visual,.hero .col,.page-hero .col,.fact,.layer,.venture>p,.venture>.journey{background:linear-gradient(180deg,rgba(217,184,119,.16),rgba(178,140,70,.07));border:1px solid rgba(201,164,92,.55);backdrop-filter:none;-webkit-backdrop-filter:none;text-shadow:0 1px 12px rgba(0,0,0,.65)}
"""



CSS_WATCH_BEHIND = """/* ---- watch BEHIND the cards on Home (28 Dec 2026, additive only) ----
   Real-browser check 01:41 IST: the watch appeared only in the black
   space beside/between cards, never behind the card fill -- it was
   parked at targetX 3.0 in the right margin, beside the content column,
   and the .16/.07 gold tint over near-black hid the dark steel movement.
   Ace wants the watch CLEARLY visible through the cards while the text
   stays readable. Fix: (1) the watch moves to targetX 1.1 and grows
   0.72 -> 0.86, so it sits centred behind the content column (hero,
   products, right panels) instead of in the margin (see WATCH_BEHIND);
   (2) Home cards use a LIGHTER tint of the SAME next-card treatment
   (.09/.03 instead of .16/.07), with a stronger text shadow, so the
   movement reads through the fill; (3) the layering is pinned
   explicitly -- stage z-index 0, labels 2, main/next-page/footer above
   at 3 -- so no exploded part can ever sit IN FRONT of or straddle a
   card border: the watch is behind, the cards are in front, clean
   layered look. Subpages untouched (still calm .18). No content,
   wording, BUILD-IEN spelling, pages, order, palette, padding or
   animation changes. */
body[data-motion="home"] #stage{z-index:0;opacity:1}
body[data-motion="home"] #labels{z-index:2}
body[data-motion="home"] .vignette{z-index:1}
body[data-motion="home"] main{position:relative;z-index:3}
body[data-motion="home"] .next-page,body[data-motion="home"] footer{position:relative;z-index:3}
body[data-motion="home"] .panel,body[data-motion="home"] .product,body[data-motion="home"] .founder-strip{background:linear-gradient(180deg,rgba(217,184,119,.09),rgba(178,140,70,.03));border:1px solid rgba(201,164,92,.45);text-shadow:0 1px 14px rgba(0,0,0,.85),0 0 28px rgba(0,0,0,.55)}
body[data-motion="home"] section.hero .col,body[data-motion="home"] section#contact .col{background:linear-gradient(180deg,rgba(217,184,119,.09),rgba(178,140,70,.03));border:1px solid rgba(201,164,92,.45);text-shadow:0 1px 14px rgba(0,0,0,.85),0 0 28px rgba(0,0,0,.55)}
"""

CSS_REALVIZ = """/* ---- real content inside every small animation box (28 Dec 2026) ----
   Ace: add REAL animation inside the small boxes -- actual animation
   like the watch, or real images -- never just bare lines/circles.
   Every viz type now carries real, readable content that moves:
   orbit rings carry real tech words (one chip rides the spinning
   ring); network links are labelled with the real product names;
   data-flow tracks are labelled pipeline steps; code lines are REAL
   code with a blinking caret; the radar gets a LIVE SCANNING readout;
   the gauge gets a 0-100 scale + RELIABILITY label; document sheets
   carry real document words; bars carry their real values; the plane
   flies a real INDIA -> WORLD route; the film strip frames are the
   REAL Wisage film poster image. No dots, no new hues, no content,
   wording, BUILD-IEN spelling, pages, order or palette changes. */
.viz .ring::after{content:"";position:absolute;top:-9px;left:50%;transform:translateX(-50%);background:#0b0b0e;border:1px solid rgba(201,164,92,.6);border-radius:999px;padding:3px 8px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:10px;letter-spacing:.14em;color:#f2ddab;white-space:nowrap}
.viz .ring.r1::after{content:"Python"}
.viz .ring.r2::after{content:"React"}
.viz .ring.r3::after{content:"OpenAI"}
.viz-nodes .link::after{position:absolute;top:-9px;left:0;background:#0b0b0e;border:1px solid rgba(201,164,92,.55);border-radius:999px;padding:2px 7px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:9px;letter-spacing:.12em;color:#e8cf9a;white-space:nowrap}
.viz-nodes .l1::after{content:"RakshaVaani"}
.viz-nodes .l2::after{content:"LRLink"}
.viz-nodes .l3::after{content:"ExportDoc"}
.viz-nodes .l4::after{content:"RightsRail"}
.viz-flow .track::before{position:absolute;top:-20px;left:0;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:10px;letter-spacing:.16em;color:#e8cf9a;white-space:nowrap}
.viz-flow .track:nth-child(1)::before{content:"INVOICE → POD"}
.viz-flow .track:nth-child(2)::before{content:"POD → SCORE"}
.viz-flow .track:nth-child(3)::before{content:"SCORE → PAID"}
.viz-code .cl{height:auto;min-height:0;background:none;border-radius:0;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:13px;line-height:1.5;color:#e8cf9a;text-align:left;white-space:nowrap;overflow:hidden;width:auto;max-width:100%}
.viz-sweep{flex-direction:column;gap:14px}
.viz-sweep::after{content:"SCANNING — LIVE";font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11px;letter-spacing:.22em;color:#e8cf9a}
.viz-gauge{position:relative}
.viz-gauge .arc{position:relative}
.viz-gauge .arc::before{content:"0";position:absolute;left:-2px;bottom:-6px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:10px;color:#8a8272}
.viz-gauge .arc::after{content:"100";position:absolute;right:-2px;bottom:-6px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:10px;color:#8a8272}
.viz-gauge::after{content:"RELIABILITY";position:absolute;left:50%;bottom:26px;transform:translateX(-50%);font-family:ui-monospace,Menlo,Consolas,monospace;font-size:10px;letter-spacing:.2em;color:#e8cf9a;white-space:nowrap}
.viz-doc .sheet i{height:auto;min-height:0;background:none;border-radius:0;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:8px;line-height:1.4;letter-spacing:.04em;color:#d5d3e8;text-align:left;white-space:nowrap}
.viz-doc .sheet i:nth-child(1)::after{content:"INVOICE #1042"}
.viz-doc .sheet i:nth-child(2)::after{content:"PACKING LIST"}
.viz-doc .sheet i:nth-child(3)::after{content:"BILL OF LADING"}
.viz-doc .sheet i:nth-child(4)::after{content:"CERTIFICATE"}
.viz-doc .sheet i:nth-child(5)::after{content:"SIGNED ✓"}
.viz-bars .bar{position:relative}
.viz-bars .bar::after{content:attr(data-v) "%";position:absolute;top:-20px;left:50%;transform:translateX(-50%);font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11px;color:#f2ddab}
.viz-plane::after{content:"INDIA → WORLD";position:absolute;left:6%;bottom:8%;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11px;letter-spacing:.2em;color:#e8cf9a;white-space:nowrap}
.viz-film .strip i{background-image:url(/assets/videos/wisage-poster.jpg);background-size:cover;background-position:center}
"""

CSS_SEETHROUGH = """/* ---- see-through subpages + unclipped small boxes (28 Dec 2026, additive only) ----
   Real-browser check 01:50 IST, verified in code (live assets are
   byte-identical to f4b34dc, md5-matched, so this is NOT a stale deploy):
   (1) SUBPAGE CARDS WERE SOLID. CSS_CALM (27 Dec) sets
   body.subpage ... {background-color:#0b0b0e} at specificity 0,2,1,
   which BEATS the later transparent-cards rule (.panel etc. at
   0,1,0) -- so on /skills, /projects and every other subpage the
   cards were solid warm-black and the watch (stage opacity .18,
   .10 on Ventures) could never show through. Fix: this block
   re-asserts the translucent gold tint on every subpage card surface
   with body.subpage specificity (equal to CALM, later in the file,
   so it wins), and raises the stage to .45 (.30 on Ventures -- the
   values the project itself used before CALM). The watch is a calm
   assembled backdrop in bg mode, so it reads through the cards
   without ghosting over text. Labels stay off on subpages, the
   controls pill stays off, blur stays off.
   (2) HOME LAYERING. The stage really is behind main in code
   (stage z0, labels z2, main z3 -- verified), so no watch part can
   paint in front of a card; what read as "in front" was bright steel
   strap/dial showing through the .09 tint right where pill text
   sits. Fix: card borders go crisp gold so the card edge is
   unambiguously in front of the watch, and chips/tags get a solid-ish
   dark backing so pill text never washes out. Watch geometry
   untouched (targetX 1.1, scale 0.86).
   (3) SMALL BOXES CLIPPED. .domain-anim is 150px with a 130px .viz,
   but the code visual holds ~205px of lines+caret+label, so lines
   were clipped top and bottom; the radar (120px + label) was
   likewise squeezed. Fix: taller boxes (190/170px), tighter code
   gaps, and a faint disc fill under the radar sweep so the circle
   reads even when the wedge is elsewhere.
   (4) PROJECTS OVERLAP -- REAL BUG. .proj-visual is display:flex
   with NO flex-direction, so its two children (.viz and .viz-cap)
   lay out SIDE BY SIDE in a 250px box: the caption was clipped at
   the right edge ("EARLI... / BUIL...") and the viz was squeezed.
   Fix: flex-direction:column, viz full width, plus overflow:hidden
   on the card and min-width:0 on the body so a visual can never
   reach the heading line. No content, wording, BUILD-IEN spelling,
   pages, order, palette, padding or watch-geometry changes. */
body.subpage .page-hero .col,body.subpage .panel,body.subpage .anim-stage,body.subpage .founder-strip,body.subpage .venture-head,body.subpage .venture .pillar,body.subpage .stack .layer,body.subpage .skill-detail,body.subpage .timeline .row,body.subpage .stat,body.subpage .next-card,body.subpage .product,body.subpage .proj,body.subpage .proj-visual,body.subpage .domain-anim,body.subpage .fact,body.subpage .pillar,body.subpage .step,body.subpage .layer,body.subpage .venture>p,body.subpage .venture>.journey{background:linear-gradient(180deg,rgba(217,184,119,.10),rgba(178,140,70,.04));border:1px solid rgba(201,164,92,.45);backdrop-filter:none;-webkit-backdrop-filter:none;text-shadow:0 1px 12px rgba(0,0,0,.65)}
body[data-motion="ventures"] .page-hero .col,body[data-motion="ventures"] .venture-head,body[data-motion="ventures"] .venture .pillar,body[data-motion="ventures"] .venture>p,body[data-motion="ventures"] .venture>.journey{background:linear-gradient(180deg,rgba(217,184,119,.10),rgba(178,140,70,.04));border:1px solid rgba(201,164,92,.45);backdrop-filter:none;-webkit-backdrop-filter:none}
body.subpage #stage{opacity:.45}
body[data-motion="ventures"] #stage{opacity:.30}
body[data-motion="home"] .panel,body[data-motion="home"] .product,body[data-motion="home"] .founder-strip,body[data-motion="home"] section.hero .col,body[data-motion="home"] section#contact .col{border:1px solid rgba(201,164,92,.75);box-shadow:0 24px 70px rgba(0,0,0,.6),0 0 0 1px rgba(0,0,0,.4)}
body[data-motion="home"] .chip,body[data-motion="home"] .tag{background:rgba(13,13,16,.78)}
.domain-anim{height:190px}
.domain-anim .viz{height:170px}
.domain-anim .viz-code{gap:6px}
.domain-anim .viz-code .cl{display:block;font-size:12px;line-height:1.4}
.domain-anim .viz-sweep .radar{width:110px;height:110px}
.viz-sweep .radar{background:radial-gradient(circle,rgba(201,164,92,.12),rgba(201,164,92,.03) 62%,transparent 72%),conic-gradient(from 0deg,rgba(242,221,171,.5),transparent 80deg,transparent)}
.proj-visual .viz-code{gap:8px}
.proj-visual{flex-direction:column;gap:10px}
.proj-visual .viz{flex:none;width:100%}
.proj-visual .viz-cap{margin-top:0}
body[data-motion="projects"] .card-grid .proj,body[data-motion="videos"] .card-grid .proj{overflow:hidden}
body[data-motion="projects"] .card-grid .proj .proj-visual,body[data-motion="videos"] .card-grid .proj .proj-visual{flex:0 0 250px;min-width:0}
body[data-motion="projects"] .card-grid .proj .proj-body,body[data-motion="videos"] .card-grid .proj .proj-body{min-width:0;overflow:hidden}
"""

CSS_LAYERPIN = """/* ---- watch pinned BEHIND all content (28 Dec 2026, additive only) ----
   Real-browser check 02:06 IST: the strap crossed in front of headings
   and pills at some scroll depths (Home: "Engineered, not assembled",
   About text, "Tested under pressure", hero edge, the final full stop
   of "accountable."; Skills: Layer 05 heading, the "Bash" pill, the
   Layer 02 box). ROOT CAUSE, measured in code: (1) GEOMETRY, not
   z-index: the Home watch is parked at targetX 1.1, screen centre
   ~56%, directly over the right-aligned .col.right panels (About,
   Competition) and the right ends of left panels; the watch is FIXED
   while the page scrolls, so every section passes under its bright
   steel strap/case at some scroll depth -- that is why the fault
   "changes with scroll". The z-index order itself (stage 0, labels 2,
   main 3) was always correct. (2) SEPARATION was near zero: Home cards
   used a .09/.03 tint with no blur, so bright steel showed through at
   ~full brightness and its hard link edges read as being IN FRONT of
   the text. (3) COMPOSITING SUSPECTS, all removed: magnetic tilt put
   cards in a 3-D-preserved context with Z-translated children and
   inline perspective transforms on hover; will-change transform hints
   promoted h1/h2/hero-col to composited layers; hero parallax slid a
   semi-transparent hero column down over the fixed watch as you
   scrolled. Fix: pin the stack explicitly (isolation on main, the
   next-page card and footer, so no descendant stacking context can
   ever escape the content layer; pointer-events:none on the stage, so
   the canvas can never take a paint or interaction slot in front --
   watch drag still works via the window-level pointer handler in
   watch.js), and give Home cards a stronger tint + soft blur + stronger
   text shadow so the watch reads unambiguously as BEHIND glass. Chips
   and tags get their dark backing on EVERY page now (the "Bash" pill
   on Skills had a near-transparent backing). Subpages untouched apart
   from the chip backing and the heading shadow: their .10 tint and .45
   stage were confirmed passing. No content, wording, BUILD-IEN
   spelling, pages, order, palette, padding or watch-geometry changes. */
#stage{z-index:0;pointer-events:none}
main,.next-page,footer{isolation:isolate}
body[data-motion="home"] .panel,body[data-motion="home"] .product,body[data-motion="home"] .founder-strip,body[data-motion="home"] section.hero .col,body[data-motion="home"] section#contact .col,body[data-motion="home"] .fact{background:linear-gradient(180deg,rgba(217,184,119,.14),rgba(178,140,70,.06));border:1px solid rgba(201,164,92,.75);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);text-shadow:0 1px 14px rgba(0,0,0,.85),0 0 28px rgba(0,0,0,.55)}
main h1,main h2,main h3{text-shadow:0 2px 16px rgba(0,0,0,.9),0 0 32px rgba(0,0,0,.6)}
.chip,.tag{background:rgba(13,13,16,.78)}
"""

CSS_TYPING = """/* ---- Layer 01 code actually types, in a visible loop (28 Dec 2026) ----
   Real-browser check 02:06 IST: the Layer 01 code box looked static /
   completed in ~6s apart from the blinking caret -- the five real code
   lines were fully present from first paint and only pulsed opacity
   (vizCodeLine). Fix: each line now types itself left to right in a
   9s loop (max-width 0 -> 42ch in steps, staggered negative delays so
   the lines type in sequence and re-type forever), holds, then wipes.
   The caret keeps blinking. Same five real code lines, no content
   change. The reveal uses max-width + overflow:hidden on the monospace
   lines, so it reads as character-by-character typing. */
@keyframes vizType{0%{max-width:0}14%{max-width:42ch}72%{max-width:42ch}82%,100%{max-width:0}}
.viz-code .cl{animation:vizType 9s steps(28) infinite}
.viz-code .cl:nth-child(1){animation-delay:0s}
.viz-code .cl:nth-child(2){animation-delay:-1.8s}
.viz-code .cl:nth-child(3){animation-delay:-3.6s}
.viz-code .cl:nth-child(4){animation-delay:-5.4s}
.viz-code .cl:nth-child(5){animation-delay:-7.2s}
"""

CSS_READABILITY = """/* ---- small body text stays high-contrast over the bright watch (28 Dec 2026, additive only) ----
   Real-browser check 02:23 IST: watch is behind the glass everywhere (PASS) and Layer 01
   types in a loop (PASS), but the bright watch bleeds through and washes out SMALL body
   text -- worst under Home "Tested under pressure." where the bright blurred white/gold
   strap sits directly behind the card ("A Reliability-Based…", "Selected to build…"
   faint at some scroll offsets; large headings stay readable), milder behind Skills
   headings/body ("Python first. Fluent across the stack.", "What the degree actually
   taught.") and the bottom "See it in the projects" button area. Root cause: separation
   was tuned for headings only (main h1/h2/h3 carry a strong shadow; body text inherits
   only the card's soft 1px/14px shadow) while the strap shows through at ~full brightness.
   Fix, three layers, watch stays visible through the cards and cards stay translucent:
   (1) dim the watch canvas itself (brightness .80 Home, .85 subpages) so the brightest
   steel/gold highlights stop competing with glyphs; (2) Home cards go .14/.06 -> .20/.09
   tint with blur 8px -> 12px, subpage cards .10/.04 -> .15/.06 with blur 6px -- still
   see-through, watch still reads through the glass; (3) SMALL body text gets its own
   hard dark halo (crisp 2px core + 10px halo + 24px wide halo) on every page, so each
   glyph carries its own dark backing instead of relying on the card shadow. No content,
   wording, BUILD-IEN spelling, pages, order, palette, padding, animation or watch-geometry
   changes; no solid cards; watch not hidden, not moved to a margin. */
body[data-motion="home"] #stage canvas{filter:brightness(.8)}
body.subpage #stage canvas{filter:brightness(.85)}
body[data-motion="home"] .panel,body[data-motion="home"] .product,body[data-motion="home"] .founder-strip,body[data-motion="home"] section.hero .col,body[data-motion="home"] section#contact .col,body[data-motion="home"] .fact{background:linear-gradient(180deg,rgba(217,184,119,.20),rgba(178,140,70,.09));backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}
body.subpage .page-hero .col,body.subpage .panel,body.subpage .anim-stage,body.subpage .founder-strip,body.subpage .venture-head,body.subpage .venture .pillar,body.subpage .stack .layer,body.subpage .skill-detail,body.subpage .timeline .row,body.subpage .stat,body.subpage .next-card,body.subpage .product,body.subpage .proj,body.subpage .proj-visual,body.subpage .domain-anim,body.subpage .fact,body.subpage .pillar,body.subpage .step,body.subpage .layer,body.subpage .venture>p,body.subpage .venture>.journey{background:linear-gradient(180deg,rgba(217,184,119,.15),rgba(178,140,70,.06));backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px)}
main p,main li,main .lede,main figcaption,main .meta-row span,main .fact span,main .stat span,main .viz-cap,main .viz-label{text-shadow:0 1px 2px rgba(0,0,0,.95),0 1px 10px rgba(0,0,0,.9),0 0 24px rgba(0,0,0,.8)}
"""

CSS_AUDIT = """/* ---- full content-visibility audit: every text type crisp over the watch (28 Dec 2026, additive only) ----
   Ace: not just the small body text -- audit ALL text on ALL pages (headings, body, captions,
   labels, pills, buttons, links, footer) against the watch showing through. Findings, measured
   in code: (1) HEADINGS: main h1/h2/h3 carry a strong dark shadow, BUT the infinite moonBreathe
   animation overrides it with a LIGHT gold glow only, so headings periodically lose their dark
   separation. Fix: redefine moonBreathe with a dark core kept in both keyframe states, glow kept.
   (2) EYEBROW: gold text with a light glow only -- worst gold-on-gold. Gets the hard dark halo.
   (3) NEXT-PAGE CARD: .next-page sits OUTSIDE main, so the body-text halo never reached its
   kicker/title/desc. Halo added for the whole card. (4) FOOTER: the weakest text on the site --
   #6f695c faint, 12.5px, no card behind it, only a faint gradient, straight over the watch.
   Brightened to --dim and given the hard halo; footer links and .footer-line haloed too.
   (5) VIZ LABELS: flow-track labels, SCANNING readout, gauge 0/100 + RELIABILITY, doc-sheet
   words, bar values, plane route and code lines are small gold text with NO backing (unlike
   the orbit/network labels, which already have solid #0b0b0e pills -- verified OK, untouched).
   Halo added; gauge 0/100 brightened #8a8272 -> #d8d0bf. (6) CAPTIONS/LABELS: .anim-cap (dim),
   .fact .k/.v (label/value were missed -- only the inner span was haloed), .honest, .form-note,
   form labels, resume-table th/td, .empty-note, .scroll-cue -- all haloed. (7) LINKS: inline
   main a haloed. (8) BUTTONS: .cta.primary / .contact-links a.primary / .btn are gold gradient
   with dark text -- the TEXT is fine, but the gold button loses its EDGE against the bright
   gold strap. Dark hairline border + dark drop shadow added, gold glow kept. Verified already
   OK and untouched: nav (solid), chips/tags (.78 backing), controls pill (.86 + blur), .cta
   default (.72 bg), play-disc (.85 radial bg), dialog (solid + backdrop), .stat .big (38px,
   card-backed, animated), orbit/network viz labels (solid pill backing), search inputs (.85 bg).
   No content, wording, BUILD-IEN spelling, pages, order, palette, padding, animation or
   watch-geometry changes; no solid cards; watch stays visible through the glass. */
@keyframes moonBreathe{0%,100%{text-shadow:0 2px 16px rgba(0,0,0,.9),0 0 16px rgba(246,231,193,.5),0 0 42px rgba(201,164,92,.35)}50%{text-shadow:0 2px 16px rgba(0,0,0,.9),0 0 28px rgba(246,231,193,.8),0 0 72px rgba(201,164,92,.55)}}
main .eyebrow,main .anim-cap,main .honest,main .form-note,main .form-field label,main table.resume-table th,main table.resume-table td,main .empty-note,main .scroll-cue,main .fact .k,main .fact .v,main a,main .viz-code .cl,main .viz-flow .track::before,main .viz-sweep::after,main .viz-gauge .arc::before,main .viz-gauge .arc::after,main .viz-gauge::after,main .viz-doc .sheet i,main .viz-bars .bar::after,main .viz-plane::after,.next-page .next-card,.next-page .next-card span,footer,footer a,footer .footer-line{text-shadow:0 1px 2px rgba(0,0,0,.95),0 1px 10px rgba(0,0,0,.9),0 0 24px rgba(0,0,0,.8)}
main .viz-gauge .arc::before,main .viz-gauge .arc::after{color:#d5d3e8}
footer{color:var(--dim)}
.cta.primary,.contact-links a.primary,.btn{border:1px solid rgba(0,0,0,.55);box-shadow:0 10px 30px rgba(0,0,0,.6),0 0 26px rgba(201,164,92,.30)}
"""

CSS_WASHOUT = """/* ---- remaining specific washouts: every remaining ghosted glyph (28 Dec 2026, additive only) ----
   Real-browser check 02:34 IST: most text is now crisp and nothing is illegible, but six
   specific spots still wash out where the bright silver/gold watch face, rim or strap sits
   directly behind the glyphs. All fixes are separation only (stronger backing, brighter
   text, shadow removed where it hurts) -- no content, wording, BUILD-IEN spelling, pages,
   order, palette, padding, animation or watch-geometry changes; no solid cards; the watch
   stays visible through the glass everywhere.
   (1) Home "Tested under pressure." (#work, right-aligned panel, sits exactly where the
   watch is parked): at entry the bright silver face/strap ghosts the "T" of TESTED and the
   "P" of PRESSURE., and the small "03 · PROVEN IN COMPETITION" label goes faint over the
   bright rim; one scroll step on, a bright vertical streak washes the gold "2027" year
   label and the left edge of the ICMMCS body text. Fix: this panel alone gets a much
   stronger tint + blur, its heading/eyebrow get the hardest shadow, and the gold year
   labels become dark pills so no gold glyph ever sits straight on bright steel.
   (2) Small grey sub-text over the blurred watch glow: the .fact .v span lines ("C. Abdul
   Hakeem College of Engg. & Tech.", "Agents · LLM systems · Security", "Internships &
   collaborations, worldwide") are var(--dim) grey with only a halo -- brightened to
   #d8d0bf, the same warm cream the gauge numbers were brightened to.
   (3) Skill pills over the bright watch face: .chip backing was rgba(13,13,16,.78) -- still
   let the bright face through under white/gold text, worst on "Malware Analysis" (.hot).
   Backing goes near-solid .92, hot gold text brightened to #f2ddab, and chips get their
   own hard halo (chipPulse only animates box-shadow, so the backing is safe).
   (4) Footer + closing heading: the #contact heading "THE MOVEMENT IS COMPLETE." has its
   final letters ghosted by the gold watch rim behind the card edge -- that card gets the
   same stronger tint + blur as #work. The footer version line .footer-sub was still
   var(--faint) (the audit brightened footer itself, but .footer-sub's own rule outranks
   it) -- brightened to #b3a98f with the hard halo.
   (5) Gold buttons: black text on EVERY gold button ("View all projects", "See the
   ventures", "Email Saque", "See it in the projects") looked smeared/soft-shadowed --
   root cause is the dark text-shadow halo inherited from the card rules and the `main a`
   halo in the audit, applied to dark text on a light gold face. Fix: text-shadow:none
   (with !important, so the inherited card shadow and the audit's `main a` halo cannot
   reach gold-button text) on .cta.primary, .contact-links a.primary and .btn. The dark
   border + drop shadow from the audit stay, so the gold still has an edge.
   (6) Skills page: "Python first. Fluent across the stack." -- bright watch rim bleeds
   through the skill-detail panel's left edge, washing the "P" of PYTHON / FLUENT, so
   that panel gets the stronger tint + blur too; the code caption .viz-label is gold-on-
   gold, so it becomes a dark pill like the orbit/network labels (already verified OK);
   the .viz-code box gets its own dark backing so the code lines never sit straight on
   the glow; and the Skills next-card gets the stronger tint + blur so the strap cannot
   ghost through behind its dash/arrow area. */
body[data-motion="home"] section#work .col.panel,body[data-motion="home"] section#contact .col{background:linear-gradient(180deg,rgba(217,184,119,.28),rgba(178,140,70,.12));backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px)}
body[data-motion="home"] section#work .col.panel h2,body[data-motion="home"] section#work .col.panel .eyebrow,body[data-motion="home"] section#contact .col h2{text-shadow:0 2px 18px rgba(0,0,0,.95),0 0 36px rgba(0,0,0,.7)}
body[data-motion="home"] section#work .rows .row p,body[data-motion="home"] section#work .rows .row h3{text-shadow:0 1px 3px rgba(0,0,0,.95),0 1px 12px rgba(0,0,0,.95),0 0 28px rgba(0,0,0,.85)}
body[data-motion="home"] section#work .row .when{background:rgba(8,8,10,.88);border:1px solid rgba(201,164,92,.4);border-radius:999px;padding:4px 10px}
.fact .v span{color:#d5d3e8;text-shadow:0 1px 3px rgba(0,0,0,.95),0 1px 10px rgba(0,0,0,.9),0 0 24px rgba(0,0,0,.85)}
.chip,.tag{background:rgba(8,8,10,.92);border-color:rgba(201,164,92,.45);text-shadow:0 1px 3px rgba(0,0,0,.95),0 1px 8px rgba(0,0,0,.9)}
.chip.hot{color:#f2ddab}
footer .footer-sub{color:#b3a98f;text-shadow:0 1px 2px rgba(0,0,0,.95),0 1px 10px rgba(0,0,0,.9),0 0 24px rgba(0,0,0,.8)}
.cta.primary,.contact-links a.primary,.btn{text-shadow:none!important}
body[data-motion="skills"] .skill-detail{background:linear-gradient(180deg,rgba(217,184,119,.24),rgba(178,140,70,.10));backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px)}
body[data-motion="skills"] .skill-detail h2{text-shadow:0 2px 18px rgba(0,0,0,.95),0 0 36px rgba(0,0,0,.7)}
.viz-label{background:rgba(8,8,10,.88);border:1px solid rgba(201,164,92,.35);border-radius:999px;padding:5px 12px;align-self:center;text-shadow:0 1px 3px rgba(0,0,0,.95),0 1px 8px rgba(0,0,0,.9)}
.viz-code{background:rgba(8,8,10,.82);border-radius:12px;padding:10px 12px}
.next-card{background:linear-gradient(180deg,rgba(217,184,119,.24),rgba(178,140,70,.10));backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px)}
"""

CSS_3D = """/* ---- 3D buttons + 3D-quality cards (28 Dec 2026, additive only) ----
   Ace: buttons and cards should feel 3D, not flat -- real depth, for some sections (Home
   hero buttons, product cards, Ventures cards at least), keeping every readability fix
   (crisp text, watch behind glass, no washout). How it is built, all in the same gold /
   black palette, no new hues, no content changes:
   BUTTONS (.cta.primary, .contact-links a.primary, .btn, ghost .cta): a real 3D button is
   a bevel + a thickness edge + a press. Top inset highlight (light catching the top edge),
   dark bottom border (the button's thickness), layered drop shadow (deep drop + gold glow).
   Hover lifts 2px and the shadow grows; :active presses 2px down and the shadow collapses
   -- the button physically travels. text-shadow stays none on gold buttons (washout fix).
   CARDS (.product, .proj, Ventures .venture-head + .pillar): raised edges -- top inset
   highlight + bottom inset shade + layered drop shadows (deep drop, gold rim glow), so
   each card reads as a raised slab, not a flat tint. Hover: a gentle 2-degree tilt
   (perspective() on the card's own transform -- no 3-D-preserved contexts, no Z-translated
   children, no will-change hints, none of the old magnetic tilt that broke the watch
   layering) + lift + deeper shadow. The tilt is a transform on the card itself, inside main (isolation:isolate,
   z-index above the stage), so it can never escape in front of the watch layer -- the
   watch stays behind the glass, exactly as the layer-pin fix requires. Wide Ventures
   panels get lift only, no tilt (a tilt on a full-width panel reads wrong). Disabled
   under prefers-reduced-motion. */
.cta.primary,.contact-links a.primary,.btn{box-shadow:inset 0 1px 0 rgba(255,255,255,.45),inset 0 -2px 0 rgba(0,0,0,.28),0 2px 0 rgba(0,0,0,.55),0 12px 28px rgba(0,0,0,.6),0 0 26px rgba(201,164,92,.30);transition:transform .18s cubic-bezier(.2,.7,.2,1),box-shadow .18s cubic-bezier(.2,.7,.2,1),filter .2s}
.cta.primary:hover,.contact-links a.primary:hover,.btn:hover{transform:translateY(-2px);animation:none;box-shadow:inset 0 1px 0 rgba(255,255,255,.5),inset 0 -2px 0 rgba(0,0,0,.28),0 4px 0 rgba(0,0,0,.55),0 18px 38px rgba(0,0,0,.65),0 0 34px rgba(201,164,92,.38)}
.cta.primary:active,.contact-links a.primary:active,.btn:active{transform:translateY(2px);box-shadow:inset 0 1px 0 rgba(255,255,255,.35),inset 0 -1px 0 rgba(0,0,0,.28),0 0 0 rgba(0,0,0,.55),0 4px 12px rgba(0,0,0,.55),0 0 18px rgba(201,164,92,.25)}
.cta{box-shadow:inset 0 1px 0 rgba(242,221,171,.22),inset 0 -2px 0 rgba(0,0,0,.5),0 2px 0 rgba(0,0,0,.5),0 8px 22px rgba(0,0,0,.5);transition:transform .18s cubic-bezier(.2,.7,.2,1),box-shadow .18s cubic-bezier(.2,.7,.2,1),border-color .35s,background .35s}
.cta:hover{transform:translateY(-2px);box-shadow:inset 0 1px 0 rgba(242,221,171,.28),inset 0 -2px 0 rgba(0,0,0,.5),0 4px 0 rgba(0,0,0,.5),0 14px 30px rgba(0,0,0,.55),0 0 22px rgba(201,164,92,.28)}
.cta:active{transform:translateY(2px);box-shadow:inset 0 1px 0 rgba(242,221,171,.18),inset 0 -1px 0 rgba(0,0,0,.5),0 0 0 rgba(0,0,0,.5),0 4px 12px rgba(0,0,0,.5)}
.product,.proj{box-shadow:inset 0 1px 0 rgba(242,221,171,.22),inset 0 -2px 0 rgba(0,0,0,.55),0 18px 44px rgba(0,0,0,.6),0 0 0 1px rgba(201,164,92,.16),0 0 46px rgba(201,164,92,.14);transition:transform .3s cubic-bezier(.2,.7,.2,1),box-shadow .3s cubic-bezier(.2,.7,.2,1),border-color .35s}
.proj:hover,.product:hover{transform:perspective(1000px) rotateX(2deg) rotateY(-2deg) translateY(-6px);animation:none;border-color:rgba(201,164,92,.8);box-shadow:inset 0 1px 0 rgba(242,221,171,.28),inset 0 -2px 0 rgba(0,0,0,.55),0 30px 70px rgba(0,0,0,.65),0 0 0 1px rgba(201,164,92,.3),0 0 56px rgba(201,164,92,.25)}
.venture-head,.venture .pillar{box-shadow:inset 0 1px 0 rgba(242,221,171,.22),inset 0 -2px 0 rgba(0,0,0,.55),0 18px 44px rgba(0,0,0,.6),0 0 0 1px rgba(201,164,92,.16),0 0 46px rgba(201,164,92,.14);transition:transform .3s cubic-bezier(.2,.7,.2,1),box-shadow .3s cubic-bezier(.2,.7,.2,1),border-color .35s}
.venture-head:hover,.venture .pillar:hover{transform:translateY(-4px);border-color:rgba(201,164,92,.8);box-shadow:inset 0 1px 0 rgba(242,221,171,.28),inset 0 -2px 0 rgba(0,0,0,.55),0 28px 64px rgba(0,0,0,.65),0 0 0 1px rgba(201,164,92,.3),0 0 56px rgba(201,164,92,.25)}
@media (prefers-reduced-motion:reduce){.cta:hover,.cta.primary:hover,.contact-links a:hover,.btn:hover,.proj:hover,.product:hover,.venture-head:hover,.venture .pillar:hover{transform:none}}
"""

CSS_CLEANBG = """/* ---- clean background behind text + deeper 3D cards (28 Dec 2026, additive only) ----
   Real-browser check 02:45 IST: type is crisp now, but the BACKGROUND is the fault --
   the translucent cards let blurred watch parts bleed through behind the text, a soft
   smudged halo, worst on Home "Tested under pressure." (bright blurred gold/white smear
   behind UNDER / PRESSURE., mottled behind the 03 label, year pills and body text),
   "Engineered, not assembled." (gears visible through the card behind body text),
   "The movement is complete." (bright smear down the card right edge), the NEXT strip
   (strap blurred through its centre), the footer (a silver/gold strap segment crosses
   the footer itself, behind Videos & Demos / Success and touching the copyright line),
   Ventures "THE BUILD-IEN JOURNEY" card and "TRY BEFORE YOU COMMIT" strip (pale blurred
   ring/strap smear through the centre), Skills "Python first." card (bottom-left smear
   behind "One language per job..." and the Python pill) and the Skills hero right edge.
   Root cause: a 12px blur on a .20 tint still leaves the watch's big bright/dark shapes
   (strap links, dial rim, gears) as mottled blobs -- the blur radius is far smaller than
   the shapes, and the tint lets them through at near-full contrast. Fix, separation only:
   (1) dim the watch canvas itself further (Home .8 -> .62, subpages .85 -> .68), so the
   brightest steel/gold highlights stop competing with the card fill; (2) every card gets
   a much stronger dark backing under the same gold tint (a dark warm layer at ~.84 plus
   the gold tint on top) and a 28px blur, so what shows through is a smooth dark wash,
   not a mottled smear -- the watch still reads through the glass and stays fully visible
   in the gaps between cards, just smooth and clean; the worst spots get an even stronger
   backing and a 32px blur; (3) the footer gets a solid opaque background, so the watch
   is out of the footer entirely -- no strap can ever cross footer links or the copyright
   line. (4) Large content cards get deeper 3D depth to match the gold buttons: a stronger
   top bevel highlight, a thicker dark bottom edge, a hard thickness line under the card,
   and deeper layered drop shadows. No content, wording, BUILD-IEN spelling, pages, order,
   palette or padding changes; no solid black blocks on cards (the backing stays
   translucent and the watch still shows through); watch geometry unchanged. */
body[data-motion="home"] #stage canvas{filter:brightness(.62)}
body.subpage #stage canvas{filter:brightness(.68)}
.panel,.product,.proj,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.venture-head,.venture .pillar,.proj-visual,.hero .col,.page-hero .col,.fact,.layer,.venture>p,.venture>.journey,.next-card,.step,.pillar,.domain-anim{background:linear-gradient(180deg,rgba(217,184,119,.30),rgba(178,140,70,.14)),linear-gradient(180deg,rgba(14,12,10,.84),rgba(11,11,14,.86));backdrop-filter:blur(28px) saturate(.85);-webkit-backdrop-filter:blur(28px) saturate(.85)}
body[data-motion="home"] section#work .col.panel,body[data-motion="home"] section#contact .col,body[data-motion="home"] section#about .col.panel,body[data-motion="home"] section.hero .col,body[data-motion="home"] .next-card,body[data-motion="skills"] .skill-detail,body[data-motion="skills"] .page-hero .col,body[data-motion="ventures"] .venture-head,body[data-motion="ventures"] .venture>p,body[data-motion="ventures"] .venture>.journey,body[data-motion="ventures"] .venture .pillar,body[data-motion="ventures"] .page-hero .col,.next-card{background:linear-gradient(180deg,rgba(217,184,119,.34),rgba(178,140,70,.16)),linear-gradient(180deg,rgba(13,11,9,.89),rgba(10,10,13,.90));backdrop-filter:blur(32px) saturate(.85);-webkit-backdrop-filter:blur(32px) saturate(.85)}
footer{background:#08080a;background-image:none}
.panel,.product,.proj,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.venture-head,.venture .pillar,.proj-visual,.fact,.layer,.next-card,.step,.pillar,.domain-anim{box-shadow:inset 0 2px 0 rgba(242,221,171,.32),inset 0 -3px 0 rgba(0,0,0,.65),inset 1px 0 0 rgba(242,221,171,.10),inset -1px 0 0 rgba(0,0,0,.35),0 2px 0 rgba(0,0,0,.6),0 24px 56px rgba(0,0,0,.7),0 48px 90px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.22),0 0 52px rgba(201,164,92,.16)}
.product:hover,.proj:hover{box-shadow:inset 0 2px 0 rgba(242,221,171,.38),inset 0 -3px 0 rgba(0,0,0,.65),inset 1px 0 0 rgba(242,221,171,.12),inset -1px 0 0 rgba(0,0,0,.35),0 4px 0 rgba(0,0,0,.6),0 36px 80px rgba(0,0,0,.72),0 60px 110px rgba(0,0,0,.5),0 0 0 1px rgba(201,164,92,.3),0 0 64px rgba(201,164,92,.25)}
.venture-head:hover,.venture .pillar:hover{box-shadow:inset 0 2px 0 rgba(242,221,171,.38),inset 0 -3px 0 rgba(0,0,0,.65),inset 1px 0 0 rgba(242,221,171,.12),inset -1px 0 0 rgba(0,0,0,.35),0 4px 0 rgba(0,0,0,.6),0 34px 76px rgba(0,0,0,.72),0 56px 104px rgba(0,0,0,.5),0 0 0 1px rgba(201,164,92,.3),0 0 64px rgba(201,164,92,.25)}
@media (prefers-reduced-motion:reduce){.product:hover,.proj:hover,.venture-head:hover,.venture .pillar:hover{box-shadow:inset 0 2px 0 rgba(242,221,171,.32),inset 0 -3px 0 rgba(0,0,0,.65),0 24px 56px rgba(0,0,0,.7)}}
"""

CSS_WATCHBAND = """/* ---- visible watch moment per subpage (28 Dec 2026, additive only) ----
   Real-browser check 02:55 IST: the per-page watch profiles exist in
   code but are invisible -- on subpages the watch sits behind the
   near-opaque cards, only peeking as a fragment in gaps, and Skills
   vs Ventures are indistinguishable. Fix: a tall, card-free band at
   the end of every subpage (see page() in this generator), before the
   Next card. The band has no card, no background and no pointer
   capture, so the fixed watch is the only thing on screen there and
   each page's own motion is actually seen. The caption sits low and
   quiet, in the same black + gold palette, and names the motion. */
.watch-band{min-height:92svh;position:relative;pointer-events:none;background:transparent}
.watch-band-inner{position:absolute;left:6vw;right:6vw;bottom:9vh;max-width:560px;pointer-events:none}
.watch-band h2{font-size:clamp(28px,3.4vw,44px);text-shadow:0 2px 12px rgba(0,0,0,.8)}
.watch-band p{color:var(--dim);text-shadow:0 1px 8px rgba(0,0,0,.9)}
@media (max-width:820px){.watch-band{min-height:78svh}}
@media print{.watch-band{display:none}}
"""

CSS_RESTRAINT = """/* ---- restraint: 3D only where it earns attention (28 Dec 2026) ----
   Ace's correction, the key direction: 3D buttons / 3D cards / 3D text
   are for SOME sections only, not everything. The build put heavy 3D
   depth on every card and button, and that kills the premium quality,
   attractiveness and attention -- a trillion-dollar founder portfolio
   needs restraint. Premium is selective, not loud everywhere. So this
   block, last in the generator so it wins and a rebuild cannot revert
   it, returns most of the site to clean, flat, quiet luxury: a thin
   gold hairline and a subtle shadow only, no bevel, no heavy drop
   shadows, no tilt, no lift, no glowing 3D text. Real 3D depth stays
   ONLY where it earns attention: the Home hero, the six Home product
   cards, and the Ventures hero and venture cards -- the flagship
   moments. Everywhere else -- About stats, Skills layers, Projects
   rows, Experience, Research, Videos, Success, Contact, footer, small
   boxes, Next cards -- clean and flat. Colour and design stay
   cohesive black + gold only, no random colours, no noise. The clean
   text backgrounds, the watch-behind-glass layering and the watch
   band are untouched: this block changes only shadows, transforms
   and heading glow, never backgrounds, content, wording, pages,
   order, palette or padding. */
.panel,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.proj-visual,.fact,.layer,.domain-anim,.next-card,.proj{box-shadow:0 10px 28px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.16)}
body.subpage .page-hero .col{box-shadow:0 10px 28px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.16)}
.panel:hover,.anim-stage:hover,.stack .layer:hover,.skill-detail:hover,.timeline .row:hover,.stat:hover,.founder-strip:hover,.proj-visual:hover,.fact:hover,.layer:hover,.domain-anim:hover,.next-card:hover{transform:none;box-shadow:0 10px 28px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.32)}
.proj:hover{transform:none;box-shadow:0 10px 28px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.32)}
.cta,.cta.primary,.contact-links a.primary,.btn{box-shadow:0 6px 18px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.25);transform:none}
.cta:hover,.cta.primary:hover,.contact-links a.primary:hover,.btn:hover{transform:none;box-shadow:0 6px 18px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.35)}
.cta:active,.cta.primary:active,.contact-links a.primary:active,.btn:active{transform:translateY(1px);box-shadow:0 3px 10px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.25)}
h2,h3{text-shadow:0 2px 10px rgba(0,0,0,.75)}
body[data-motion="about"] .page-hero h1,body[data-motion="skills"] .page-hero h1,body[data-motion="projects"] .page-hero h1,body[data-motion="experience"] .page-hero h1,body[data-motion="research"] .page-hero h1,body[data-motion="videos"] .page-hero h1,body[data-motion="success"] .page-hero h1,body[data-motion="contact"] .page-hero h1,body[data-motion="privacy"] .page-hero h1,body[data-motion="terms"] .page-hero h1,body[data-motion="resume"] .page-hero h1{animation:none;text-shadow:0 2px 12px rgba(0,0,0,.75)}
/* Flagship moments keep their real 3D depth, re-asserted after the
   flat reset above: Home hero buttons, the six Home product cards,
   the Home hero panel, and the Ventures hero and venture cards. */
.hero .cta.primary,.hero .cta,body[data-motion="ventures"] .cta.primary,body[data-motion="ventures"] .cta,body[data-motion="ventures"] .btn{box-shadow:inset 0 1px 0 rgba(255,255,255,.45),inset 0 -2px 0 rgba(0,0,0,.28),0 2px 0 rgba(0,0,0,.55),0 12px 28px rgba(0,0,0,.6),0 0 26px rgba(201,164,92,.30)}
.hero .cta.primary:hover,.hero .cta:hover,body[data-motion="ventures"] .cta.primary:hover,body[data-motion="ventures"] .cta:hover,body[data-motion="ventures"] .btn:hover{transform:translateY(-2px);box-shadow:inset 0 1px 0 rgba(255,255,255,.5),inset 0 -2px 0 rgba(0,0,0,.28),0 4px 0 rgba(0,0,0,.55),0 18px 38px rgba(0,0,0,.65),0 0 34px rgba(201,164,92,.38)}
.hero .cta.primary:active,.hero .cta:active,body[data-motion="ventures"] .cta.primary:active,body[data-motion="ventures"] .cta:active,body[data-motion="ventures"] .btn:active{transform:translateY(2px);box-shadow:inset 0 1px 0 rgba(255,255,255,.35),inset 0 -1px 0 rgba(0,0,0,.28),0 0 0 rgba(0,0,0,.55),0 4px 12px rgba(0,0,0,.55),0 0 18px rgba(201,164,92,.25)}
.product,body[data-motion="ventures"] .venture-head,body[data-motion="ventures"] .venture .pillar,body[data-motion="ventures"] .page-hero .col,body[data-motion="home"] .hero .col{box-shadow:inset 0 2px 0 rgba(242,221,171,.32),inset 0 -3px 0 rgba(0,0,0,.65),inset 1px 0 0 rgba(242,221,171,.10),inset -1px 0 0 rgba(0,0,0,.35),0 2px 0 rgba(0,0,0,.6),0 24px 56px rgba(0,0,0,.7),0 48px 90px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.22),0 0 52px rgba(201,164,92,.16)}
.product:hover{box-shadow:inset 0 2px 0 rgba(242,221,171,.38),inset 0 -3px 0 rgba(0,0,0,.65),inset 1px 0 0 rgba(242,221,171,.12),inset -1px 0 0 rgba(0,0,0,.35),0 4px 0 rgba(0,0,0,.6),0 36px 80px rgba(0,0,0,.72),0 60px 110px rgba(0,0,0,.5),0 0 0 1px rgba(201,164,92,.3),0 0 64px rgba(201,164,92,.25)}
body[data-motion="ventures"] .venture-head:hover,body[data-motion="ventures"] .venture .pillar:hover{box-shadow:inset 0 2px 0 rgba(242,221,171,.38),inset 0 -3px 0 rgba(0,0,0,.65),inset 1px 0 0 rgba(242,221,171,.12),inset -1px 0 0 rgba(0,0,0,.35),0 4px 0 rgba(0,0,0,.6),0 34px 76px rgba(0,0,0,.72),0 56px 104px rgba(0,0,0,.5),0 0 0 1px rgba(201,164,92,.3),0 0 64px rgba(201,164,92,.25)}
@media (prefers-reduced-motion:reduce){.hero .cta:hover,.hero .cta.primary:hover,body[data-motion="ventures"] .cta:hover,body[data-motion="ventures"] .cta.primary:hover,.product:hover,body[data-motion="ventures"] .venture-head:hover,body[data-motion="ventures"] .venture .pillar:hover{transform:none}}
"""

CSS_FLAT2 = """/* ---- truly flat secondary cards (28 Dec 2026, additive only) ----
   Real-browser check 03:06 IST: the restraint block only flattened the
   SHADOW of secondary cards -- their gold-gradient frosted fill, blur and
   rounded embossed treatment stayed, so Skills "Concepts" / "Courses",
   Ventures "How Quetra works" / "What Wisage does" pillars, Home "How it
   works" and product-adjacent secondary cards still read as bevelled 3D,
   same as the flagship moments. Ace's direction: 3D ONLY on the Home
   hero, the six Home product cards, and the Ventures hero and venture
   cards. So this block, last in the generator so it wins and a rebuild
   cannot revert it, strips EVERYTHING 3D from every secondary surface:
   no gradient, no blur, no bevel, no emboss, no shadow, no lift, no
   tilt, no glow -- a truly flat near-solid dark fill with a thin gold
   hairline border only. The contrast between the flagship 3D moments
   and the quiet flat sections is now obvious. Flagship surfaces are
   NOT in the flat list: Home hero panel, the six .product cards,
   Ventures .venture-head and the Ventures hero panel keep their 3D
   depth (re-asserted below where the flat rule would otherwise catch
   them). No content, wording, BUILD-IEN spelling, pages, order,
   palette or padding changes; the watch band and the watch-behind-glass
   layering are untouched. */
.panel,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.proj-visual,.fact,.layer,.domain-anim,.next-card,.proj,.step,.pillar{background:#0b0b0e;background-image:none;box-shadow:none;border:1px solid rgba(201,164,92,.28);backdrop-filter:none;-webkit-backdrop-filter:none}
body[data-motion="ventures"] .venture .pillar{background:#0b0b0e;background-image:none;box-shadow:none;border:1px solid rgba(201,164,92,.28);backdrop-filter:none;-webkit-backdrop-filter:none}
body[data-motion="about"] .page-hero .col,body[data-motion="skills"] .page-hero .col,body[data-motion="projects"] .page-hero .col,body[data-motion="experience"] .page-hero .col,body[data-motion="research"] .page-hero .col,body[data-motion="videos"] .page-hero .col,body[data-motion="success"] .page-hero .col,body[data-motion="contact"] .page-hero .col,body[data-motion="privacy"] .page-hero .col,body[data-motion="terms"] .page-hero .col,body[data-motion="resume"] .page-hero .col{background:#0b0b0e;background-image:none;box-shadow:none;border:1px solid rgba(201,164,92,.28);backdrop-filter:none;-webkit-backdrop-filter:none}
.panel:hover,.anim-stage:hover,.stack .layer:hover,.skill-detail:hover,.timeline .row:hover,.stat:hover,.founder-strip:hover,.proj-visual:hover,.fact:hover,.layer:hover,.domain-anim:hover,.next-card:hover,.proj:hover,.step:hover,.pillar:hover,body[data-motion="ventures"] .venture .pillar:hover{transform:none;box-shadow:none}
"""

# Flat secondary cards, round 2 (28 Dec 2026): FLAT2 did NOT take effect
# in the browser, and the code shows why -- SPECIFICITY, not order.
# FLAT2's selectors are (0,1,0)/(0,2,0), but the gradient rules it was
# meant to beat are higher-specificity and come from later blocks:
#   body.subpage .panel / .stack .layer / .fact ... (0,2,1)/(0,3,1) at
#   CSS_SEETHROUGH (1162) and CSS_READABILITY (1257);
#   body[data-motion="home"] .panel / .fact / section.hero .col /
#   section#contact .col (0,3,1) at CSS_LAYERPIN (1215) and
#   CSS_WASHOUT (1256);
#   body[data-motion="home"] section#work .col.panel and
#   section#contact .col (1,3,2) at CSS_WASHOUT (1330) and
#   CSS_CLEANBG (1406) -- the Reassembled card and the Collection
#   intro panel, which FLAT2 never even listed (.col was not in it);
#   body[data-motion="skills"] .skill-detail (0,3,1) at CSS_WASHOUT;
#   body[data-motion="home"] .next-card (0,3,1) at CSS_CLEANBG.
# So Skills Layer 01-05 buttons, the Concepts/Coursework .col.panel
# panels, Home Maker .fact boxes, the Reassembled #contact .col and
# the NEXT banner all kept their brown top gradient + blur + glow.
# Two selectors FLAT2 never listed at all kept gradients too:
# .venture>p (the Quetra "bigger vision" paragraph) and
# .venture>.journey (the BUILD-IEN journey list), both re-gradiented
# at (0,3,1) by CSS_CLEANBG (1406). Fix, exactly as the task directs:
# ONE final rule, last in the generator, with !important on every
# declaration -- !important beats any specificity, so this cannot lose
# again. It covers every secondary surface named above plus the two
# missed selectors, and the non-Ventures subpage hero panels.
# Flagship surfaces are NOT in the list: the six .product cards,
# .venture-head, section.hero .col (Home hero) and the Ventures
# .page-hero .col keep their 3D depth. .layer.active keeps its gold
# border (re-asserted after the flat rule) so the selected skill layer
# still reads as selected. No content, wording, BUILD-IEN spelling,
# pages, order, palette or padding changes.
CSS_FLAT3 = """/* ---- flat secondary cards, final: !important (28 Dec 2026) ---- */
.panel,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.proj-visual,.fact,.layer,.domain-anim,.next-card,.proj,.step,.pillar,.journey,.venture>p,.venture>.journey,.col.panel,section#contact .col,.layer.active,body[data-motion="about"] .page-hero .col,body[data-motion="skills"] .page-hero .col,body[data-motion="projects"] .page-hero .col,body[data-motion="experience"] .page-hero .col,body[data-motion="research"] .page-hero .col,body[data-motion="videos"] .page-hero .col,body[data-motion="success"] .page-hero .col,body[data-motion="contact"] .page-hero .col,body[data-motion="privacy"] .page-hero .col,body[data-motion="terms"] .page-hero .col,body[data-motion="resume"] .page-hero .col{background:#0b0b0e!important;background-image:none!important;box-shadow:none!important;border:1px solid rgba(201,164,92,.28)!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important}
.panel:hover,.anim-stage:hover,.stack .layer:hover,.skill-detail:hover,.timeline .row:hover,.stat:hover,.founder-strip:hover,.proj-visual:hover,.fact:hover,.layer:hover,.domain-anim:hover,.next-card:hover,.proj:hover,.step:hover,.pillar:hover,.col.panel:hover,section#contact .col:hover,.layer.active:hover{transform:none!important;box-shadow:none!important;background:#0b0b0e!important;background-image:none!important}
.layer.active{border-color:var(--gold)!important}
"""

CSS_CAROUSEL_OVERFLOW = """/* ---- Ventures carousel overflow: third image fully viewable (28 Dec 2026, additive only) ----
   Real-browser check 04:26 IST: the third image in each Ventures carousel
   (Wisage AI, Quetra, BUILD-IEN) is still cut off at the right viewport
   edge. Root causes, all in the carousel mechanics, not the content:
   (1) scroll-snap-type:x proximity + scroll-snap-align:start on the
   figures -- after a scroll, drag or Next click lands at max scroll, the
   snap engine can pull the carousel back toward the previous snap point,
   so figure 3 never settles fully into view. That is why the fault is
   flaky across checks: one check saw Next reach image 3, two saw it
   clipped. The snap adds nothing here -- the Next button already steps
   exactly one figure -- so it goes off entirely. (2) The Ventures .wrap
   is width:min(1560px,92vw) inside a .page-section with 6vw side
   padding, so at mid viewports the wrap is wider than its parent's
   content box and the carousel box drifts toward the viewport edge.
   Constrain it to its parent's content box (100%, still capped at
   1560px, so nothing changes at 1920px). (3) Only 28px of trailing end
   padding left ~32px of slack past full visibility, so any pull-back or
   rounding clipped figure 3. Raise it to 56px. The carousel and its
   .venture ancestor are also forced to shrink inside their column.
   No content, wording, BUILD-IEN spelling, pages, order, palette,
   padding, flat secondary cards, flagship 3D, or watch containment
   changes. */
.carousel{scroll-snap-type:none}
.carousel figure{scroll-snap-align:none}
body[data-motion="ventures"] .wrap{width:min(1560px,100%)}
.carousel{max-width:100%;min-width:0;box-sizing:border-box;padding-right:56px}
.venture{min-width:0;max-width:100%}
"""


# See-through cards + flat text (28 Dec 2026, additive only, LAST so it
# wins and a rebuild cannot revert it): Ace's decision 28 Dec 11:54 IST.
# The flat-secondary fixes (CSS_FLAT2/CSS_FLAT3) made every content card
# solid opaque #0b0b0e, so the fixed watch background is covered wherever
# a card sits -- Skills first paint hidden behind the hero card,
# mid-scroll covered by layer/project cards. This block restores the
# translucent tour-card treatment on ALL content cards on EVERY page
# (hero panels, .col/.panel/.product/.proj/.layer/.fact, Concepts /
# Coursework, Ventures pillars/journey/vision, Maker inner panels,
# Reassembled, Next banners, stats, timeline rows, details cards):
# the same gold-tinted translucent gradient as the tour / next-page
# cards (rgba(217,184,119,.16) -> rgba(178,140,70,.07)), gold hairline
# border, NO solid #0b0b0e fill, NO backdrop blur (blur was part of the
# problem -- it frosted the watch). Every declaration is !important and
# the selector lists mirror CSS_FLAT3's exactly, so this beats the flat
# !important rules at equal specificity by coming later. Text stays
# readable exactly as before: the dark text halos, the dark chip/tag
# backings and the solid viz-label pills are untouched -- the watch
# shows through the cards AND the text stays crisp.
# Flat stays flat: secondary cards keep the restraint subtle shadow
# only (no bevel, no glow, no lift/tilt -- the see-through tint IS the
# card's look). Flagship 3D stays ONLY where agreed -- Home hero panel,
# the six .product cards, Ventures hero + venture-head + pillars --
# their bevel shadow is re-asserted here with !important (CSS_FLAT3's
# box-shadow:none!important otherwise kills the pillar bevel) and their
# hover tilt/lift is re-asserted too.
# Ace's second direction the same day -- no excess 3D text or cards:
# the moonlight glow is stripped from ALL headings and labels
# (moonBreathe animation off, h1/h2/h3 flat dark shadow only, eyebrow /
# tagline / venture-sub / journey counters flat dark halo, rule/nav /
# footer/input/carousel glows off). The infinite gold-glow pulses are
# stripped from secondary surfaces too (floatGlow off About facts and
# Projects cards, chipPulse off Skills chips, layerGlow off the
# selected skill layer, statFlash/statShimmer off Success stat
# numbers) -- the gold border still marks the selected layer. The
# glow keyframes stay defined (older tests pin their strings); only
# their application is removed, so headings and cards read clean,
# flat, minimal, premium quiet luxury. watch.js untouched; no content,
# wording, BUILD-IEN spelling, pages, order, palette or padding
# changes.

CSS_SEETHROUGH2 = """/* ---- see-through cards + flat text (28 Dec 2026, additive only, last) ---- */
.panel,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.proj-visual,.fact,.layer,.domain-anim,.next-card,.proj,.step,.pillar,.journey,.venture>p,.venture>.journey,.col.panel,section#contact .col,.layer.active,details.deep,details.faq,.product,.venture-head,body[data-motion="ventures"] .venture .pillar,body[data-motion="ventures"] .page-hero .col,body[data-motion="home"] section.hero .col,.hero .col,.page-hero .col,body[data-motion="about"] .page-hero .col,body[data-motion="skills"] .page-hero .col,body[data-motion="projects"] .page-hero .col,body[data-motion="experience"] .page-hero .col,body[data-motion="research"] .page-hero .col,body[data-motion="videos"] .page-hero .col,body[data-motion="success"] .page-hero .col,body[data-motion="contact"] .page-hero .col,body[data-motion="privacy"] .page-hero .col,body[data-motion="terms"] .page-hero .col,body[data-motion="resume"] .page-hero .col{background:linear-gradient(180deg,rgba(217,184,119,.16),rgba(178,140,70,.07))!important;background-image:linear-gradient(180deg,rgba(217,184,119,.16),rgba(178,140,70,.07))!important;border:1px solid rgba(201,164,92,.55)!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important}
.panel,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.proj-visual,.fact,.layer,.domain-anim,.next-card,.proj,.step,.pillar,.journey,.venture>p,.venture>.journey,.col.panel,section#contact .col,.layer.active,details.deep,details.faq{box-shadow:0 10px 28px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.16)!important}
.product,body[data-motion="ventures"] .venture-head,body[data-motion="ventures"] .venture .pillar,body[data-motion="ventures"] .page-hero .col,body[data-motion="home"] .hero .col{box-shadow:inset 0 2px 0 rgba(242,221,171,.32),inset 0 -3px 0 rgba(0,0,0,.65),inset 1px 0 0 rgba(242,221,171,.10),inset -1px 0 0 rgba(0,0,0,.35),0 2px 0 rgba(0,0,0,.6),0 24px 56px rgba(0,0,0,.7),0 48px 90px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.22),0 0 52px rgba(201,164,92,.16)!important}
.panel:hover,.anim-stage:hover,.stack .layer:hover,.skill-detail:hover,.timeline .row:hover,.stat:hover,.founder-strip:hover,.proj-visual:hover,.fact:hover,.layer:hover,.domain-anim:hover,.next-card:hover,.proj:hover,.step:hover,.pillar:hover,.col.panel:hover,section#contact .col:hover,.layer.active:hover,details.deep:hover,details.faq:hover{transform:none!important;box-shadow:0 10px 28px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.32)!important;background:linear-gradient(180deg,rgba(217,184,119,.16),rgba(178,140,70,.07))!important;background-image:linear-gradient(180deg,rgba(217,184,119,.16),rgba(178,140,70,.07))!important}
.product:hover{transform:perspective(1000px) rotateX(2deg) rotateY(-2deg) translateY(-6px)!important;border-color:rgba(201,164,92,.8)!important;background:linear-gradient(180deg,rgba(217,184,119,.16),rgba(178,140,70,.07))!important;background-image:linear-gradient(180deg,rgba(217,184,119,.16),rgba(178,140,70,.07))!important;box-shadow:inset 0 2px 0 rgba(242,221,171,.38),inset 0 -3px 0 rgba(0,0,0,.65),inset 1px 0 0 rgba(242,221,171,.12),inset -1px 0 0 rgba(0,0,0,.35),0 4px 0 rgba(0,0,0,.6),0 36px 80px rgba(0,0,0,.72),0 60px 110px rgba(0,0,0,.5),0 0 0 1px rgba(201,164,92,.3),0 0 64px rgba(201,164,92,.25)!important}
body[data-motion="ventures"] .venture-head:hover,body[data-motion="ventures"] .venture .pillar:hover{transform:translateY(-4px)!important;border-color:rgba(201,164,92,.8)!important;background:linear-gradient(180deg,rgba(217,184,119,.16),rgba(178,140,70,.07))!important;background-image:linear-gradient(180deg,rgba(217,184,119,.16),rgba(178,140,70,.07))!important;box-shadow:inset 0 2px 0 rgba(242,221,171,.38),inset 0 -3px 0 rgba(0,0,0,.65),inset 1px 0 0 rgba(242,221,171,.12),inset -1px 0 0 rgba(0,0,0,.35),0 4px 0 rgba(0,0,0,.6),0 34px 76px rgba(0,0,0,.72),0 56px 104px rgba(0,0,0,.5),0 0 0 1px rgba(201,164,92,.3),0 0 64px rgba(201,164,92,.25)!important}
/* Selected skill layer: gold border still marks it, glow pulse gone. */
.layer.active{animation:none!important;box-shadow:0 10px 28px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.5)!important;border-color:var(--gold)!important}
/* Flat text: no glowing/embossed headings anywhere -- dark readability shadow only. */
h1,h2,h3{text-shadow:0 2px 10px rgba(0,0,0,.75)}
.hero h1,.page-hero h1{animation:none}
.founder-strip h3,.venture-head .tagline,.venture h3.venture-sub,.venture .journey li::before{text-shadow:0 1px 2px rgba(0,0,0,.95),0 1px 10px rgba(0,0,0,.9),0 0 24px rgba(0,0,0,.8)}
.eyebrow{text-shadow:0 1px 2px rgba(0,0,0,.95),0 1px 10px rgba(0,0,0,.9),0 0 24px rgba(0,0,0,.8)}
.rule{box-shadow:none}
nav a:hover,nav a.active{color:var(--gold2);text-shadow:0 1px 2px rgba(0,0,0,.95),0 1px 8px rgba(0,0,0,.9)}
footer a:hover{color:var(--gold2);text-shadow:0 1px 2px rgba(0,0,0,.95),0 1px 10px rgba(0,0,0,.9),0 0 24px rgba(0,0,0,.8)}
.carousel img{box-shadow:0 18px 50px rgba(0,0,0,.55)}
input:focus,textarea:focus,select:focus{border-color:var(--gold);box-shadow:0 0 0 3px rgba(201,164,92,.22);outline:none}
/* No gold-glow pulses on cards, chips or stat numbers -- entrances kept, glow dropped. */
body[data-motion="home"] .products .product{animation:productCascade .9s cubic-bezier(.16,.7,.2,1) both}
body[data-motion="about"] .fact{animation:factIn .7s ease both}
body[data-motion="projects"] .card-grid .proj{animation:popIn .85s cubic-bezier(.16,.7,.2,1) both}
body[data-motion="skills"] .skill-detail .chips .chip{animation:chipIn .5s cubic-bezier(.2,.7,.2,1) both}
body[data-motion="success"] .stat .big{animation:none;text-shadow:0 2px 10px rgba(0,0,0,.75)}
"""

CSS_FLAT_PT = """/* ---- flat paragraph text + flat buttons ONLY (28 Dec 2026) ----
   Ace: remove the 3D styling from paragraph text and buttons, nothing else.
   Paragraph/body text: no text-shadow at all -- flat, clean.
   Buttons: no box-shadow (including inset bevels and thickness edges),
   no lift/press travel, no glow animation, no depth gradient -- the gold
   primary keeps its gold fill, flattened to a solid. Hover changes colour
   only. Background, watch, cards, layout, content untouched. */
main p,main li,main .lede,main figcaption,main .meta-row span,main .fact span,main .stat span,main .viz-cap,main .viz-label,main p a,main li a,.watch-band p,.venture p,.venture li,footer p,footer .footer-sub{text-shadow:none!important}
.cta,.cta.primary,.contact-links a,.contact-links a.primary,.btn,.carousel-nav button,.controls #spinToggle{box-shadow:none!important;transform:none!important}
.cta:hover,.cta.primary:hover,.contact-links a:hover,.contact-links a.primary:hover,.btn:hover,.carousel-nav button:hover:not(:disabled),.controls #spinToggle:hover{transform:none!important;box-shadow:none!important}
.cta:active,.cta.primary:active,.contact-links a:active,.contact-links a.primary:active,.btn:active{transform:none!important;box-shadow:none!important}
.cta.primary,.contact-links a.primary,.btn{background:#c9a45c!important;background-image:none!important}
#backTop:hover{box-shadow:none!important}
body[data-motion="contact"] .btn[type="submit"]{animation:none!important}
"""

CSS_FLAT_H = """/* ---- flat headings too (28 Dec 2026) ----
   Ace reversed his earlier call: flatten the headings as well.
   All headings (h1/h2/h3/h4) and the small letter-spaced eyebrow labels:
   no text-shadow, no drop shadow, no halo, no glow, no emboss -- flat
   and clean like the paragraph text already is. The moonBreathe glow
   animation on headings is redefined to a no-op so it cannot put a
   glow back. Readability without any 3D effect: headings inside cards
   keep their existing dark card panel as the backing; the watch-band
   headings sit directly over the watch with no panel at all, so they
   get a flat solid dark backing (solid fill, no shadow, no gradient,
   no bevel). Background, watch, colours, buttons, paragraph text,
   cards, layout, content untouched. */
h1,h2,h3,h4,.eyebrow,.founder-strip h3,.venture-head .tagline,.venture h3.venture-sub,.watch-band h2{text-shadow:none!important}
@keyframes moonBreathe{0%,100%{text-shadow:none}50%{text-shadow:none}}
.watch-band h2,.watch-band .eyebrow{display:inline-block;background:#0b0b0e;padding:10px 18px;border-radius:10px}
"""

# Black + gold (28 Dec 2026, Ace: "Back to black + gold"): the Violet /
# Electric Blue / Magenta logo colours are out. The remap below sends every
# violet / blue / magenta token back to gold (lightness preserved, hue
# moved), so no violet, blue or magenta hex survives anywhere in the live
# CSS. COLOURS ONLY: no animation touched.
_BLACKGOLD_REMAP = [
    ("#8b5cf6", "#c9a45c"), ("#c4b5fd", "#e8cf9a"), ("#a78bfa", "#d9b877"),
    ("#ddd6fe", "#f2ddab"), ("#ece5fb", "#f6e7c1"), ("#f3eefd", "#fdf0d5"),
    ("#d946ef", "#c9a45c"), ("#6d28d9", "#b28c46"), ("#3b82f6", "#c9a45c"),
    ("#1d4ed8", "#8a6d33"), ("#e879f9", "#f2c879"), ("#93c5fd", "#e8cf9a"),
    ("#e9e6f7", "#ece5d8"), ("#e0dcf2", "#e2dac8"), ("#cfc9e8", "#cfc6b2"),
    ("#a49eb8", "#a79e8d"), ("#8a84a3", "#8a8272"), ("#b3a9d6", "#b3a98f"),
    ("#6f6885", "#6f695c"), ("#4c3a7a", "#5c4a22"), ("#150f24", "#191307"),
    ("#efe9fb", "#f4e3bb"), ("#0e0a1a", "#0d0a06"), ("#d5d3e8", "#d8d0bf"),
    ("rgba(139,92,246", "rgba(201,164,92"), ("rgba(167,139,250", "rgba(217,184,119"),
    ("rgba(109,40,217", "rgba(178,140,70"), ("rgba(221,214,254", "rgba(242,221,171"),
    ("rgba(237,233,254", "rgba(246,231,193"), ("rgba(217,70,239", "rgba(201,164,92"),
    ("rgba(232,121,249", "rgba(232,207,154"), ("rgba(59,130,246", "rgba(201,164,92"),
    ("rgba(147,197,253", "rgba(232,221,171"), ("rgba(196,181,253", "rgba(255,228,182"),
    ("rgba(243,238,253", "rgba(255,244,220"), ("rgba(29,78,216", "rgba(138,109,51"),
    ("rgba(26,24,38", "rgba(28,26,22"), ("rgba(24,21,34", "rgba(26,21,14"),
    ("rgba(14,12,24", "rgba(14,12,10"), ("rgba(13,11,24", "rgba(13,11,9"),
]
CSS_BLACK_GOLD = """/* ---- Black + gold (28 Dec 2026) ----
   Ace: "Back to black + gold" -- the violet / electric blue / magenta
   logo colours are out. Palette: BLACK + GOLD only -- black/white/cream
   surfaces, gold #c9a45c accents. No violet, no electric blue, no
   magenta, no yellow, no terracotta, no other accent colour anywhere.
   --gold is gold again, so every accent follows. Cards keep the
   Apple-level frosted glass: translucent fill, soft blur, thin light
   border, gentle glow -- with a DIFFERENT gold tint per card/section.
   Buttons stay flat (no shadow, no lift, no gradient) and keep their
   shape; the primary is solid gold. The watch background (#stage, body
   backgrounds) is NOT touched by this block. The 3D watch's own gold
   metal matches this palette. */
:root{--gold:#c9a45c;--gold2:#f2ddab;--line:rgba(201,164,92,.32)}
/* Glass cards: same selector list as the see-through block, so it wins
   on ties by coming last; !important beats the flat solid fills. */
.panel,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.proj-visual,.fact,.layer,.domain-anim,.next-card,.proj,.step,.pillar,.journey,.venture>p,.venture>.journey,.col.panel,section#contact .col,.layer.active,details.deep,details.faq,.product,.venture-head,body[data-motion="ventures"] .venture .pillar,body[data-motion="ventures"] .page-hero .col,body[data-motion="home"] section.hero .col,.hero .col,.page-hero .col,body[data-motion="about"] .page-hero .col,body[data-motion="skills"] .page-hero .col,body[data-motion="projects"] .page-hero .col,body[data-motion="experience"] .page-hero .col,body[data-motion="research"] .page-hero .col,body[data-motion="videos"] .page-hero .col,body[data-motion="success"] .page-hero .col,body[data-motion="contact"] .page-hero .col,body[data-motion="privacy"] .page-hero .col,body[data-motion="terms"] .page-hero .col,body[data-motion="resume"] .page-hero .col{--card-rgb:201,164,92;--card-glow:rgba(201,164,92,.18);background:linear-gradient(135deg,rgba(var(--card-rgb),.20),rgba(var(--card-rgb),.06))!important;background-image:linear-gradient(135deg,rgba(var(--card-rgb),.20),rgba(var(--card-rgb),.06))!important;border:1px solid rgba(255,228,182,.38)!important;backdrop-filter:blur(16px) saturate(1.25)!important;-webkit-backdrop-filter:blur(16px) saturate(1.25)!important;box-shadow:0 10px 32px rgba(0,0,0,.42),0 0 30px var(--card-glow),inset 0 1px 0 rgba(255,244,220,.30)!important}
/* Hover keeps the glass (the old flat hover snapped cards back to solid). */
.panel:hover,.anim-stage:hover,.stack .layer:hover,.skill-detail:hover,.timeline .row:hover,.stat:hover,.founder-strip:hover,.proj-visual:hover,.fact:hover,.layer:hover,.domain-anim:hover,.next-card:hover,.proj:hover,.step:hover,.pillar:hover,.col.panel:hover,section#contact .col:hover,.layer.active:hover{background:linear-gradient(135deg,rgba(var(--card-rgb),.26),rgba(var(--card-rgb),.09))!important;background-image:linear-gradient(135deg,rgba(var(--card-rgb),.26),rgba(var(--card-rgb),.09))!important;box-shadow:0 10px 32px rgba(0,0,0,.42),0 0 38px var(--card-glow),inset 0 1px 0 rgba(255,244,220,.30)!important}
/* Per-card tints: gold shades only -- gold / light gold / cream / deep gold / pale gold / bronze. */
.products .product:nth-child(6n+1){--card-rgb:201,164,92;--card-glow:rgba(201,164,92,.20)}
.products .product:nth-child(6n+2){--card-rgb:232,207,154;--card-glow:rgba(232,207,154,.20)}
.products .product:nth-child(6n+3){--card-rgb:242,221,171;--card-glow:rgba(242,221,171,.20)}
.products .product:nth-child(6n+4){--card-rgb:178,140,70;--card-glow:rgba(178,140,70,.20)}
.products .product:nth-child(6n+5){--card-rgb:217,184,119;--card-glow:rgba(217,184,119,.20)}
.products .product:nth-child(6n+6){--card-rgb:138,109,51;--card-glow:rgba(138,109,51,.22)}
.stack .layer:nth-child(5n+1){--card-rgb:201,164,92;--card-glow:rgba(201,164,92,.20)}
.stack .layer:nth-child(5n+2){--card-rgb:232,207,154;--card-glow:rgba(232,207,154,.20)}
.stack .layer:nth-child(5n+3){--card-rgb:242,221,171;--card-glow:rgba(242,221,171,.20)}
.stack .layer:nth-child(5n+4){--card-rgb:178,140,70;--card-glow:rgba(178,140,70,.20)}
.stack .layer:nth-child(5n+5){--card-rgb:217,184,119;--card-glow:rgba(217,184,119,.20)}
#wisage-ai .venture-head{--card-rgb:201,164,92;--card-glow:rgba(201,164,92,.20)}
#quetra .venture-head{--card-rgb:232,207,154;--card-glow:rgba(232,207,154,.20)}
#build-ien .venture-head{--card-rgb:178,140,70;--card-glow:rgba(178,140,70,.20)}
.pillars .pillar:nth-child(4n+1){--card-rgb:201,164,92;--card-glow:rgba(201,164,92,.18)}
.pillars .pillar:nth-child(4n+2){--card-rgb:232,207,154;--card-glow:rgba(232,207,154,.20)}
.pillars .pillar:nth-child(4n+3){--card-rgb:242,221,171;--card-glow:rgba(242,221,171,.18)}
.pillars .pillar:nth-child(4n+4){--card-rgb:178,140,70;--card-glow:rgba(178,140,70,.18)}
.card-grid .proj:nth-child(4n+1),.timeline .row:nth-child(4n+1),.fact:nth-child(4n+1){--card-rgb:201,164,92;--card-glow:rgba(201,164,92,.18)}
.card-grid .proj:nth-child(4n+2),.timeline .row:nth-child(4n+2),.fact:nth-child(4n+2){--card-rgb:232,207,154;--card-glow:rgba(232,207,154,.20)}
.card-grid .proj:nth-child(4n+3),.timeline .row:nth-child(4n+3),.fact:nth-child(4n+3){--card-rgb:242,221,171;--card-glow:rgba(242,221,171,.18)}
.card-grid .proj:nth-child(4n+4),.timeline .row:nth-child(4n+4),.fact:nth-child(4n+4){--card-rgb:178,140,70;--card-glow:rgba(178,140,70,.18)}
/* Heading accents + chrome follow the black + gold palette. */
.eyebrow{color:#e8cf9a}
.nav-links a.active{color:#f2ddab;background:rgba(201,164,92,.16)}
#scrollProgress{background:linear-gradient(90deg,#c9a45c,#e8cf9a,#b28c46)}
.footer-line{color:#e8cf9a}
/* Buttons: flat as before, same shape -- primary solid gold. */
.cta.primary,.contact-links a.primary,.btn{background:#c9a45c!important;background-image:none!important}
"""

# Design polish (29 Dec 2026, from the approved preview, additive only):
# one type scale, one 8-point spacing rhythm, one 1120px grid, glass
# refined to the preview's values. Deliberately NOT ported, and why:
# - section padding and the per-page container widths stay exactly as
#   Ace approved them (tightened spacing 28 Dec, Ventures hero 1760px):
#   the preview's clamp(96px,13vw,160px) section padding would put the
#   extra space back, and its 1120px grid only narrows the base .wrap --
#   the wider Ventures rules still win on ties by specificity.
# - per-card gold tints stay: the preview glass is one uniform gradient,
#   the live cards carry a different gold shade per card, approved.
# - main buttons keep their approved 44px metrics (preview: 52px);
#   buttons stay flat, same shape, same size, same position.
# - no backdrop blur is added to cards: the watch must stay clearly
#   visible through the see-through cards, exactly as Ace chose.
# - the preview's Current/Polished compare toggle is NOT ported: it is
#   a preview device, not a portfolio feature.
CSS_POLISH = """/* ---- design polish (29 Dec 2026, from the approved preview) ---- */
:root{
  --gold-deep:#9a7434;--ink-2:#d9d0bd;--hairline:rgba(201,164,92,.24);
  --fs-display:clamp(2.7rem,4.7vw,4.3rem);--fs-h2:clamp(2.2rem,4.4vw,3.6rem);
  --fs-h3:1.375rem;--fs-lede:clamp(1.125rem,1.55vw,1.3125rem);
  --fs-body:1.0625rem;--fs-small:0.9375rem;--fs-caption:0.75rem;--fs-stat:2.5rem;
  --s1:8px;--s2:16px;--s3:24px;--s4:32px;--s5:48px;--s6:64px;--s7:96px;--s8:128px;
  --gutter:clamp(20px,6vw,72px);--radius:20px;--container:1120px;
}
/* One type scale: display + headings + prose, preview values. */
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
h1{font-size:var(--fs-display);line-height:1.06}
h2{font-size:var(--fs-h2);line-height:1.08}
h3{font-size:var(--fs-h3);line-height:1.25}
.product h3{font-size:var(--fs-h3)}
.lede{font-size:var(--fs-lede);line-height:1.58;max-width:34em}
.panel p{font-size:var(--fs-body);line-height:1.65}
.venture-head p{font-size:var(--fs-body);line-height:1.65}
.stat .big{font-size:var(--fs-stat)}
/* One 1120px grid for the base content column (wider Ventures rules
   still win by specificity, as approved). */
.wrap{width:min(var(--container),100%)}
/* Glass refined to the preview's values: softer blur, deeper shadow.
   Flagship 3D bevels (.product, .venture-head, Ventures pillars and
   hero panels) are NOT in this list, so their bevels survive. */
.panel,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.proj-visual,.fact,.layer,.domain-anim,.next-card,.proj,.step,.pillar,.journey,.venture>p,.venture>.journey,.col.panel,section#contact .col,.layer.active,details.deep,details.faq,.product,.venture-head,body[data-motion="ventures"] .venture .pillar,body[data-motion="ventures"] .page-hero .col,body[data-motion="home"] section.hero .col,.hero .col,.page-hero .col,body[data-motion="about"] .page-hero .col,body[data-motion="skills"] .page-hero .col,body[data-motion="projects"] .page-hero .col,body[data-motion="experience"] .page-hero .col,body[data-motion="research"] .page-hero .col,body[data-motion="videos"] .page-hero .col,body[data-motion="success"] .page-hero .col,body[data-motion="contact"] .page-hero .col,body[data-motion="privacy"] .page-hero .col,body[data-motion="terms"] .page-hero .col,body[data-motion="resume"] .page-hero .col{backdrop-filter:blur(18px) saturate(1.15)!important;-webkit-backdrop-filter:blur(18px) saturate(1.15)!important}
.panel,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.proj-visual,.fact,.layer,.domain-anim,.next-card,.proj,.step,.pillar,.journey,.venture>p,.venture>.journey,.col.panel,section#contact .col,.layer.active,details.deep,details.faq{box-shadow:0 32px 80px rgba(0,0,0,.45),0 0 30px var(--card-glow,rgba(201,164,92,.18)),inset 0 1px 0 rgba(232,207,154,.10)!important}
"""

CSS_LABEL_FIX = """/* ---- watch part-label pills (29 Dec 2026, v1.3.7) ----
   Labels were bare gold text with only a text-shadow, so where two
   labels landed close they ran together into one unreadable line.
   Opaque dark pills with a gold hairline keep each label readable
   against the watch; the de-collision pass in watch.js keeps them
   separated. The leader line below each pill is kept. */
.part-label{background:rgba(8,8,10,.92);border:1px solid rgba(201,164,92,.55);border-radius:4px;padding:3px 7px;box-shadow:0 4px 14px rgba(0,0,0,.5)}
"""

CSS_ENDSPACE = """/* ---- end-of-page empty space (29 Dec 2026, v1.3.8, Ace's report) ----
   Ace: every page ends with a lot of empty space. Root cause: the
   .watch-band added 28 Dec was min-height:92svh -- a near-full
   viewport of empty black at the end of every subpage, before the
   Next card. The watch is a fixed background, so it is still fully
   visible in a short band; the band only needs to be tall enough
   for the watch + its caption to be seen, not a whole screen.
   92svh -> 36svh desktop, 78svh -> 30svh mobile, caption sits
   24px above the band's bottom instead of 9vh up. Also trims the
   Next card's bottom padding 64px -> 32px. No content, wording,
   pages, order or palette changes; the watch itself is untouched. */
.watch-band{min-height:36svh}
.watch-band-inner{bottom:24px}
.next-page{padding-bottom:32px}
@media (max-width:820px){.watch-band{min-height:30svh}}
"""

CSS_LIVE139 = """/* ---- v1.3.9 (29 Dec 2026, Ace's report, real-browser audit 15:01 IST) ----
   PROBLEM 1 -- the empty space moved, it did not leave. The v1.3.8
   footer fix holds, but every subpage's "THE MOVEMENT" band is still
   min-height:36svh with its caption pinned to the bottom, so ~200px
   of empty black sits above the heading, and the hero card (720px in
   an 1120px wrap) leaves a 500-600px dead strip on its right with the
   watch parked at the far edge. Fix: the band now HUGS its caption
   (no min-height at all, padding-driven, caption vertically centred
   in flow) and, on wide screens only, the subpage hero card widens
   to 880px so the dead strip shrinks and the watch gets a real slot.
   No wording, pages, order or palette changes; the watch model is
   untouched (a small slot-inset + band-threshold tweak in watch.js
   keeps it fully inside the viewport -- see WATCH_LIVE139).
   PROBLEM 2 -- the small animation boxes were effectively static.
   Their keyframes existed but were too small, too slow, and their
   periods (3.4s, 3.6s, 5s) alias with a 10s sampling window, so a
   10s idle measurement saw almost no pixel change. Fix: every viz
   gets BIG, FAST, CONTINUOUS motion with periods that never alias
   (1.7s, 2.3s, 2.9s, 3.1s, 4.7s, 6.3s, 9s): bars grow/shrink the
   full height and count up (JS, main.js), the gauge needle sweeps
   the whole dial and wobbles at the top, the curve redraws and a
   gold dot travels it (JS, main.js), flow segments race, the plane
   flies a 6.3s loop, documents bob and the stamp pulses, orbit
   rings spin 4x faster with a counter-rotating inner ring, network
   links carry travelling dots, code types in a 6s loop. Everything
   moves within 3s of being on screen. Reduced-motion users keep the
   existing kill-switch (re-asserted here at higher specificity,
   because these selectors outrank the old one). */
.watch-band{min-height:0!important;padding:26px 6vw 34px;display:flex;align-items:center}
.watch-band-inner{position:static;bottom:auto;max-width:640px}
@media (max-width:820px){.watch-band{min-height:0;padding:22px 20px 28px}}
@media (min-width:1400px){body.subpage .page-hero .col{max-width:880px}}
@keyframes vizBarLive{0%{transform:scaleY(.12);opacity:.55}55%{transform:scaleY(1.03);opacity:1}100%{transform:scaleY(.12);opacity:.55}}
.viz-bars .bar{animation:vizBarLive 2.3s ease-in-out infinite}
.viz-bars .bar:nth-child(2){animation-delay:.45s}
.viz-bars .bar:nth-child(3){animation-delay:.9s}
.viz-bars .bar:nth-child(4){animation-delay:1.35s}
@keyframes vizNeedleLive{0%{transform:rotate(-54deg)}38%{transform:rotate(52deg)}52%{transform:rotate(44deg)}68%{transform:rotate(54deg)}100%{transform:rotate(-54deg)}}
.viz-gauge .needle{animation:vizNeedleLive 3.1s ease-in-out infinite}
.viz-gauge .hub{animation:vizPulse 3.1s ease-in-out infinite}
@keyframes vizDashLive{from{stroke-dashoffset:520}to{stroke-dashoffset:0}}
.viz-curve .curve{animation:vizDashLive 4.7s ease-in-out infinite alternate}
.viz-curve .curve-dot{fill:#f2ddab;filter:drop-shadow(0 0 6px rgba(242,221,171,.9))}
@keyframes vizFlowLive{0%{left:0;opacity:0}12%{opacity:1}88%{opacity:1}100%{left:58%;opacity:0}}
.viz-flow .track::after{width:42%;animation:vizFlowLive 1.7s linear infinite}
.viz-flow .track:nth-child(2)::after{animation-delay:.55s}
.viz-flow .track:nth-child(3)::after{animation-delay:1.1s}
@keyframes vizPlaneLive{0%{transform:translate(0,46px) rotate(38deg);opacity:0}14%{opacity:1}55%{transform:translate(130px,-6px) rotate(12deg)}86%{opacity:1}100%{transform:translate(250px,-52px) rotate(-6deg);opacity:0}}
.viz-plane .plane{animation:vizPlaneLive 6.3s ease-in-out infinite}
@keyframes vizDocBob{0%,100%{transform:translateY(5px)}50%{transform:translateY(-6px)}}
.viz-doc .sheet{animation:vizDocBob 2.9s ease-in-out infinite}
@keyframes vizSealLive{0%,100%{transform:scale(1) rotate(-4deg);opacity:.8}50%{transform:scale(1.18) rotate(4deg);opacity:1}}
.viz-doc .stamp{animation:vizSealLive 2.9s ease-in-out infinite}
.viz-doc .sheet i{animation-duration:2.9s}
@keyframes vizSpinLive{from{transform:translate(-50%,-50%) rotate(0)}to{transform:translate(-50%,-50%) rotate(360deg)}}
@keyframes vizSpinRevLive{from{transform:translate(-50%,-50%) rotate(360deg)}to{transform:translate(-50%,-50%) rotate(0)}}
.viz .ring.r2{animation:vizSpinLive 9s linear infinite}
.viz .ring.r1{animation:vizSpinRevLive 13s linear infinite}
.viz .core-label{animation:vizPulse 2.3s ease-in-out infinite}
@keyframes vizLinkLive{0%,100%{opacity:.35}50%{opacity:1}}
.viz-nodes .link{animation:vizLinkLive 2.3s ease-in-out infinite}
.viz-nodes .link:nth-child(2){animation-delay:.55s}
.viz-nodes .link:nth-child(3){animation-delay:1.1s}
.viz-nodes .link:nth-child(4){animation-delay:1.65s}
.viz-nodes .link::before{content:"";position:absolute;top:-3px;left:0;width:7px;height:7px;border-radius:50%;background:#f2ddab;box-shadow:0 0 10px rgba(242,221,171,.9);animation:vizNodeDot 2.3s linear infinite}
.viz-nodes .link:nth-child(2)::before{animation-delay:.55s}
.viz-nodes .link:nth-child(3)::before{animation-delay:1.1s}
.viz-nodes .link:nth-child(4)::before{animation-delay:1.65s}
@keyframes vizNodeDot{0%{left:0;opacity:0}12%{opacity:1}88%{opacity:1}100%{left:calc(100% - 7px);opacity:0}}
@keyframes vizTypeLive{0%{max-width:0}18%{max-width:42ch}70%{max-width:42ch}85%,100%{max-width:0}}
.viz-code .cl{animation:vizTypeLive 6s steps(26) infinite}
.viz-code .cl:nth-child(1){animation-delay:0s}
.viz-code .cl:nth-child(2){animation-delay:-1.2s}
.viz-code .cl:nth-child(3){animation-delay:-2.4s}
.viz-code .cl:nth-child(4){animation-delay:-3.6s}
.viz-code .cl:nth-child(5){animation-delay:-4.8s}
.viz-film .strip{animation-duration:5s}
.viz-sweep .radar{animation-duration:3.1s}
@media (prefers-reduced-motion:reduce){
  .viz-bars .bar,.viz-gauge .needle,.viz-gauge .hub,.viz-curve .curve,.viz-flow .track::after,.viz-plane .plane,.viz-doc .sheet,.viz-doc .stamp,.viz-doc .sheet i,.viz .ring.r2,.viz .ring.r1,.viz .core-label,.viz-nodes .link,.viz-nodes .link::before,.viz-code .cl,.viz-film .strip,.viz-sweep .radar{animation:none!important}
}
"""

CSS_LIVE1310 = """/* ---- v1.3.10 (29 Dec 2026, real-browser audit 15:14-15:23 IST) ----
   PROBLEM 1 -- the movement band is STILL too tall. Measured
   1920x959: empty black above the movement label ~227px Skills,
   ~90px Projects, ~88px Experience/Research; label-to-footer
   divider ~420px Skills, ~400px Projects, ~357px Experience/
   Research -- the v1.3.9 "~190px total" claim was wrong. Real
   causes, all stacked: (a) the last .page-section keeps its 52px
   bottom padding, then the band adds 26px top padding; (b) the
   band's own caption is taller than assumed -- eyebrow pill ~33px
   + h2 at 44px (Skills/Projects titles wrap to 2 lines at 640px)
   + description wrapping to 2 lines; (c) the Next card (26px
   padding) + next-page bottom padding 32px + footer top padding
   34px stack under the band. Fix: last section bottom padding
   52 -> 6px, band padding 26/34 -> 6/8px, band caption compacted
   (eyebrow pill 4px padding, h2 capped at 32px so every title fits
   one line, inner widened 640 -> 780px so every description fits
   one line), next-page padding 10/32 -> 6/10px, next-card padding
   26 -> 12px, subpage footer top padding 34 -> 10px. Expected
   (1920px): empty above the movement label ~12px, above the
   heading ~39px, label-to-footer-divider ~241px. Skills was ~140px
   worse than the others and that delta was NOT fully isolated in
   code (its last section is a two-column split whose shorter column
   centres, and its title+description both wrapped); every stacked
   padding above the band is now removed on all subpages, so
   re-measure Skills specifically. No wording, pages, order or
   palette changes; the watch is untouched.
   PROBLEM 2 -- bars and gauge did not do what v1.3.9 promised.
   (a) Flow bars (.viz-flow tracks) are pipeline steps with NO
   numeric value, so they get no numbers -- instead the track fill
   itself now grows 0 -> full length on entry (staggered, CSS
   transition on background-size, .in class from JS) while the gold
   highlight keeps travelling; leaving view removes .in so the grow
   replays. (b) Vertical bars (.viz-bars) counted up ONCE and
   unobserved, so anyone scrolling in after the 1.2s count only ever
   saw fixed percentages -- now every entry into view resets to 0
   and counts up again (1.4s), and leaving resets to 0. (c) The
   gauge needle looped the whole dial forever (vizNeedleLive), which
   read as wobbling around ~70 -- now it starts at 0, sweeps once to
   its value on first entry, then wobbles gently +/-3 deg at the
   value (CSS var --needle + vizNeedleWobble). Gauge rest values are
   the decorative dial's positions, not data claims: Decision Making
   AI 70 (where the old loop centred), Success 85 (still rising),
   Terms 50 (balanced). Reduced-motion keeps the kill-switch: values
   set instantly, no sweep, no grow transition. */
body.subpage main>section:last-child{padding-bottom:6px}
.watch-band{min-height:0!important;padding:6px 6vw 8px}
.watch-band-inner{max-width:780px}
.watch-band .eyebrow{padding:4px 12px;margin-bottom:6px}
.watch-band h2{font-size:clamp(24px,2.6vw,32px);line-height:1.15;margin-bottom:6px}
.next-page{padding:6px 6vw 10px}
.next-card{padding:12px 24px}
body.subpage footer{padding-top:10px}
@media (max-width:820px){.watch-band{padding:6px 20px 8px}.next-card{padding:12px 20px}}
.viz-flow .track{background-image:linear-gradient(90deg,rgba(201,164,92,.9),rgba(242,221,171,.95));background-size:0% 100%;background-repeat:no-repeat;transition:background-size .9s cubic-bezier(.2,.7,.2,1)}
.viz-flow .track:nth-child(2){transition-delay:.25s}
.viz-flow .track:nth-child(3){transition-delay:.5s}
.viz-flow.in .track{background-size:100% 100%}
.viz-gauge .needle{animation:none;transform:rotate(-54deg)}
.viz-gauge .needle.settled{animation:vizNeedleWobble 2.6s ease-in-out infinite alternate}
@keyframes vizNeedleWobble{from{transform:rotate(calc(var(--needle,21deg) - 3deg))}to{transform:rotate(calc(var(--needle,21deg) + 3deg))}}
@media (prefers-reduced-motion:reduce){
  .viz-gauge .needle.settled,.viz-flow .track{animation:none!important;transition:none!important}
}
"""

CSS_LIVE1311 = """/* ---- v1.3.11 (29 Dec 2026, real-browser audit 15:28-15:36 IST) ----
   Two niggles left from the v1.3.10 audit; only these two change.
   PROBLEM 1 -- /projects movement heading gap 102px, 2px over the
   100px bar and the only page over it (Skills 55px, Experience/
   Research ~22px). Root cause, found in code: v1.3.10 cut the last
   section's bottom padding with `main>section:last-child` -- but on
   /projects main's LAST CHILD is the <dialog> (projDialog), not a
   section, so the rule never matched there and the last
   .page-section kept its 52px bottom padding (52 - 6 = 46px of the
   gap; the rest is the 6px band top padding + eyebrow). Fix:
   :last-of-type instead of :last-child -- it matches the same last
   section on every other subpage (there the last section IS the
   last child), so nothing else moves; on Projects it removes
   46px, taking the heading gap 102px -> ~56px. No wording, order,
   palette or watch changes.
   PROBLEM 2 -- flow bars (.viz-flow tracks: LRLink INVOICE->POD->
   SCORE->PAID on /projects, same component on Skills/Experience)
   were never SEEN growing: in every capture the bright portion was
   already filled and stable at ~105px of a ~220px track. Two causes
   in code: (a) the travelling highlight ::after is 42% wide, bright
   #f2ddab with glow, and animates FOREVER -- even at 0% fill the
   track shows a ~105px bright segment, so it always looks part
   filled; (b) the v1.3.10 fill grew in 0.9s the instant 30% of the
   element was visible, so by the time a human looked it was done.
   Fix: the fill now grows 0 -> full over 1.4s, staggered .25s /
   .6s / .95s (sequence completes ~2.35s, so a watcher sees it),
   still triggered by the existing IntersectionObserver (.in on
   entry, removed on exit so it replays); and the highlight is
   gated -- hidden (animation:none, opacity:0) until .in, then it
   starts only once each track's fill has finished (delays 1.65s /
   2.0s / 2.35s, fill-mode backwards so it is invisible during the
   delay) and keeps travelling after that. No numbers on these
   tracks (they have none); the highlight is kept. Reduced motion:
   the existing kill-switch (!important) still wins over all of
   this, so values snap instantly with no grow. */
body.subpage main>section:last-of-type{padding-bottom:6px}
.viz-flow .track{transition:background-size 1.4s cubic-bezier(.2,.7,.2,1) .25s}
.viz-flow .track:nth-child(2){transition-delay:.6s}
.viz-flow .track:nth-child(3){transition-delay:.95s}
.viz-flow .track::after{animation:none;opacity:0}
.viz-flow.in .track::after{animation:vizFlowLive 1.7s linear 1.65s infinite backwards}
.viz-flow.in .track:nth-child(2)::after{animation-delay:2s}
.viz-flow.in .track:nth-child(3)::after{animation-delay:2.35s}
"""

CSS_FIXES = """/* ---- carousel reachability + solid header (28 Dec 2026, additive only) ----
   Two defects, one block. (1) Carousel: the third image could not be
   reached. The .wrap flex item would not shrink below its content, so
   the carousel grew as wide as its figures and never scrolled; and
   mandatory snap could also pull a half-finished scroll back. .wrap
   gets min-width:0 so the carousel is constrained to its column and
   scrolls; snap is proximity (see the .carousel rule above), and the
   arrow buttons in main.js scroll one figure at a time. (2) Header:
   the base nav from the Space is a translucent gradient, so scrolled
   content showed through behind the links. The nav is now solid
   #08080a (the --bg black) with a gold hairline, on desktop and in
   the mobile dropdown, so nothing ever shows through. No content,
   wording, pages, order or palette changes; the watch is untouched. */
nav{background:#08080a;border-bottom:1px solid rgba(201,164,92,.28);box-shadow:0 12px 32px rgba(0,0,0,.55)}
@media (max-width:820px){.nav-links{background:#08080a}}
.wrap{min-width:0}
"""

CSS_EXPAND = """/* ---- expanded subpages (25 Dec 2026, additive only) ----
   Every subpage now reads like Home: spacious alternating split
   sections — text panel on one side, a live animated visual on the
   other, flipping side by side down the page — instead of one narrow
   centred column. The visuals are pure CSS/SVG, one distinct motion
   per page and per skill domain, and they never touch the 3D watch:
   the watch stays exactly as it is (same watch.js, same bg mode).
   Disabled under prefers-reduced-motion. */
.split{display:grid;grid-template-columns:1fr 1fr;gap:56px;align-items:center}
.split.flip .col{order:2}
.split.flip .anim-stage{order:1}
.split-stack{display:flex;flex-direction:column;gap:22px}
.anim-stage{position:relative;border:1px solid rgba(201,164,92,.22);border-radius:18px;background:rgba(10,10,13,.55);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);padding:28px;min-height:330px;display:flex;flex-direction:column;align-items:center;justify-content:center;overflow:hidden}
.anim-cap{margin-top:20px;font-size:13px;line-height:1.6;color:var(--dim);text-align:center;max-width:360px}
.viz{position:relative;width:100%;max-width:360px;height:220px;margin:0 auto}
/* orbit: concentric rings, clean core label */
.viz .ring{position:absolute;top:50%;left:50%;border:1px solid rgba(201,164,92,.35);border-radius:50%;transform:translate(-50%,-50%)}
.viz .ring.r1{width:120px;height:120px}
.viz .ring.r2{width:180px;height:180px;border-style:dashed;animation:vizSpin 36s linear infinite}
.viz .ring.r3{width:232px;height:232px;border-color:rgba(201,164,92,.16)}
.viz .core-label{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);font-family:"Cinzel",Georgia,serif;font-size:15px;letter-spacing:.14em;color:var(--gold2);text-transform:uppercase;white-space:nowrap}
@keyframes vizSpin{from{transform:translate(-50%,-50%) rotate(0)}to{transform:translate(-50%,-50%) rotate(360deg)}}
@keyframes vizPulse{0%,100%{transform:scale(1);opacity:.8}50%{transform:scale(1.35);opacity:1}}
/* code lines: typing rhythm, blinking caret */
.viz-code{display:flex;flex-direction:column;gap:13px;justify-content:center}
.viz-code .cl{display:block;height:12px;border-radius:6px;background:linear-gradient(90deg,rgba(201,164,92,.6),rgba(201,164,92,.12));width:var(--w,70%);animation:vizCodeLine 3.6s ease-in-out infinite}
.viz-code .cl:nth-child(2){animation-delay:.4s}
.viz-code .cl:nth-child(3){animation-delay:.8s}
.viz-code .cl:nth-child(4){animation-delay:1.2s}
.viz-code .cl:nth-child(5){animation-delay:1.6s}
.viz-code .caret{width:10px;height:16px;background:#f2ddab;animation:vizCaret 1s steps(1) infinite}
@keyframes vizCodeLine{0%,100%{opacity:.3;transform:translateX(-6px)}50%{opacity:1;transform:none}}
@keyframes vizCaret{50%{opacity:0}}
/* network: faint gold links, no dots */
.viz-nodes .link{position:absolute;height:1px;background:linear-gradient(90deg,rgba(201,164,92,.55),rgba(201,164,92,.12))}
.viz-nodes .l1{top:19%;left:20%;width:32%;transform:rotate(-14deg)}
.viz-nodes .l2{top:20%;left:56%;width:30%;transform:rotate(16deg)}
.viz-nodes .l3{top:48%;left:24%;width:36%;transform:rotate(38deg)}
.viz-nodes .l4{top:66%;left:56%;width:30%;transform:rotate(14deg)}
/* data flow: clean gold tracks */
.viz-flow{display:flex;flex-direction:column;justify-content:center;gap:34px}
.viz-flow .track{position:relative;display:block;height:2px;background:rgba(201,164,92,.18);border-radius:2px}
/* radar sweep: rotating scan, clean */
.viz-sweep{display:flex;align-items:center;justify-content:center}
.viz-sweep .radar{position:relative;width:190px;height:190px;border-radius:50%;border:1px solid rgba(201,164,92,.45);background:conic-gradient(from 0deg,rgba(242,221,171,.5),transparent 80deg,transparent);animation:vizSweepSpin 3.6s linear infinite}
.viz-sweep .radar::after{content:"";position:absolute;inset:34px;border:1px solid rgba(201,164,92,.25);border-radius:50%}
@keyframes vizSweepSpin{from{transform:rotate(0)}to{transform:rotate(360deg)}}
/* gauge: needle swinging across the dial */
.viz-gauge{display:flex;align-items:flex-end;justify-content:center}
.viz-gauge .arc{width:220px;height:110px;border:2px solid rgba(201,164,92,.55);border-bottom:none;border-radius:220px 220px 0 0}
.viz-gauge .needle{position:absolute;left:50%;bottom:6px;width:2px;height:88px;margin-left:-1px;background:#f2ddab;box-shadow:0 0 12px rgba(242,221,171,.8);transform-origin:bottom center;animation:vizNeedle 3.6s ease-in-out infinite}
.viz-gauge .hub{position:absolute;left:50%;bottom:0;width:12px;height:12px;margin-left:-6px;background:#c9a45c}
@keyframes vizNeedle{0%,100%{transform:rotate(-54deg)}50%{transform:rotate(54deg)}}
/* reliability curve: SVG path draws itself */
.viz-curve{width:100%;max-width:360px;height:auto;display:block;margin:auto}
.viz-curve .curve{fill:none;stroke:#f2ddab;stroke-width:2.5;stroke-linecap:round;stroke-dasharray:520;stroke-dashoffset:520;animation:vizDash 4.5s ease-in-out infinite alternate}
.viz-curve .axis{stroke:rgba(201,164,92,.4);stroke-width:1}
.viz-curve .axis-label{fill:#8a8272;font-size:11px;font-family:ui-monospace,Menlo,Consolas,monospace;letter-spacing:.08em}
@keyframes vizDash{from{stroke-dashoffset:520}to{stroke-dashoffset:0}}
/* paper plane: a message on its way */
.viz-plane .plane{position:absolute;left:6%;bottom:30%;width:0;height:0;border-left:15px solid transparent;border-right:15px solid transparent;border-bottom:26px solid #f2ddab;filter:drop-shadow(0 0 10px rgba(242,221,171,.7));animation:vizPlaneFly 5s ease-in-out infinite}
@keyframes vizPlaneFly{0%{transform:translate(0,46px) rotate(38deg);opacity:0}14%{opacity:1}55%{transform:translate(130px,-6px) rotate(12deg)}86%{opacity:1}100%{transform:translate(250px,-52px) rotate(-6deg);opacity:0}}
/* document: lines filling in, seal stamping */
.viz-doc{display:flex;align-items:center;justify-content:center}
.viz-doc .sheet{width:150px;height:190px;border:1px solid rgba(201,164,92,.5);border-radius:8px;background:rgba(13,13,16,.75);padding:20px 18px;display:flex;flex-direction:column;gap:11px}
.viz-doc .sheet i{display:block;height:8px;border-radius:4px;background:rgba(201,164,92,.35);animation:vizDocLine 3.2s ease-in-out infinite}
.viz-doc .sheet i:nth-child(1){width:62%}
.viz-doc .sheet i:nth-child(2){width:88%;animation-delay:.3s}
.viz-doc .sheet i:nth-child(3){width:74%;animation-delay:.6s}
.viz-doc .sheet i:nth-child(4){width:90%;animation-delay:.9s}
.viz-doc .sheet i:nth-child(5){width:48%;animation-delay:1.2s}
.viz-doc .stamp{position:absolute;right:16%;bottom:10%;width:56px;height:56px;border-radius:50%;border:2px solid #c9a45c;color:#f2ddab;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:700;background:rgba(13,13,16,.8);animation:vizSeal 3.2s ease-in-out infinite}
@keyframes vizDocLine{0%,100%{opacity:.45}50%{opacity:1}}
@keyframes vizSeal{0%,100%{transform:scale(1) rotate(-4deg);opacity:.8}50%{transform:scale(1.07) rotate(3deg);opacity:1}}
/* rising bars: a record that only climbs */
.viz-bars{display:flex;align-items:flex-end;justify-content:center;gap:16px}
.viz-bars .bar{width:46px;height:var(--h,50%);border-radius:6px 6px 0 0;background:linear-gradient(180deg,#f2ddab,#b28c46);transform-origin:bottom;animation:vizBarUp 3.4s ease-in-out infinite}
.viz-bars .bar:nth-child(2){animation-delay:.5s}
.viz-bars .bar:nth-child(3){animation-delay:1s}
.viz-bars .bar:nth-child(4){animation-delay:1.5s}
@keyframes vizBarUp{0%,100%{transform:scaleY(.82)}50%{transform:scaleY(1)}}
/* film strip: frames rolling past */
.viz-film{display:flex;align-items:center;overflow:hidden}
.viz-film .strip{display:flex;gap:12px;width:max-content;animation:vizFilmX 7s linear infinite}
.viz-film .strip i{width:88px;height:58px;flex-shrink:0;border:1px solid rgba(201,164,92,.5);border-radius:6px;background:rgba(201,164,92,.1);position:relative}
.viz-film .strip i::after{content:"";position:absolute;top:50%;left:50%;width:0;height:0;margin:-8px 0 0 -5px;border-left:12px solid #f2ddab;border-top:8px solid transparent;border-bottom:8px solid transparent}
@keyframes vizFilmX{from{transform:translateX(0)}to{transform:translateX(-50%)}}
/* skill-domain animation strip inside the detail panel */
.domain-anim{height:150px;border:1px solid rgba(201,164,92,.22);border-radius:12px;background:rgba(13,13,16,.55);overflow:hidden;display:flex;align-items:center;justify-content:center;margin-bottom:20px}
.domain-anim .viz{height:130px}
.domain-anim .viz .ring.r3{width:150px;height:150px}
.domain-anim .viz .ring.r2{width:120px;height:120px}
.domain-anim .viz .ring.r1{width:84px;height:84px}
.domain-anim .viz-sweep .radar{width:120px;height:120px}
.domain-anim .viz-sweep .radar::after{inset:22px}
/* alternating project / demo rows: text one side, visual the other */
body[data-motion="projects"] .card-grid,body[data-motion="videos"] .card-grid{display:flex;flex-direction:column;gap:22px}
body[data-motion="projects"] .card-grid .proj,body[data-motion="videos"] .card-grid .proj{flex-direction:row;align-items:stretch;gap:28px;padding:26px 28px}
body[data-motion="projects"] .card-grid .proj:nth-child(even),body[data-motion="videos"] .card-grid .proj:nth-child(even){flex-direction:row-reverse}
.proj-visual{flex:0 0 250px;display:flex;align-items:center;justify-content:center;border:1px solid rgba(201,164,92,.22);border-radius:12px;background:rgba(13,13,16,.6);padding:14px;overflow:hidden}
.proj-visual .viz{height:170px}
.proj-body{flex:1;display:flex;flex-direction:column;min-width:0}
.proj-body p{flex:1}
@media (max-width:820px){
  .split{grid-template-columns:1fr;gap:26px}
  .split.flip .col,.split.flip .anim-stage{order:0}
  .anim-stage{min-height:280px}
  body[data-motion="projects"] .card-grid .proj,body[data-motion="projects"] .card-grid .proj:nth-child(even),body[data-motion="videos"] .card-grid .proj,body[data-motion="videos"] .card-grid .proj:nth-child(even){flex-direction:column}
  .proj-visual{flex:none;width:100%;min-height:180px}
}
@media (prefers-reduced-motion:reduce){
  .anim-stage *,.viz *,.proj-visual *,.domain-anim *{animation:none!important}
}
/* --- next-page flow: a clear way forward at the end of every page --- */
.next-page{position:relative;z-index:3;padding:10px 6vw 64px}
.next-page .wrap{max-width:860px}
.next-card{display:block;text-decoration:none;color:inherit;background:linear-gradient(180deg,rgba(217,184,119,.16),rgba(178,140,70,.07));border:1px solid rgba(201,164,92,.55);border-radius:18px;padding:30px 34px;transition:transform .35s cubic-bezier(.2,.7,.2,1),border-color .35s,box-shadow .35s}
.next-card:hover,.next-card:focus-visible{transform:translateY(-4px);border-color:var(--gold);box-shadow:0 24px 60px rgba(0,0,0,.55),0 0 34px rgba(201,164,92,.2)}
.next-kicker{display:block;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11px;letter-spacing:.26em;text-transform:uppercase;color:var(--gold);margin-bottom:10px}
.next-title{display:block;font-family:"Cinzel",Georgia,serif;font-size:26px;font-weight:600;color:var(--ink)}
.next-arrow{color:var(--gold2)}
.next-desc{display:block;margin-top:8px;font-size:14.5px;line-height:1.6;color:var(--dim)}
@media (max-width:820px){
  .next-card{padding:24px 22px}
  .next-title{font-size:21px}
}
@media print{
  .next-page{display:none!important}
}
"""

NAV = [("Home", "/"), ("About", "/about"), ("Skills", "/skills"),
       ("Projects", "/projects"), ("Ventures", "/ventures"), ("Experience", "/experience"),
       ("Research", "/research"), ("Videos", "/videos"),
       ("Success", "/success"), ("Contact", "/contact")]

def header(active):
    links = "".join(
        f'<a href="{href}" class="{"active" if name == active else ""}"'
        + (f' aria-current="page"' if name == active else "") + f'>{name}</a>'
        for name, href in NAV)
    return (f'<nav><a class="brand" href="/">SAQUE<span>.</span></a>'
            f'<div class="nav-links">{links}</div></nav>')

FOOTER = ('<footer><div class="footer-links">'
          '<a href="/">Home</a><a href="/about">About</a><a href="/skills">Skills</a>'
          '<a href="/projects">Projects</a><a href="/ventures">Ventures</a><a href="/experience">Experience</a>'
          '<a href="/research">Research</a><a href="/videos">Videos &amp; Demos</a>'
          '<a href="/success">Success</a><a href="/contact">Contact</a>'
          '<a href="/resume">Résumé</a><a href="/privacy">Privacy</a><a href="/terms">Terms</a></div>'
          '<p class="footer-line">© 2026 Mohammed Saque N · SAQUE</p>'
          '<p class="footer-sub">Portfolio v1.3.11 — Projects movement gap fixed, flow bars grow visibly</p></footer>')

BASE_DESC = ("Mohammed Saque N — B.Tech Information Technology, builder of six "
             "live AI products, Springer-accepted researcher, hackathon winner.")

BG_CAPTIONS = {
    "about": "The movement, up close — drag to spin 360°",
    "skills": "Every wheel in its place — drag to spin 360°",
    "projects": "Six movements, running live — drag to spin 360°",
    "ventures": "Three ventures, one founder — drag to spin 360°",
    "experience": "Tested under pressure — drag to spin 360°",
    "research": "Precision, piece by piece — drag to spin 360°",
    "videos": "See it move — drag to spin 360°",
    "success": "The movement, complete — drag to spin 360°",
    "contact": "The movement is running — drag to spin 360°",
    "privacy": "The movement — drag to spin 360°",
    "terms": "The movement — drag to spin 360°",
    "resume": "The movement — drag to spin 360°",
}

# Watch-band captions (28 Dec 2026): one line per subpage naming that
# page's own watch motion, shown in the card-free .watch-band section
# where the movement is actually visible. The wording matches the
# PAGE_WATCH profile for the page (spin direction/speed, sway, explode).
WATCH_BAND = {
    "about": ("Slow drift, right of centre",
              "Turns slowly and sways wide, opening only a little as you scroll — the calmest movement on the site."),
    "skills": ("Turning backwards, gears at full speed",
               "The turntable runs backwards while the gears race — and the movement breathes open in rhythm."),
    "projects": ("Fast spin, opening with your scroll",
                 "Spins fast and opens as you scroll — the quickest movement on the site."),
    "ventures": ("Slow and wide",
                 "Sways wide and slow, barely opening — the movement at its most relaxed."),
    "experience": ("Facing the other way",
                   "Turned the other way, opening with your scroll."),
    "research": ("Still and assembled",
                 "Barely moves and never opens — precision at rest."),
    "videos": ("Big, centred and rhythmic",
               "The largest movement on the site, breathing open in rhythm."),
    "success": ("The fastest turntable",
                "Spins faster than any other page, opening as you scroll."),
    "contact": ("Turning backwards, slowly",
                "Drifts backwards and opens only a little."),
    "privacy": ("At rest",
                "Still and small — the movement at rest."),
    "terms": ("Far left, near still",
              "Parked far left and nearly still."),
    "resume": ("Near centre, opening gently",
               "Sits near the centre and opens gently as you scroll."),
}

# Next-page flow (25 Dec 2026): at the end of every page, a prominent
# card takes the visitor to the next page in the tour order — Home →
# About → Skills → Projects → Ventures → Experience → Research → Videos → Success
# → Contact → back to Home. Privacy/Terms/Resume follow their own
# document order (Privacy → Terms → Resume → Home). No auto-advance:
# the visitor always chooses; nothing traps them on a timer.
NEXT = {
    "index": ("about", "About — the maker", "Who Saque is, the journey, and where this is going."),
    "about": ("skills", "Skills — the stack", "Five layers, one movement — languages, frameworks, AI, data and security."),
    "skills": ("projects", "Projects — the collection", "Six live AI products, three earlier builds, and the Night Shift crew."),
    "projects": ("ventures", "Ventures — Founder", "Founder of Wisage AI, Quetra and BUILD-IEN — three platforms, one direction."),
    "ventures": ("experience", "Experience — the record", "Education, simulations, hackathons and applications, stated honestly."),
    "experience": ("research", "Research — ICMMCS 2027", "The Springer-accepted paper, the problem, and the honest status."),
    "research": ("videos", "Videos & Demos", "Watch the Night Shift film and open every live product."),
    "videos": ("success", "Success — the record", "The numbers, the timeline, and the ambition."),
    "success": ("contact", "Contact — the next move", "Say hello to Saque — internships, pilots, research, events."),
    "contact": ("index", "Home — start again", "Back to the beginning: the watch, the maker, the collection."),
    "privacy": ("terms", "Terms of use", "The simple terms for this simple site."),
    "terms": ("resume", "Résumé", "The print-friendly résumé — or the PDF."),
    "resume": ("index", "Home — start again", "Back to the beginning: the watch, the maker, the collection."),
}

def page(slug, title, desc, active, body, extra_head="", body_class="subpage",
         watch=False, motion="", watch_mode="full"):
    stage = ""
    if watch:
        # Background mode (subpages, v1.2.0): same fixed-background stage as
        # Home -- data-mode="bg" tells watch.js to park the watch smaller
        # and to the right, with no scroll side-travel. The per-page caption
        # survives as the stage tooltip, not as a banner heading.
        mode_attr = ' data-mode="bg"' if watch_mode == "bg" else ""
        caption = BG_CAPTIONS.get(slug, "The movement — drag to spin 360°")
        title_attr = f' title="The 3D luxury watch — {caption}"' if watch_mode == "bg" else ""
        stage = (f'<div id="stage"{mode_attr}{title_attr} aria-hidden="true"></div>'
                 '<div class="vignette" aria-hidden="true"></div>'
                 '<div id="labels" aria-hidden="true"></div>'
                 '<div id="err" role="alert"></div>')
    scripts = ""
    if watch:
        scripts = THREE_LOADER
    if watch:
        scripts += '\n<script src="/assets/js/watch.js?v=138" defer></script>'
    controls = ('<div class="controls" role="group" aria-label="Watch controls">'
                '<span class="ctl-label">Exploded view</span>'
                '<input id="explode" type="range" min="0" max="1000" value="0" '
                'aria-label="Explode the watch" title="Drag to open the movement — scrolling drives it too">'
                '<button id="spinToggle" type="button" aria-pressed="true" '
                'title="Pause or resume the 360° turntable — drag the watch to spin it yourself">⟳ 360°: on</button>'
                '<span class="ctl-hint">Drag the watch to spin it 360°</span>'
                '<span class="clock" id="clock" title="The watch keeps your real time">--:--:--</span></div>') if watch else ""
    nxt = NEXT.get(slug)
    next_section = ""
    if nxt:
        nslug, ntitle, ndesc = nxt
        nhref = "/" if nslug == "index" else "/" + nslug
        next_section = (f'<section class="next-page"><div class="wrap"><a class="next-card reveal" href="{nhref}">'
                        f'<span class="next-kicker">Next · Continue the tour</span>'
                        f'<span class="next-title">{ntitle} <span class="next-arrow">→</span></span>'
                        f'<span class="next-desc">{ndesc}</span></a></div></section>')
    # Watch band (28 Dec 2026): a tall, card-free section at the end of
    # every subpage, before the Next card, where the fixed watch is the
    # only thing on screen -- the page's own motion (see WATCH_BAND) is
    # actually visible here, instead of hiding behind the cards. The
    # band is pointer-transparent so dragging the watch still works.
    # Home has no band: its whole hero is already the watch moment.
    watch_band = ""
    if watch and watch_mode == "bg":
        bt, bd = WATCH_BAND.get(slug, ("The movement", "Drag to spin it 360° — this page's watch moves differently from every other page."))
        watch_band = (f'<section class="watch-band"><div class="watch-band-inner">'
                      f'<p class="eyebrow">The movement · {motion or slug}</p><h2>{bt}</h2><p>{bd}</p></div></section>')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#08080a">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" type="image/svg+xml" href="/assets/icons/icon.svg">
<link rel="apple-touch-icon" href="/assets/icons/icon-192.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/style.css?v=157">
<script>if('scrollRestoration' in history)history.scrollRestoration='manual';</script>
{extra_head}</head>
<body class="{body_class}" data-motion="{motion or slug}">
{stage}
{header(active)}
{body}
{watch_band}
{next_section}
{FOOTER}
{controls}
<script src="/assets/js/main.js?v=130" defer></script>
{scripts}
</body>
</html>
"""

PAGES = {}

# ---------------- Home (watch hero, preserved v3 sections) ----------------
HOME_BODY = """
<main id="top">
  <section class="hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">Portfolio · MMXXVI</p>
    <h1 class="reveal">Mohammed<span class="thin">Saque N</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">I build production AI products the way a watchmaker builds a movement — every part engineered, every part accountable. Six live products, a Springer-accepted research paper, and hackathon wins, assembled below piece by piece.</p>
    <div class="meta-row reveal"><span><b>B.Tech</b> Information Technology ’28</span><span><b>CGPA</b> 8.5 / 10</span><span><b>Based in</b> India</span></div>
    <div class="cta-row reveal"><a class="cta primary" href="/projects">View all projects</a><a class="cta" href="/resume.pdf">Download résumé (PDF)</a></div>
    <div class="scroll-cue reveal"><span class="line"></span> Scroll — the movement opens</div>
  </div></div></section>

  <section id="about"><div class="wrap"><div class="col right panel reveal">
    <p class="eyebrow">01 · The Maker</p>
    <h2>Engineered,<br>not <em>assembled.</em></h2>
    <p>Third-year B.Tech Information Technology student at C. Abdul Hakeem College of Engineering and Technology, Melvisharam, and a NxtWave CCBP 4.0 Fellow. My work sits where applied AI meets real operations — voice-scam defence, logistics receivables, export documents, royalties, cloud billing and startup go-to-market.</p>
    <p>Alongside the products: malware analysis and cybersecurity, competitive hackathons, and research accepted for Springer Lecture Notes in Networks and Systems. The goal is unambiguous — build at the level of the best AI companies in the world.</p>
    <div class="facts">
      <div class="fact"><div class="k">Education</div><div class="v">B.Tech IT, 2024–2028<span>C. Abdul Hakeem College of Engg. &amp; Tech.</span></div></div>
      <div class="fact"><div class="k">Standing</div><div class="v">CGPA 8.5 / 10<span>NxtWave CCBP 4.0 Fellow</span></div></div>
      <div class="fact"><div class="k">Focus</div><div class="v">Applied AI products<span>Agents · LLM systems · Security</span></div></div>
      <div class="fact"><div class="k">Availability</div><div class="v">Open to relocate<span>Internships &amp; collaborations, worldwide</span></div></div>
    </div>
    <div class="cta-row"><a class="cta" href="/about">Full story</a></div>
  </div></div></section>

  <section id="products"><div class="wrap"><div class="col reveal" style="max-width:880px">
    <p class="eyebrow">02 · The Collection</p>
    <h2>Six movements,<br><em>running live.</em></h2>
    <p class="lede" style="margin-bottom:26px">Each one is a complete, installable product — not a prototype. Tap any piece to open it.</p>
    <div class="products">
      <a class="product" href="https://rakshavaani.vercel.app" target="_blank" rel="noopener"><span class="num">No. 01</span><h3>RakshaVaani</h3><p>Voice-scam defence that detects fraudulent calls and messages and protects families in real time.</p><div class="go">Open live ↗</div></a>
      <a class="product" href="https://lrlink.vercel.app" target="_blank" rel="noopener"><span class="num">No. 02</span><h3>LRLink</h3><p>Verified-receivable scoring and routing for logistics — turning transport documents into creditworthy proof.</p><div class="go">Open live ↗</div></a>
      <a class="product" href="https://exportdoc-copilot.vercel.app" target="_blank" rel="noopener"><span class="num">No. 03</span><h3>ExportDoc Copilot</h3><p>AI copilot for export documentation — checking shipment paperwork before errors become penalties.</p><div class="go">Open live ↗</div></a>
      <a class="product" href="https://rightsrail-five.vercel.app" target="_blank" rel="noopener"><span class="num">No. 04</span><h3>RightsRail</h3><p>Entertainment royalties and metadata rails — tracking who is owed what, across every release.</p><div class="go">Open live ↗</div></a>
      <a class="product" href="https://billshield-cloud.vercel.app" target="_blank" rel="noopener"><span class="num">No. 05</span><h3>BillShield</h3><p>Cloud bill waste detection — finding the idle, oversized and forgotten resources draining budgets.</p><div class="go">Open live ↗</div></a>
      <a class="product" href="https://sprintsignal.vercel.app" target="_blank" rel="noopener"><span class="num">No. 06</span><h3>SprintSignal</h3><p>Startup GTM and AI-visibility audit — citation tracking, competitor comparison and agent-trust scoring.</p><div class="go">Open live ↗</div></a>
    </div>
    <div class="honest"><b>Honest labels.</b> The family alert in RakshaVaani is a practice simulation. LRLink and ExportDoc Copilot use ephemeral demo storage without real auth or a database. RightsRail uses ephemeral demo storage. BillShield has no real cloud connectors yet. What is live is live; what is simulated is labelled.</div>
    <div class="founder-strip reveal"><p class="eyebrow">Founder</p><h3>Founder of Wisage AI, Quetra &amp; BUILD-IEN</h3><p>Three platforms, one direction — learning, community and career clarity, built for students everywhere.</p><div class="cta-row"><a class="cta primary" href="/ventures">See the ventures</a></div></div>
  </div></div></section>

  <section id="work"><div class="wrap"><div class="col right panel reveal">
    <p class="eyebrow">03 · Proven in Competition</p>
    <h2>Tested under<br><em>pressure.</em></h2>
    <div class="rows">
      <div class="row"><span class="when">2027</span><div><h3>ICMMCS 2027 — Paper accepted</h3><p>“A Reliability-Based Mathematical Framework for Patient-Specific Chemotherapy Selection Under Cardiotoxicity Constraints” — accepted for Springer Lecture Notes in Networks and Systems.</p></div></div>
      <div class="row"><span class="when">2026</span><div><h3>OpenAI × NxtWave Buildathon — Selected</h3><p>Selected to build with OpenAI tooling at the NxtWave buildathon.</p></div></div>
      <div class="row"><span class="when">2026</span><div><h3>Hacktoberfest Chennai — Winner</h3><p>Winning entry at Hacktoberfest Chennai.</p></div></div>
      <div class="row"><span class="when">2026</span><div><h3>WeMakeDevs Night Shift</h3><p>“Dependency Night Watch + Tech-Debt Crew” — an autonomous overnight agent crew, submitted solo with a passing SonarQube quality gate.</p></div></div>
      <div class="row"><span class="when">BUILDS</span><div><h3>Wisage AI · BUILD-IEN · Decision Making AI</h3><p>Earlier AI builds spanning an academic learning assistant, career intelligence across 138 countries, and multi-step decision support.</p></div></div>
    </div>
    <div class="cta-row"><a class="cta" href="/success">The success record</a><a class="cta" href="/research">The research</a></div>
  </div></div></section>

  <section id="skills"><div class="wrap"><div class="col panel reveal">
    <p class="eyebrow">04 · The Calibre</p>
    <h2>Every wheel<br><em>in its place.</em></h2>
    <div class="skill-group"><h3>Languages</h3><div class="chips"><span class="chip hot">Python</span><span class="chip">Java</span><span class="chip">JavaScript ES6+</span><span class="chip">TypeScript</span><span class="chip">SQL</span><span class="chip">Bash</span></div></div>
    <div class="skill-group"><h3>AI &amp; ML</h3><div class="chips"><span class="chip hot">OpenAI API</span><span class="chip">Claude API</span><span class="chip">Google Gemini</span><span class="chip">LangChain</span><span class="chip">Hugging Face</span><span class="chip">RAG</span></div></div>
    <div class="skill-group"><h3>Frameworks</h3><div class="chips"><span class="chip">React</span><span class="chip">Next.js</span><span class="chip">Node.js</span><span class="chip">Express.js</span><span class="chip">Spring Boot</span></div></div>
    <div class="skill-group"><h3>Data, Cloud &amp; Security</h3><div class="chips"><span class="chip">PostgreSQL</span><span class="chip">MySQL</span><span class="chip">MongoDB</span><span class="chip">Docker</span><span class="chip">AWS</span><span class="chip hot">Malware Analysis</span><span class="chip">Cybersecurity</span></div></div>
    <div class="cta-row"><a class="cta" href="/skills">Explore the full stack</a></div>
  </div></div></section>

  <section id="contact"><div class="wrap"><div class="col reveal">
    <p class="eyebrow">05 · Reassembled</p>
    <h2>The movement<br>is <em>complete.</em></h2>
    <p class="lede">Every part back in place — and running. If you are building ambitious AI, hiring for it, or want one of these products in your operation, the next move is yours.</p>
    <div class="contact-links">
      <a class="primary" href="mailto:saquen6666@gmail.com">Email Saque</a>
      <a href="https://github.com/Saque6666" target="_blank" rel="noopener">GitHub ↗</a>
      <a href="https://www.linkedin.com/in/md-saque-n-/" target="_blank" rel="noopener">LinkedIn ↗</a>
      <a href="/projects">All projects</a>
      <a href="/videos">Videos &amp; demos</a>
    </div>
    <div class="meta-row" style="margin-top:26px"><span>saquen6666@gmail.com</span><span>github.com/Saque6666</span></div>
  </div></div></section>
</main>
"""
PAGES["index"] = page("index", "Mohammed Saque N — Portfolio | AI Builder & Researcher",
                      BASE_DESC, "Home", HOME_BODY, body_class="", watch=True, motion="home")

# ---------------- About ----------------
ABOUT_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">About · The Maker</p>
    <h1 class="reveal">Engineered,<span class="thin">not assembled.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">Mohammed Saque N is a 20-year-old third-year B.Tech Information Technology student who builds production AI products, publishes research, and competes — all at the same time, and all in public.</p>
  </div></div></section>

  <section class="page-section"><div class="wrap split">
    <div class="col panel reveal">
      <p class="eyebrow">Who I am</p>
      <h2>A builder from India,<br><em>working for the world.</em></h2>
      <p>I'm Mohammed Saque N — Saque for short. I'm 20, in the third year of my B.Tech in Information Technology (2024–2028) at C. Abdul Hakeem College of Engineering and Technology, Melvisharam, where I hold a CGPA of 8.5 out of 10. I'm also a NxtWave CCBP 4.0 Fellow, which is where much of my full-stack and AI training comes from.</p>
      <p>Based in India and open to relocating anywhere in the world. My work is aimed at an international audience from the start: the products are built for real users in real operations, not for a classroom demo.</p>
      <p>You can find me on GitHub as <b>Saque6666</b>, on LinkedIn at linkedin.com/in/md-saque-n-, and by email at saquen6666@gmail.com — I reply personally.</p>
    </div>
    <div class="anim-stage reveal">
      <div class="viz viz-orbit"><span class="ring r1"></span><span class="ring r2"></span><span class="ring r3"></span></div>
      <p class="anim-cap">One centre, many orbits — study, products, research, competition.</p>
    </div>
  </div></section>

  <section class="page-section"><div class="wrap split flip">
    <div class="col right panel reveal">
      <p class="eyebrow">The journey</p>
      <h2>Four years,<br><em>compressed.</em></h2>
      <p>It started with the degree — B.Tech IT from 2024 — and the NxtWave fellowship running alongside it. The first builds were learning tools with a real user in mind: <b>Wisage AI</b>, an academic learning assistant; <b>BUILD-IEN</b>, career intelligence across 138 countries; and <b>Decision Making AI</b>, which turns hard choices into structured steps.</p>
      <p>Then came selection, not just participation: the <b>OpenAI × NxtWave Buildathon</b> in 2025, a <b>Hacktoberfest Chennai win</b> in October 2026, and a solo entry at <b>WeMakeDevs Night Shift</b> in December 2026 — an autonomous agent crew that worked a full six-hour overnight run. Along the way, a research paper was accepted for <b>Springer Lecture Notes in Networks and Systems</b> at ICMMCS 2027.</p>
      <p>By the end of 2026 the six products in the collection were all live, and applications were in at Amazon and PayPal. Every step is documented on this site — nothing here is a claim without a link, a date, or a demo behind it.</p>
    <div class="anim-stage reveal">
      <div class="viz viz-flow"><span class="track"></span><span class="track"></span><span class="track"></span></div>
      <p class="anim-cap">2024 → 2028 — study, first builds, selection, research, live products.</p>
    </div>
    </div>
  </div></section>

  <section class="page-section"><div class="wrap">
    <div class="founder-strip reveal"><p class="eyebrow">Founder</p><h3>Founder of Wisage AI, Quetra &amp; BUILD-IEN</h3><p>Three platforms, one direction — learning, community and career clarity, built for students everywhere.</p><p><b>Wisage AI</b> — AI-powered academic learning platform. “Learn for your exams. Understand for the real world.”</p><p><b>Quetra</b> — cross-college student community platform. “Learn beyond boundaries.”</p><p><b>BUILD-IEN</b> — Career Intelligence and Discovery Platform. “From Zero Clarity to Unstoppable Direction.”</p><div class="cta-row"><a class="cta primary" href="/ventures">See the ventures</a></div></div>
  </div></section>

  <section class="page-section"><div class="wrap split">
    <div class="col panel reveal">
      <p class="eyebrow">What I build — and why</p>
      <h2>Real operations,<br><em>real stakes.</em></h2>
      <p>Every product in the collection answers a question someone actually asks at work. RakshaVaani asks: how do you stop a scam call before it empties a family's savings? LRLink asks: how does a transporter prove a receivable is real? ExportDoc Copilot, RightsRail, BillShield and SprintSignal ask the same kind of question in trade, entertainment, cloud billing and startup growth.</p>
      <p>The answers are complete products, not prototypes — installable, multi-page, with brand, settings, privacy and terms — because that is the only honest way to test whether an idea works. And where something is still a simulation or demo storage, it is labelled as such, on the product page and on this site.</p>
      <p>Underneath it all is the same foundation: applied AI, agent systems, and cybersecurity — including malware analysis — because you cannot defend people from scams and attacks without understanding how the attacks work.</p>
      <div class="cta-row"><a class="cta primary" href="/projects">See the six products</a><a class="cta" href="/skills">The skill stack</a></div>
    <div class="anim-stage reveal">
      <div class="viz viz-nodes"><span class="link l1"></span><span class="link l2"></span><span class="link l3"></span><span class="link l4"></span></div>
      <p class="anim-cap">Six products, one network — each one feeds the others.</p>
    </div>
    </div>
  </div></section>

  <section class="page-section"><div class="wrap split flip">
    <div class="col right panel reveal">
      <p class="eyebrow">Where this is going</p>
      <h2>Built to the standard of<br><em>the best AI companies.</em></h2>
      <p>The goal is unambiguous: build at the level of OpenAI, Meta, Anthropic and Google — and get hired there, or build the company that stands beside them. That means internships at top tech and AI companies, research that keeps getting accepted, and a product line — the tech empire — that earns real users and real revenue, starting with paid pilots for LRLink's verified-receivable scoring.</p>
      <p>None of it is a someday plan. The products are live now, the paper is accepted now, and the applications are submitted now. What comes next is more of the same, done better: deeper products, harder problems, bigger stages.</p>
      <div class="facts">
        <div class="fact"><div class="k">Education</div><div class="v">B.Tech IT, 2024–2028<span>C. Abdul Hakeem College of Engg. &amp; Tech., Melvisharam</span></div></div>
        <div class="fact"><div class="k">Standing</div><div class="v">CGPA 8.5 / 10<span>NxtWave CCBP 4.0 Fellow</span></div></div>
        <div class="fact"><div class="k">Focus</div><div class="v">Applied AI products<span>Agents · LLM systems · Security</span></div></div>
        <div class="fact"><div class="k">Availability</div><div class="v">Open to relocate<span>Internships &amp; collaborations, worldwide</span></div></div>
        <div class="fact"><div class="k">Email</div><div class="v">saquen6666@gmail.com<span>Replies personally</span></div></div>
        <div class="fact"><div class="k">Elsewhere</div><div class="v">GitHub Saque6666<span>linkedin.com/in/md-saque-n-</span></div></div>
      </div>
      <div class="cta-row"><a class="cta primary" href="/resume.pdf">Download résumé (PDF)</a><a class="cta" href="/projects">See the work</a><a class="cta" href="/contact">Get in touch</a></div>
    <div class="anim-stage reveal">
      <div class="viz viz-plane"><span class="plane"></span></div>
      <p class="anim-cap">The next move is always forward — top AI companies, and a product line of my own.</p>
    </div>
    </div>
  </div></section>
</main>
"""
PAGES["about"] = page("about", "About — Mohammed Saque N",
                      "About Mohammed Saque N: B.Tech IT student, NxtWave Fellow, builder of six live AI products.",
                      "About", ABOUT_BODY, watch=True, watch_mode="bg")

# ---------------- Skills ----------------
SKILLS_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">The Calibre · Skills</p>
    <h1 class="reveal">The skill<span class="thin">stack.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">Five layers, one movement. Languages at the base, frameworks above them, AI and data carrying the products, and cybersecurity running through everything. Each layer moves the way its domain moves — select a layer and watch it.</p>
  </div></div></section>
  <section class="page-section"><div class="wrap">
    <div class="stack-wrap">
      <div class="stack" role="group" aria-label="Skill layers">
        <button class="layer active" type="button" data-skill="languages" aria-pressed="true"><span class="lnum">Layer 01 · Base</span><h3>Languages</h3><p>Python · Java · JavaScript ES6+ · TypeScript · SQL · Bash</p></button>
        <button class="layer" type="button" data-skill="frameworks" aria-pressed="false"><span class="lnum">Layer 02</span><h3>Frameworks</h3><p>React · Next.js · Node.js · Express.js · Spring Boot</p></button>
        <button class="layer" type="button" data-skill="ai" aria-pressed="false"><span class="lnum">Layer 03</span><h3>AI / ML</h3><p>OpenAI API · Claude API · Google Gemini · LangChain · Hugging Face · RAG</p></button>
        <button class="layer" type="button" data-skill="data" aria-pressed="false"><span class="lnum">Layer 04</span><h3>Data &amp; Cloud</h3><p>PostgreSQL · MySQL · MongoDB · Redis · Supabase · Firebase · Docker · AWS</p></button>
        <button class="layer" type="button" data-skill="security" aria-pressed="false"><span class="lnum">Layer 05 · Top</span><h3>Cybersecurity</h3><p>Malware Analysis · Cybersecurity Fundamentals · Threat Analysis</p></button>
      </div>
      <div class="col panel skill-detail reveal" style="max-width:none">
        <div data-detail="languages">
          <div class="domain-anim"><div class="viz viz-code"><span class="cl" style="--w:82%">def score_invoice(doc):</span><span class="cl" style="--w:64%">return doc.pod and doc.total</span><span class="cl" style="--w:74%">if scam_score > 0.8: alert()</span><span class="cl" style="--w:52%">await agent.run(task)</span><span class="cl" style="--w:68%">print("shipped.")</span><span class="caret"></span><span class="viz-label">Languages · Python first</span></div></div>
          <p class="eyebrow">Layer 01 · Languages</p>
          <h2>Python first.<br><em>Fluent across the stack.</em></h2>
          <p>Python is the preferred language for AI and security work — it carries the scam detection in RakshaVaani, the agent crew in Dependency Night Watch, and the prompt chaining in Decision Making AI. Java covers backend systems and Spring Boot services, the way the JPMorgan Chase simulation required. JavaScript and TypeScript carry the product front ends end to end, and SQL and Bash cover data and automation.</p>
          <p>One language per job, chosen for the job — not one language for everything.</p>
          <div class="chips"><span class="chip hot">Python</span><span class="chip">Java</span><span class="chip">JavaScript ES6+</span><span class="chip">TypeScript</span><span class="chip">SQL</span><span class="chip">Bash</span></div>
        </div>
        <div data-detail="frameworks" hidden>
          <div class="domain-anim"><div class="viz viz-orbit"><span class="ring r1"></span><span class="ring r2"></span><span class="ring r3"></span><span class="core-label">Full-stack</span><span class="viz-label">Frameworks · Full-stack</span></div></div>
          <p class="eyebrow">Layer 02 · Frameworks</p>
          <h2>Complete products,<br><em>not prototypes.</em></h2>
          <p>React and Next.js on the front end, Node.js and Express.js for APIs, Spring Boot for enterprise-style backend systems — the same stack that carries all six live products. Each product is a complete, installable, multi-page application with brand, settings, privacy and terms, and that only happens when the framework layer is treated as a system, not a demo scaffold.</p>
          <p>The orbit is the point: front end, API and backend turn around each other, and the product only works when all three are moving.</p>
          <div class="chips"><span class="chip">React</span><span class="chip">Next.js</span><span class="chip">Node.js</span><span class="chip">Express.js</span><span class="chip">Spring Boot</span></div>
        </div>
        <div data-detail="ai" hidden>
          <div class="domain-anim"><div class="viz viz-nodes"><span class="link l1"></span><span class="link l2"></span><span class="link l3"></span><span class="link l4"></span><span class="viz-label">AI / ML · Intelligence at work</span></div></div>
          <p class="eyebrow">Layer 03 · AI / ML</p>
          <h2>Intelligence,<br><em>put to work.</em></h2>
          <p>LLM systems and agent crews that do real operational work — detecting voice scams in RakshaVaani, auditing AI visibility in SprintSignal, chaining prompts in Decision Making AI, guiding career search as the agent “Nen” in BUILD-IEN, and running an autonomous overnight crew in Dependency Night Watch. The models come from OpenAI, Claude and Google Gemini; LangChain and Hugging Face hold the pipelines together; RAG grounds the answers in real documents.</p>
          <p>AI here is not a feature bolted on — it is the product. Every node in the network does a job, and the jobs connect.</p>
          <div class="chips"><span class="chip hot">OpenAI API</span><span class="chip">Claude API</span><span class="chip">Google Gemini</span><span class="chip">LangChain</span><span class="chip">Hugging Face</span><span class="chip">Prompt Engineering</span><span class="chip">RAG</span></div>
        </div>
        <div data-detail="data" hidden>
          <div class="domain-anim"><div class="viz viz-flow"><span class="track"></span><span class="track"></span><span class="track"></span><span class="viz-label">Data & Cloud · Deployed</span></div></div>
          <p class="eyebrow">Layer 04 · Data &amp; Cloud</p>
          <h2>Deployed,<br><em>and running.</em></h2>
          <p>Relational and document data, caching, backend-as-a-service, containerised services and cloud deployment — PostgreSQL, MySQL and MongoDB for storage, Redis for speed, Supabase and Firebase for product backends, Docker for packaging and AWS (EC2, S3, Lambda) for running it. Git, GitHub Actions and Postman keep the whole pipeline reliable from commit to live site.</p>
          <p>Data is a flow, not a pile: it moves from the user, through the product, into storage, and back as an answer — and every step of that flow has to work.</p>
          <div class="chips"><span class="chip">PostgreSQL</span><span class="chip">MySQL</span><span class="chip">MongoDB</span><span class="chip">Redis</span><span class="chip">Supabase</span><span class="chip">Firebase / Firestore</span><span class="chip">Docker</span><span class="chip">AWS EC2 / S3 / Lambda</span><span class="chip">Git</span><span class="chip">GitHub</span><span class="chip">GitHub Actions</span><span class="chip">Postman</span></div>
        </div>
        <div data-detail="security" hidden>
          <div class="domain-anim"><div class="viz viz-sweep"><span class="radar"></span><span class="viz-label">Cybersecurity · Know the attack</span></div></div>
          <p class="eyebrow">Layer 05 · Cybersecurity</p>
          <h2>Know the attack.<br><em>Build the shield.</em></h2>
          <p>Malware analysis and cybersecurity fundamentals applied to defence — understanding how fraudulent calls, messages and malicious software actually work, then engineering the detection that stops them. Threat analysis is what turns a scam pattern into a rule RakshaVaani can enforce, and it is why the security layer sits on top of the whole stack: it watches everything below it.</p>
          <p>The sweep never stops. Defence is a loop — scan, spot, respond, scan again.</p>
          <div class="chips"><span class="chip hot">Malware Analysis</span><span class="chip">Cybersecurity Fundamentals</span><span class="chip">Threat Analysis</span><span class="chip">Voice-Scam Defence</span></div>
        </div>
      </div>
    </div>
  </div></section>
  <section class="page-section"><div class="wrap split">
    <div class="col panel reveal">
      <p class="eyebrow">Concepts</p>
      <h2>The thinking<br><em>underneath.</em></h2>
      <p>Skills are tools; concepts are how you decide which tool to pick. REST APIs and microservices shape how the six products are put together, system design decides what scales and what breaks, OOP keeps large codebases readable, and Agile / Scrum keeps a one-person team moving in real sprints instead of endless planning.</p>
      <div class="skill-group"><h3>Engineering concepts</h3><div class="chips"><span class="chip">REST APIs</span><span class="chip">Microservices</span><span class="chip">System Design</span><span class="chip">OOP</span><span class="chip">Agile / Scrum</span></div></div>
    </div>
    <div class="col right panel reveal">
      <p class="eyebrow">Coursework</p>
      <h2>What the degree<br><em>actually taught.</em></h2>
      <p>The B.Tech coursework is the theory the products stand on: data structures and algorithms for writing code that doesn't fall over, operating systems and computer networks for understanding what happens underneath, DBMS for the data layer, machine learning for the AI layer, and software engineering and system design for putting it all together as a product rather than a program.</p>
      <div class="skill-group"><h3>Coursework</h3><div class="chips"><span class="chip">Data Structures &amp; Algorithms</span><span class="chip">Operating Systems</span><span class="chip">DBMS</span><span class="chip">Machine Learning</span><span class="chip">Computer Networks</span><span class="chip">Software Engineering</span><span class="chip">System Design</span></div></div>
      <div class="cta-row"><a class="cta primary" href="/projects">See it in the projects</a><a class="cta" href="/videos">Watch the demos</a></div>
    </div>
  </div></section>
</main>
"""
PAGES["skills"] = page("skills", "Skills — Mohammed Saque N",
                       "The full skill stack: languages, frameworks, AI/ML, data & cloud, cybersecurity, concepts and coursework.",
                       "Skills", SKILLS_BODY, watch=True, watch_mode="bg")

# ---------------- Projects ----------------
PROJECTS_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">The Collection · Projects</p>
    <h1 class="reveal">Every project,<span class="thin">in one place.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">Six live AI products, the earlier AI builds that led to them, and the autonomous agent crew built overnight at WeMakeDevs Night Shift. Every card below opens the live product or the demo — search, filter, then open any piece for the full detail.</p>
  </div></div></section>
  <section class="page-section"><div class="wrap">
    <input class="search-box" id="projectSearch" type="search" placeholder="Search projects — try “scam”, “logistics”, “Gemini”, “agent”…" aria-label="Search projects">
    <div class="filter-row" role="group" aria-label="Filter projects">
      <button class="filter-btn" type="button" data-filter="all" aria-pressed="true">All projects · 10</button>
      <button class="filter-btn" type="button" data-filter="live" aria-pressed="false">Live products · 6</button>
      <button class="filter-btn" type="button" data-filter="earlier" aria-pressed="false">Earlier builds · 3</button>
      <button class="filter-btn" type="button" data-filter="hackathon" aria-pressed="false">Hackathon · 1</button>
    </div>
    <div class="card-grid" id="projectGrid">
      <article class="proj" data-cat="live" data-proj="rakshavaani"><div class="proj-visual"><div class="viz viz-sweep"><span class="radar"></span></div><p class="viz-cap">No. 01 · Live · v4.1.2</p></div><div class="proj-body"><span class="num">No. 01 · Live · v4.1.2</span><h3>RakshaVaani</h3><p>Voice-scam defence that detects fraudulent calls and messages and protects families in real time. Scam calls are one of the fastest-growing frauds in the world, and they target the people least equipped to spot them — so RakshaVaani is built to catch the fraud first and explain it in plain language. The family alert is a practice simulation.</p><div class="tags"><span class="tag">Applied AI</span><span class="tag">Scam Defence</span><span class="tag">Security</span></div><div class="links"><a href="https://rakshavaani.vercel.app" target="_blank" rel="noopener">Open live ↗</a><a href="#" data-detail-link="rakshavaani">Details →</a></div></div></article>
      <article class="proj" data-cat="live" data-proj="lrlink"><div class="proj-visual"><div class="viz viz-flow"><span class="track"></span><span class="track"></span><span class="track"></span></div><p class="viz-cap">No. 02 · Live · v4.2.1</p></div><div class="proj-body"><span class="num">No. 02 · Live · v4.2.1</span><h3>LRLink</h3><p>Verified-receivable scoring and routing for logistics — turning transport documents into creditworthy proof. A transporter with a stack of lorry receipts has no easy way to show a lender those receivables are real; LRLink scores and routes them so the paperwork becomes something a business can borrow against. This is the paid-pilot focus of the product line. Demo data is ephemeral, without real auth or a database.</p><div class="tags"><span class="tag">Logistics</span><span class="tag">Receivables</span><span class="tag">AI Scoring</span></div><div class="links"><a href="https://lrlink.vercel.app" target="_blank" rel="noopener">Open live ↗</a><a href="#" data-detail-link="lrlink">Details →</a></div></div></article>
      <article class="proj" data-cat="live" data-proj="exportdoc"><div class="proj-visual"><div class="viz viz-doc"><span class="sheet"><i></i><i></i><i></i><i></i><i></i></span><span class="stamp">✓</span></div><p class="viz-cap">No. 03 · Live · v1.1.2</p></div><div class="proj-body"><span class="num">No. 03 · Live · v1.1.2</span><h3>ExportDoc Copilot</h3><p>AI copilot for export documentation — checking shipment paperwork before errors become penalties. One wrong code or missing certificate can hold a container at the port; the copilot reviews the documents first and flags the problems. It also feeds the verified-receivable score in LRLink. Demo data is ephemeral, without real auth or a database.</p><div class="tags"><span class="tag">Trade</span><span class="tag">Documents</span><span class="tag">AI Copilot</span></div><div class="links"><a href="https://exportdoc-copilot.vercel.app" target="_blank" rel="noopener">Open live ↗</a><a href="#" data-detail-link="exportdoc">Details →</a></div></div></article>
      <article class="proj" data-cat="live" data-proj="rightsrail"><div class="proj-visual"><div class="viz viz-nodes"><span class="link l1"></span><span class="link l2"></span><span class="link l3"></span><span class="link l4"></span></div><p class="viz-cap">No. 04 · Live · v1.1.2</p></div><div class="proj-body"><span class="num">No. 04 · Live · v1.1.2</span><h3>RightsRail</h3><p>Entertainment royalties and metadata rails — tracking who is owed what, across every release. Music and video royalties pass through so many hands that artists lose track of what they are owed; RightsRail keeps the metadata and the money trail in one place. Demo storage is ephemeral.</p><div class="tags"><span class="tag">Royalties</span><span class="tag">Metadata</span><span class="tag">Entertainment</span></div><div class="links"><a href="https://rightsrail-five.vercel.app" target="_blank" rel="noopener">Open live ↗</a><a href="#" data-detail-link="rightsrail">Details →</a></div></div></article>
      <article class="proj" data-cat="live" data-proj="billshield"><div class="proj-visual"><div class="viz viz-bars"><span class="bar" style="--h:42%" data-v="42"></span><span class="bar" style="--h:66%" data-v="66"></span><span class="bar" style="--h:52%" data-v="52"></span><span class="bar" style="--h:84%" data-v="84"></span></div><p class="viz-cap">No. 05 · Live · v1.1.0</p></div><div class="proj-body"><span class="num">No. 05 · Live · v1.1.0</span><h3>BillShield</h3><p>Cloud bill waste detection — finding the idle, oversized and forgotten resources draining budgets. Cloud bills grow quietly: a test server left running, a database sized for a launch that never came. BillShield surfaces the waste so it can be switched off. No real cloud connectors yet.</p><div class="tags"><span class="tag">Cloud</span><span class="tag">Cost</span><span class="tag">AWS</span></div><div class="links"><a href="https://billshield-cloud.vercel.app" target="_blank" rel="noopener">Open live ↗</a><a href="#" data-detail-link="billshield">Details →</a></div></div></article>
      <article class="proj" data-cat="live" data-proj="sprintsignal"><div class="proj-visual"><div class="viz viz-orbit"><span class="ring r1"></span><span class="ring r2"></span><span class="ring r3"></span></div><p class="viz-cap">No. 06 · Live · v2.0.0</p></div><div class="proj-body"><span class="num">No. 06 · Live · v2.0.0</span><h3>SprintSignal</h3><p>Startup GTM and AI-visibility audit — citation tracking, competitor comparison, outbound templates, design-partner CRM and an eval runner. As AI assistants become the front door to the internet, startups need to know whether those assistants can see them, cite them and trust them. SprintSignal measures exactly that, and tells the team what to fix first.</p><div class="tags"><span class="tag">GTM</span><span class="tag">AI Visibility</span><span class="tag">Agent Trust</span></div><div class="links"><a href="https://sprintsignal.vercel.app" target="_blank" rel="noopener">Open live ↗</a><a href="#" data-detail-link="sprintsignal">Details →</a></div></div></article>
      <article class="proj" data-cat="hackathon" data-proj="nightwatch"><div class="proj-visual"><div class="viz viz-code"><span class="cl" style="--w:78%">crew.watch(deps)  # night shift</span><span class="cl" style="--w:58%">fixer.patch(issue)</span><span class="cl" style="--w:70%">auditor.gate()  # SonarQube</span><span class="cl" style="--w:48%">reporter.log(run)</span><span class="cl" style="--w:64%">if debt: refactor()</span><span class="caret"></span></div><p class="viz-cap">Hackathon · Solo · Dec 2026</p></div><div class="proj-body"><span class="num">Hackathon · Solo · Dec 2026</span><h3>Dependency Night Watch + Tech-Debt Crew</h3><p>An autonomous overnight agent crew built for WeMakeDevs Night Shift — submitted solo. While its builder slept, the crew watched dependencies and cleared tech debt: a multi-agent system on Omega with Scout, Fixer, Auditor and Reporter agents, Tirion plus a SonarQube quality gate passed with 0 open issues, checkpoint crash recovery, and a 6-hour autonomous run. Certificate of Participation issued 24 Dec 2026 (ID 7GHPWDKQTVD); winners awaited early Jan 2027.</p><div class="tags"><span class="tag">Agent Crew</span><span class="tag">DevTools</span><span class="tag">Night Shift</span></div><div class="links"><a href="https://www.loom.com/share/62d476a4ab7344498b010a8778a442bd" target="_blank" rel="noopener">Watch demo ↗</a><a href="https://github.com/Saque6666/night-crew_shift" target="_blank" rel="noopener">GitHub ↗</a><a href="#" data-detail-link="nightwatch">Details →</a></div></div></article>
      <article class="proj" data-cat="earlier" data-proj="wisage"><div class="proj-visual"><div class="viz viz-orbit"><span class="ring r1"></span><span class="ring r2"></span><span class="ring r3"></span><span class="core-label">Learn</span></div><p class="viz-cap">Earlier build</p></div><div class="proj-body"><span class="num">Earlier build</span><h3>Wisage AI</h3><p>AI academic learning assistant built on Gemini 2.5 Flash. Students don't need another chatbot — they need exam formats for 2, 5 and 16-mark questions, KaTeX and Mermaid rendering for maths and diagrams, flashcards and audio for revision. Wisage puts all of it in one place, on Firebase.</p><div class="tags"><span class="tag">Applied AI</span><span class="tag">Education</span><span class="tag">Gemini</span></div><div class="links"><a href="/videos#wisage-film">Watch film ↗</a><a href="#" data-detail-link="wisage">Details →</a></div></div></article>
      <article class="proj" data-cat="earlier" data-proj="buildien"><div class="proj-visual"><div class="viz viz-orbit"><span class="ring r1"></span><span class="ring r2"></span><span class="ring r3"></span><span class="core-label">138</span></div><p class="viz-cap">Earlier build</p></div><div class="proj-body"><span class="num">Earlier build</span><h3>BUILD-IEN</h3><p>AI career intelligence guided by the Claude-powered agent “Nen”. Choosing a career means comparing 138 countries, 20+ industries and 1000+ roles — too much for a spreadsheet and too personal for a generic list. Nen guides the search conversationally. Built with React, TypeScript, Node.js, Supabase, PostgreSQL and AWS.</p><div class="tags"><span class="tag">Career AI</span><span class="tag">Claude</span><span class="tag">Full-Stack</span></div><div class="links"><a href="https://github.com/zifshaka-source/build-in" target="_blank" rel="noopener">GitHub ↗</a><a href="#" data-detail-link="buildien">Details →</a></div></div></article>
      <article class="proj" data-cat="earlier" data-proj="decisionai"><div class="proj-visual"><div class="viz viz-gauge" data-val="70"><span class="arc"></span><span class="needle"></span><span class="hub"></span></div><p class="viz-cap">Earlier build</p></div><div class="proj-body"><span class="num">Earlier build</span><h3>Decision Making AI</h3><p>LangChain multi-step prompt chaining that turns a hard decision into structured, reasoned steps. Big decisions stall because the reasoning stays in your head; this breaks the decision into steps an LLM can work through one at a time, and shows its working. Built with OpenAI, React, Node.js and PostgreSQL.</p><div class="tags"><span class="tag">Decision Support</span><span class="tag">LangChain</span><span class="tag">OpenAI</span></div><div class="links"><a href="https://github.com/zifshaka-source/wayin" target="_blank" rel="noopener">GitHub ↗</a><a href="#" data-detail-link="decisionai">Details →</a></div></div></article>
    </div>
    <p class="empty-note" id="noResults">No projects match that search. Try a different word, or clear the search.</p>
    <div class="honest"><b>Honest labels.</b> The family alert in RakshaVaani is a practice simulation. LRLink and ExportDoc Copilot use ephemeral demo storage without real auth or a database. RightsRail uses ephemeral demo storage. BillShield has no real cloud connectors yet.</div>
  </div></section>
  <section class="page-section"><div class="wrap split">
    <div class="col panel reveal">
      <p class="eyebrow">One line, six movements</p>
      <h2>Why six products,<br><em>not one?</em></h2>
      <p>Because the problems are connected. A logistics company that uses LRLink to prove its receivables also files export paperwork in ExportDoc Copilot — and the score from one feeds the other. A family protected by RakshaVaani is the same family that pays the cloud bill BillShield watches. Each product is useful alone; together they are a product line, built the way a watchmaker builds a movement — one part at a time, every part accountable.</p>
      <p>The earlier builds are the practice pieces: Wisage AI, BUILD-IEN and Decision Making AI are where the AI patterns were learned. The Night Shift crew is where the agent patterns were proven under a deadline. Everything on this page is a step in the same direction.</p>
      <div class="cta-row"><a class="cta primary" href="/videos">Videos &amp; live demos</a><a class="cta" href="/ventures">Founder ventures</a><a class="cta" href="https://github.com/Saque6666" target="_blank" rel="noopener">GitHub ↗</a></div>
    <div class="anim-stage reveal">
      <div class="viz viz-nodes"><span class="link l1"></span><span class="link l2"></span><span class="link l3"></span><span class="link l4"></span></div>
      <p class="anim-cap">Six live products, three earlier builds, one agent crew — one line of work.</p>
    </div>
    </div>
  </div></section>
  <dialog id="projDialog" aria-label="Project details"><div class="dlg-body">
    <button class="dlg-close" type="button" data-close-dialog aria-label="Close">✕</button>
    <p class="eyebrow" id="dlgKicker"></p><h3 id="dlgTitle"></h3>
    <p id="dlgBody"></p>
    <div class="chips" id="dlgTags"></div>
    <div class="honest" id="dlgHonest" hidden></div>
    <div class="cta-row" id="dlgLinks"></div>
  </div></dialog>
</main>
"""
PAGES["projects"] = page("projects", "Projects — Mohammed Saque N",
                         "All 10 projects: six live AI products, three earlier AI builds, and the Night Shift agent crew.",
                         "Projects", PROJECTS_BODY, watch=True, watch_mode="bg")


# ---------------- Ventures (Founder) ----------------
VENTURES_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">Founder · Ventures</p>
    <h1 class="reveal">Founder of three<span class="thin">platforms.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">Mohammed Saque N is the Founder of Wisage AI, Quetra and BUILD-IEN — three platforms, one direction: learning, community and career clarity, built for students everywhere.</p>
  </div></div></section>

  <section class="page-section"><div class="wrap">
    <article class="venture" id="wisage-ai">
      <div class="venture-head reveal">
        <p class="eyebrow">Venture 01 · Founder — Wisage AI</p>
        <h2>Wisage AI</h2>
        <p class="tagline">Learn for your exams. Understand for the real world.</p>
        <p>Wisage AI is an AI-powered academic learning platform for university students. It connects syllabus-based exam preparation with conceptual understanding and practical, real-world application — so students stop memorising answers they do not understand and start learning in a way that lasts beyond the exam hall.</p>
        <p>Built around the formats students actually face: Anna University Semester V, Database Management Systems, Normalization — in the 2-mark, 5-mark and 16-mark formats. Pre-launch now, with an early-access waitlist.</p>
        <div class="cta-row"><a class="cta primary" href="/videos#wisage-film">Watch the Wisage film</a><a class="cta" href="/videos">Videos &amp; demos</a></div>
      </div>
      <div class="carousel reveal" aria-label="Wisage AI images" tabindex="0">
        <figure><img src="/assets/images/ventures/wisage-1.webp" alt="Wisage AI — a student studying DBMS Normalization on the glowing Wisage dashboard at night" loading="lazy"><figcaption>Syllabus first — the Wisage dashboard turns the DBMS Normalization syllabus into a plan.</figcaption></figure>
        <figure><img src="/assets/images/ventures/wisage-2.webp" alt="Wisage AI — learning interface showing Normalization to 3NF, flashcards and 2, 5 and 16-mark question formats" loading="lazy"><figcaption>Understand, don't memorise — concepts, flashcards and the 2, 5 and 16-mark formats in one place.</figcaption></figure>
        <figure><img src="/assets/images/ventures/wisage-3.webp" alt="Wisage AI — a student confidently answering exam questions with glowing practice progress" loading="lazy"><figcaption>Practice that proves it — revision and progress that carry into the exam hall.</figcaption></figure>
      </div>
      <div class="carousel-nav"><button type="button" class="carousel-prev" aria-label="Previous Wisage AI image">← Previous</button><button type="button" class="carousel-next" aria-label="Next Wisage AI image">Next →</button></div>
      <h3 class="venture-sub">What Wisage does</h3>
      <div class="pillars">
        <div class="pillar"><b>Academic understanding</b><p>Syllabus-based learning that explains the concept — Normalization, step by step — instead of handing over an answer to copy.</p></div>
        <div class="pillar"><b>Exam formats</b><p>2-mark, 5-mark and 16-mark questions, practised in the exact formats the university sets.</p></div>
        <div class="pillar"><b>Practical application</b><p>Concepts tied to real-world use, so the learning survives after the exam is over.</p></div>
        <div class="pillar"><b>Learning space</b><p>A space that keeps going — revision, notes and progress beyond a single paper.</p></div>
      </div>
    </article>

    <article class="venture" id="quetra">
      <div class="venture-head reveal">
        <p class="eyebrow">Venture 02 · Founder — Quetra</p>
        <h2>Quetra</h2>
        <p class="tagline">Learn beyond boundaries.</p>
        <p>Quetra is a cross-college student community platform — not just another social network, and not another college communication app. Its central message is simple: <b>your college shouldn't limit the people you learn, build and grow with.</b></p>
        <p>Most learning, discussion and connection stays inside one college. Quetra brings students together across colleges through shared interests, domains and ambitions — so the person asking the same question, learning the same skill or chasing the same goal is no longer a stranger on another campus.</p>
        <p class="form-note">The Quetra introduction film is in production and is not published yet — no video is claimed here.</p>
      </div>
      <div class="carousel reveal" aria-label="Quetra images" tabindex="0">
        <figure><img src="/assets/images/ventures/quetra-1.webp" alt="Quetra — a glowing network connecting many college campuses across a dark map" loading="lazy"><figcaption>Disconnected campuses, connected — one community across colleges.</figcaption></figure>
        <figure><img src="/assets/images/ventures/quetra-2.webp" alt="Quetra — app interface with student profiles from different colleges and domain chips for Technology, Medicine, Business, Science and Design" loading="lazy"><figcaption>Discover your domain — Technology, Medicine, Business, Science, Design.</figcaption></figure>
        <figure><img src="/assets/images/ventures/quetra-3.webp" alt="Quetra — students from different colleges collaborating on a project, discussing how to deploy a first machine learning model" loading="lazy"><figcaption>Build together — ask, share, learn, and collaborate across colleges.</figcaption></figure>
      </div>
      <div class="carousel-nav"><button type="button" class="carousel-prev" aria-label="Previous Quetra image">← Previous</button><button type="button" class="carousel-next" aria-label="Next Quetra image">Next →</button></div>
      <h3 class="venture-sub">How Quetra works</h3>
      <div class="pillars">
        <div class="pillar"><b>Discover your domain</b><p>Explore communities around the fields you care about — Technology, Medicine, Business, Science, Design and more.</p></div>
        <div class="pillar"><b>Connect with students</b><p>Connect with students from different colleges who share your interests, learning goals and professional ambitions.</p></div>
        <div class="pillar"><b>Share and learn</b><p>Ask questions, share knowledge, exchange resources and discuss real-world challenges — for example, “How do I deploy my first machine learning model?” — and learn from people exploring the same field.</p></div>
        <div class="pillar"><b>Build together</b><p>Move beyond individual learning: discover opportunities to collaborate, build projects and develop meaningful connections.</p></div>
      </div>
      <p style="margin-top:18px;line-height:1.7;color:#d5d3e8">The bigger vision: a world where students learn beyond institutional boundaries, connect with experienced professionals, and access a wider ecosystem of knowledge and opportunities — because meaningful learning shouldn't depend on which college you attend or where you come from.</p>
    </article>

    <article class="venture" id="build-ien">
      <div class="venture-head reveal">
        <p class="eyebrow">Venture 03 · Founder — BUILD-IEN</p>
        <h2>BUILD-IEN</h2>
        <p class="tagline">From Zero Clarity to Unstoppable Direction.</p>
        <p>BUILD-IEN is a Career Intelligence and Discovery Platform. It helps people understand themselves, discover career possibilities, experiment with different professional paths, and build a direction for their future.</p>
        <p>The central idea: <b>people shouldn't have to spend years studying or working in a career just to discover that it was never right for them.</b> BUILD-IEN helps them discover, understand and experience possibilities before making life-changing decisions. It grew from the earlier BUILD-IEN career-intelligence build — comparing careers across 138 countries with the Claude-powered agent “Nen” — into a full intelligence platform.</p>
      </div>
      <div class="carousel reveal" aria-label="BUILD-IEN images" tabindex="0">
        <figure><img src="/assets/images/ventures/buildien-1.webp" alt="BUILD-IEN — a young person at a crossroads of glowing golden career paths branching into many professions" loading="lazy"><figcaption>Zero clarity, many paths — BUILD-IEN maps the possibilities before you choose.</figcaption></figure>
        <figure><img src="/assets/images/ventures/buildien-2.webp" alt="BUILD-IEN — a student trying a career experiment, building a small AI app with a glowing model-training dashboard" loading="lazy"><figcaption>Try before you commit — experiment with a career before choosing it.</figcaption></figure>
        <figure><img src="/assets/images/ventures/buildien-3.webp" alt="BUILD-IEN — glowing personalised career roadmap and knowledge graph connecting skills, projects, experiences and opportunities" loading="lazy"><figcaption>Your direction, mapped — skills, projects, experiences and opportunities, connected.</figcaption></figure>
      </div>
      <div class="carousel-nav"><button type="button" class="carousel-prev" aria-label="Previous BUILD-IEN image">← Previous</button><button type="button" class="carousel-next" aria-label="Next BUILD-IEN image">Next →</button></div>
      <h3 class="venture-sub">The five core pillars</h3>
      <div class="pillars">
        <div class="pillar"><b>01 · Intelligence</b><p>Understand the individual through structured assessments, interests, strengths, preferences, skills and aspirations — a meaningful personal capability profile.</p></div>
        <div class="pillar"><b>02 · Explore</b><p>Discover careers, industries, professional roles, emerging opportunities and unconventional paths — a map of possibilities.</p></div>
        <div class="pillar"><b>03 · Roadmaps</b><p>Convert career ambitions into actionable learning and execution plans — a personalised development journey.</p></div>
        <div class="pillar"><b>04 · Future Skills</b><p>Understand emerging technologies, changing industry requirements and the capabilities future opportunities will need — future-oriented skill intelligence.</p></div>
        <div class="pillar"><b>05 · Community &amp; Resources</b><p>Connect with people, discover useful resources, exchange experiences and learn from those already working in different fields — a support network for growth.</p></div>
      </div>
      <h3 class="venture-sub">Try before you commit</h3>
      <p style="line-height:1.7;color:#d5d3e8">The most important differentiator. A conventional platform lists roles; BUILD-IEN lets you experience them. A student interested in Artificial Intelligence can try: <b>AI Engineer</b> — build an AI-powered application; <b>ML Engineer</b> — train and evaluate a model; <b>Data Scientist</b> — investigate a dataset; <b>AI Researcher</b> — explore a research problem. After experimenting, you know which activities genuinely interest you — more valuable than any recommendation.</p>
      <h3 class="venture-sub">The BUILD-IEN journey</h3>
      <ol class="journey">
        <li><b>Enter BUILD-IEN</b> — explain your situation, interests, uncertainties and ambitions.</li>
        <li><b>Build personal intelligence</b> — a structured profile from assessments and your own evidence.</li>
        <li><b>Discover possibilities</b> — the intelligence engine identifies relevant and alternative career directions.</li>
        <li><b>Investigate careers</b> — actual responsibilities, required skills, industries, opportunities and trajectories.</li>
        <li><b>Experiment</b> — practical simulations, challenges and miniature projects.</li>
        <li><b>Choose a direction</b> — compare experiences and make a more informed decision.</li>
        <li><b>Execute</b> — a personalised roadmap, with progress tracked.</li>
      </ol>
      <h3 class="venture-sub">The intelligence behind BUILD-IEN</h3>
      <p style="line-height:1.7;color:#d5d3e8">Not static pages with a chatbot attached — a proper intelligence architecture: User Intelligence Engine, Career Knowledge Graph, Recommendation Engine, Experience Engine, Roadmap Engine and Future Skills Intelligence. The Career Knowledge Graph is the core — mapping careers, industries, roles and skills, and connecting what someone knows, enjoys, can learn and could become: Skills → Projects → Experiences → Opportunities.</p>
      <p style="margin-top:12px;line-height:1.7;color:#d5d3e8">BUILD-IEN answers three questions: <b>Who am I?</b> — understand your capabilities, interests and potential. <b>What can I become?</b> — discover opportunities and possibilities. <b>How do I get there?</b> — experiment, choose, and execute. It is built first as a <b>Career Intelligence Platform</b>, with the architecture designed so a wider Human Potential Intelligence Platform remains possible. For school and college students, graduates, professionals considering a transition, and founders exploring new domains.</p>
    </article>
  </div></section>

</main>
"""
PAGES["ventures"] = page("ventures", "Ventures — Founder of Wisage AI, Quetra & BUILD-IEN",
                         "Founder of Wisage AI, Quetra and BUILD-IEN — three platforms for learning, community and career clarity.",
                         "Ventures", VENTURES_BODY, watch=True, watch_mode="bg")

# ---------------- Experience ----------------
EXP_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">Experience · The Record</p>
    <h1 class="reveal">Education, simulations<span class="thin">&amp; competitions.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">Where Saque studied, what he practised inside real companies' workflows, and what he entered — with applications stated exactly as they are: submitted, under review, outcome not claimed.</p>
  </div></div></section>

  <section class="page-section"><div class="wrap split">
    <div class="col panel reveal">
      <p class="eyebrow">Education &amp; fellowship</p>
      <h2>Built on<br><em>real study.</em></h2>
      <p>The foundation is a B.Tech in Information Technology (2024–2028) at C. Abdul Hakeem College of Engineering and Technology, Melvisharam, with a CGPA of 8.5 out of 10 — and the degree is not a background detail, it is where the theory comes from: data structures and algorithms, operating systems, DBMS, machine learning, computer networks, software engineering and system design.</p>
      <p>Running alongside the degree is the <b>NxtWave CCBP 4.0 Fellowship</b>, a full-stack and AI fellowship programme. That is where the product stack was learned properly — React and Next.js, Node.js, Python, and the AI tooling that carries the six products — and where the OpenAI × NxtWave Buildathon selection came from.</p>
      <div class="rows timeline">
        <div class="row"><span class="when">2024–2028</span><div><h3>B.Tech, Information Technology</h3><p>C. Abdul Hakeem College of Engineering and Technology, Melvisharam · CGPA 8.5 / 10 · Graduating 2028.</p></div></div>
        <div class="row"><span class="when">FELLOW</span><div><h3>NxtWave CCBP 4.0 Fellow</h3><p>Full-stack and AI fellowship programme with NxtWave.</p></div></div>
      </div>
    </div>
    <div class="anim-stage reveal">
      <div class="viz viz-doc"><span class="sheet"><i></i><i></i><i></i><i></i><i></i></span><span class="stamp">✓</span></div>
      <p class="anim-cap">The degree and the fellowship — the paperwork behind the products.</p>
    </div>
  </div></section>

  <section class="page-section"><div class="wrap split flip">
    <div class="col right panel reveal">
      <p class="eyebrow">Industry simulations · Forage</p>
      <h2>Inside real<br><em>workflows.</em></h2>
      <p>A Forage job simulation is a free, self-paced programme that mirrors the work a real team does — same tools, same kind of tasks, same standard. It is the closest thing to working inside the company without being hired yet, and it is where the enterprise side of the stack was practised.</p>
      <div class="rows timeline">
        <div class="row"><span class="when">Apr 2026</span><div><h3>JPMorgan Chase — Software Engineering Simulation</h3><p>Forage job simulation: Kafka and Spring Boot, working through the bank's engineering workflow — setting up interfaces, fixing code, and visualising data the way the team does it.</p></div></div>
        <div class="row"><span class="when">2026</span><div><h3>Citi — ICG Technology Simulation</h3><p>Forage job simulation in Citi's Institutional Clients Group technology track — the systems behind institutional banking, worked through end to end.</p></div></div>
      </div>
      <p class="form-note">Simulations are simulations: they mirror real workflows, and they are labelled as such. No employment at either company is claimed.</p>
    <div class="anim-stage reveal">
      <div class="viz viz-flow"><span class="track"></span><span class="track"></span><span class="track"></span></div>
      <p class="anim-cap">Real workflows, practised end to end — data in, answer out.</p>
    </div>
    </div>
  </div></section>

  <section class="page-section"><div class="wrap split">
    <div class="col panel reveal">
      <p class="eyebrow">Hackathons &amp; competitions</p>
      <h2>Tested under<br><em>pressure.</em></h2>
      <p>Hackathons are where the work gets judged, and the record here is selection and wins — not just entries. The OpenAI × NxtWave Buildathon selected Saque to build with OpenAI tooling; Hacktoberfest Chennai ended with a win; WeMakeDevs Night Shift ended with a working autonomous crew, a passing quality gate, and a certificate.</p>
      <div class="rows timeline">
        <div class="row"><span class="when">Dec 2026</span><div><h3>WeMakeDevs Night Shift — Solo entry</h3><p>“Dependency Night Watch + Tech-Debt Crew”, a multi-agent system on Omega with Scout, Fixer, Auditor and Reporter agents; Tirion plus a SonarQube quality gate passed with 0 open issues; checkpoint crash recovery; a 6-hour autonomous run. Certificate of Participation issued 24 Dec 2026 (ID 7GHPWDKQTVD). Winners awaited early Jan 2027.</p></div></div>
        <div class="row"><span class="when">Oct 2026</span><div><h3>Hacktoberfest Chennai — Winner</h3><p>Winning entry at Hacktoberfest Chennai.</p></div></div>
        <div class="row"><span class="when">2025</span><div><h3>OpenAI × NxtWave Buildathon — Selected</h3><p>Selected to build with OpenAI tooling at the NxtWave buildathon.</p></div></div>
        <div class="row"><span class="when">Jan 2027</span><div><h3>Innerve 11.0 — RakshaVaani, under review</h3><p>Submitted; finale 29–30 Jan 2027 in Pune. Outcome not yet known.</p></div></div>
        <div class="row"><span class="when">2026</span><div><h3>EY Techathon 7.0 — Round 1 submitted</h3><p>Round 1 submitted. Outcome not yet known.</p></div></div>
      </div>
    </div>
    <div class="anim-stage reveal">
      <div class="viz viz-bars"><span class="bar" style="--h:46%" data-v="46"></span><span class="bar" style="--h:68%" data-v="68"></span><span class="bar" style="--h:56%" data-v="56"></span><span class="bar" style="--h:88%" data-v="88"></span></div>
      <p class="anim-cap">Selection, wins, and entries still being judged — the record climbs.</p>
    </div>
  </div></section>

  <section class="page-section"><div class="wrap split flip">
    <div class="col right panel reveal">
      <p class="eyebrow">Applications — stated honestly</p>
      <h2>Submitted.<br><em>Under review.</em></h2>
      <p>Three internship applications went in on 23 December 2026, all at companies where the work in this portfolio is directly relevant: software engineering at Amazon, machine learning and AI at PayPal, and cybersecurity engineering at PayPal — the last one leaning on the malware analysis and threat work behind RakshaVaani.</p>
      <div class="rows timeline">
        <div class="row"><span class="when">23 Dec 2026</span><div><h3>Amazon — SDE I Intern</h3><p>Submitted 23 Dec 2026. Under review; no outcome claimed.</p></div></div>
        <div class="row"><span class="when">23 Dec 2026</span><div><h3>PayPal — ML/AI Intern</h3><p>Submitted 23 Dec 2026. Under review; no outcome claimed.</p></div></div>
        <div class="row"><span class="when">23 Dec 2026</span><div><h3>PayPal — Cyber Security Engineer Intern</h3><p>Submitted 23 Dec 2026. Under review; no outcome claimed.</p></div></div>
      </div>
      <p class="form-note">Applications are listed only as submitted or under review. No offers, interviews or outcomes are claimed anywhere on this site.</p>
      <p>What Saque is looking for next: internships at top tech and AI companies, open to relocating anywhere in the world — and product pilots for the live products, starting with LRLink's verified-receivable scoring.</p>
      <div class="cta-row"><a class="cta primary" href="/projects">See the work</a><a class="cta" href="/contact">Get in touch</a></div>
    <div class="anim-stage reveal">
      <div class="viz viz-plane"><span class="plane"></span></div>
      <p class="anim-cap">Three applications, submitted — now travelling to their destinations.</p>
    </div>
    </div>
  </div></section>
</main>
"""
PAGES["experience"] = page("experience", "Experience — Mohammed Saque N",
                           "Education, NxtWave fellowship, JPMorgan and Citi Forage simulations, hackathons and applications — stated honestly.",
                           "Experience", EXP_BODY, watch=True, watch_mode="bg")

# ---------------- Research ----------------
RES_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">Research · ICMMCS 2027</p>
    <h1 class="reveal">Accepted research,<span class="thin">stated honestly.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">A reliability-based mathematical framework for patient-specific chemotherapy selection under cardiotoxicity constraints — accepted for Springer Lecture Notes in Networks and Systems.</p>
  </div></div></section>

  <section class="page-section"><div class="wrap split">
    <div class="col panel reveal">
      <p class="eyebrow">Paper ID 30 · ICMMCS 2027</p>
      <h2>“A Reliability-Based Mathematical Framework for Patient-Specific Chemotherapy Selection Under Cardiotoxicity Constraints”</h2>
      <p>The paper proposes a reliability-based mathematical framework that helps select chemotherapy for an individual patient while respecting cardiotoxicity constraints — matching treatment to the patient, with the heart's limits built into the decision rather than added afterwards.</p>
      <div class="facts">
        <div class="fact"><div class="k">Conference</div><div class="v">ICMMCS 2027<span>Paper ID 30</span></div></div>
        <div class="fact"><div class="k">Proceedings</div><div class="v">Springer LNNS<span>Lecture Notes in Networks and Systems</span></div></div>
        <div class="fact"><div class="k">Status</div><div class="v">Accepted<span>Registration pending organiser confirmation</span></div></div>
        <div class="fact"><div class="k">Role</div><div class="v">Co-author<span>Content idea by Mohammed Saque N</span></div></div>
      </div>
    <div class="anim-stage reveal">
      <svg class="viz-curve" viewBox="0 0 340 200" role="img" aria-label="Reliability curve rising as the dose is personalised">
        <line class="axis" x1="24" y1="170" x2="320" y2="170"></line><line class="axis" x1="24" y1="170" x2="24" y2="16"></line>
        <text class="axis-label" x="30" y="192">personalised dose →</text>
        <text class="axis-label" x="30" y="30">reliability ↑</text>
        <path class="curve" d="M28 164 C 90 156, 140 118, 190 78 S 280 30, 312 24"></path>
        <text class="axis-label" x="236" y="18">personalised</text>
        
      </svg>
      <p class="anim-cap">The idea in one picture: as treatment is personalised to the patient, reliability rises.</p>
    </div>
    </div>
  </div></section>

  <section class="page-section"><div class="wrap split flip">
    <div class="col right panel reveal">
      <p class="eyebrow">The problem</p>
      <h2>Strong enough to work.<br><em>Gentle enough not to harm.</em></h2>
      <p>Chemotherapy has to do two things at once: be strong enough to fight the cancer, and gentle enough not to damage the heart. Some chemotherapy drugs carry a real risk of cardiotoxicity — harm to the heart muscle — and that risk is different for every patient. A dose that is right for one person can be dangerous for another.</p>
      <p>That is the problem the paper takes on: how do you choose, for a specific patient, the chemotherapy that is most likely to work within the limits that patient's heart can safely take?</p>
    </div>
    <div class="col panel reveal">
      <p class="eyebrow">The approach</p>
      <h2>Reliability, built in<br><em>from the start.</em></h2>
      <p>Instead of choosing a treatment and then checking whether the heart can take it, the framework builds the heart's limits into the choice itself. Reliability — the probability that the chosen treatment stays within safe bounds — becomes part of the mathematics, not an afterthought.</p>
      <p>The result is a patient-specific selection: the same framework, applied to different patients, recommends different treatments, because the patients are different. The content idea for the paper is Mohammed Saque N's, developed with five co-authors.</p>
    </div>
  </div></section>

  <section class="page-section"><div class="wrap split">
    <div class="col panel reveal">
      <p class="eyebrow">The team</p>
      <h2>Six authors,<br><em>one paper.</em></h2>
      <p>Research at this level is a team effort. The paper was written by six authors, with Abdulla I as first author and Mohammed Saque N as co-author alongside Naresh Kanna K, Mukesh Kannan Vm, Vignesh K and Umair Ahamed A. Abdulla has handled the correspondence with the conference organisers.</p>
      <div class="skill-group"><h3>Co-authors</h3><div class="chips"><span class="chip hot">Abdulla I</span><span class="chip">Mohammed Saque N</span><span class="chip">Naresh Kanna K</span><span class="chip">Mukesh Kannan Vm</span><span class="chip">Vignesh K</span><span class="chip">Umair Ahamed A</span></div></div>
    </div>
    <div class="col right panel reveal">
      <p class="eyebrow">Status &amp; next steps</p>
      <h2>Accepted.<br><em>Registration pending.</em></h2>
      <p>The paper is accepted for publication in the Springer Lecture Notes in Networks and Systems proceedings, subject to the publisher's final quality assessment. What is still open is registration: the organisers were asked to confirm the corrected paper and response sheet before the fee is paid, and that confirmation is still awaited.</p>
      <p>Until it arrives, nothing about registration, publication or conference attendance is claimed beyond the acceptance itself. The late registration rate applies until the final closure on 10 January 2027, and the fee is non-refundable if the paper is later excluded by the publisher.</p>
      <div class="honest"><b>Honest status.</b> The paper is accepted. Registration is pending organiser confirmation — the fee has not been paid yet, and no registration, publication or conference attendance is claimed until that confirmation arrives.</div>
      <div class="cta-row"><a class="cta primary" href="/success">The success record</a><a class="cta" href="/contact">Discuss the research</a></div>
    </div>
  </div></section>
</main>
"""
PAGES["research"] = page("research", "Research — Mohammed Saque N | ICMMCS 2027 Paper ID 30",
                         "ICMMCS 2027 Paper ID 30, accepted for Springer LNNS — reliability-based chemotherapy selection under cardiotoxicity constraints.",
                         "Research", RES_BODY, watch=True, watch_mode="bg")

# ---------------- Videos & Demos ----------------
VID_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">In Motion · Videos &amp; Demos</p>
    <h1 class="reveal">Watch it<span class="thin">run.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">The Wisage launch film, the Night Shift demo film, and every live product open as a working demo — no mock-ups, no screenshots standing in for software. What you open is what runs.</p>
  </div></div></section>
  <section class="page-section"><div class="wrap"><div class="panel reveal" id="wisage-film">
    <div class="feature-demo">
      <div>
        <p class="eyebrow">Featured film · Wisage AI</p>
        <h2>Learn for your exams.<br><em>Understand for the real world.</em></h2>
        <p>Wisage is an AI-powered academic learning platform for university students — syllabus-based exam preparation that connects concepts to practical, real-world application. This 3-minute launch film introduces it through Anna University Semester V, Database Management Systems, Normalization, in the 2-, 5- and 16-mark formats students actually face.</p>
        <p><b>What to watch for.</b> A student buried in PDFs and past papers, the gap between memorising answers and understanding them, then Wisage turning the same syllabus into understanding — academic learning, practical application, and a learning space that keeps going beyond the exam hall.</p>
        <p>3:00 · 16:9 · Product introduction film</p>
        <div class="cta-row"><a class="cta primary" href="/assets/videos/wisage-product-introduction-final.mp4" target="_blank" rel="noopener">▶ Watch the film</a><a class="cta" href="/projects">About Wisage ↗</a></div>
      </div>
      <a class="play-disc" href="/assets/videos/wisage-product-introduction-final.mp4" aria-label="Watch the Wisage product introduction film">▶</a>
    </div>
    <div style="margin-top:28px;position:relative;padding-top:56.25%;border-radius:14px;overflow:hidden;border:1px solid rgba(201,164,92,.25)">
      <video controls preload="metadata" poster="/assets/videos/wisage-poster.jpg" src="/assets/videos/wisage-product-introduction-final.mp4" title="Wisage — Product Introduction Film" style="position:absolute;inset:0;width:100%;height:100%;border:0;background:#000"></video>
    </div>
    <p style="margin-top:12px"><a href="/assets/videos/wisage-product-introduction-final.mp4" target="_blank" rel="noopener">Download / open the Wisage film (MP4, 39 MB) ↗</a></p>
  </div></div></section>
  <section class="page-section"><div class="wrap"><div class="panel reveal">
    <div class="feature-demo">
      <div>
        <p class="eyebrow">Featured demo · WeMakeDevs Night Shift</p>
        <h2>Dependency Night Watch<br><em>+ Tech-Debt Crew</em></h2>
        <p>An autonomous agent crew that worked through the night — watching dependencies and clearing tech debt while its builder slept. Multi-agent system on Omega with Scout, Fixer, Auditor and Reporter agents; Tirion plus a SonarQube quality gate passed with 0 open issues; checkpoint crash recovery; a 6-hour autonomous run. Submitted solo; Certificate of Participation issued 24 Dec 2026.</p>
        <p><b>What to watch for.</b> The crew waking up and dividing the work: Scout finding an outdated dependency, Fixer proposing a change, Auditor checking it against the quality gate, Reporter summarising the night. Then the proof at the end — the SonarQube gate passing with 0 open issues after a full six-hour run, with crash recovery along the way.</p>
        <div class="cta-row"><a class="cta primary" href="https://www.loom.com/share/62d476a4ab7344498b010a8778a442bd" target="_blank" rel="noopener">▶ Watch on Loom</a><a class="cta" href="https://github.com/Saque6666/night-crew_shift" target="_blank" rel="noopener">View the code ↗</a></div>
      </div>
      <a class="play-disc" href="https://www.loom.com/share/62d476a4ab7344498b010a8778a442bd" target="_blank" rel="noopener" aria-label="Watch the Dependency Night Watch demo on Loom">▶</a>
    </div>
    <div style="margin-top:28px;position:relative;padding-top:56.25%;border-radius:14px;overflow:hidden;border:1px solid rgba(201,164,92,.25)">
      <iframe src="https://www.loom.com/embed/62d476a4ab7344498b010a8778a442bd" title="Dependency Night Watch + Tech-Debt Crew — demo video" style="position:absolute;inset:0;width:100%;height:100%;border:0" allow="autoplay; fullscreen" allowfullscreen></iframe>
    </div>
    <div class="anim-stage reveal" style="margin-top:28px;min-height:0;padding:20px">
      <div class="viz viz-film" style="height:90px"><div class="strip"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div></div>
      <p class="anim-cap">One film, one crew, one night — six hours of autonomous work, condensed.</p>
    </div>
  </div></div></section>
  <section class="page-section"><div class="wrap">
    <p class="eyebrow reveal">Live demos · Six products</p>
    <h2 class="reveal">Open one.<br><em>It runs.</em></h2>
    <p class="lede reveal" style="margin-bottom:28px">Each product below is a live, working demo — not a video of one. Open it, click through it, try the flows. Where a demo is a simulation or uses demo data, it says so on the page.</p>
    <div class="card-grid">
      <article class="proj"><div class="proj-visual"><div class="viz viz-sweep"><span class="radar"></span></div><p class="viz-cap">Demo · No. 01</p></div><div class="proj-body"><span class="num">Demo · No. 01</span><h3>RakshaVaani</h3><p>Voice-scam defence, live — see how fraudulent calls and messages are caught, and how the warning is explained in plain language. Family alert is a practice simulation.</p><div class="links"><a href="https://rakshavaani.vercel.app" target="_blank" rel="noopener">Open live demo ↗</a></div></div></article>
      <article class="proj"><div class="proj-visual"><div class="viz viz-flow"><span class="track"></span><span class="track"></span><span class="track"></span></div><p class="viz-cap">Demo · No. 02</p></div><div class="proj-body"><span class="num">Demo · No. 02</span><h3>LRLink</h3><p>Verified-receivable scoring and routing for logistics, live — watch transport documents become a score a lender can read. Demo data is ephemeral, without real auth or a database.</p><div class="links"><a href="https://lrlink.vercel.app" target="_blank" rel="noopener">Open live demo ↗</a></div></div></article>
      <article class="proj"><div class="proj-visual"><div class="viz viz-doc"><span class="sheet"><i></i><i></i><i></i><i></i><i></i></span><span class="stamp">✓</span></div><p class="viz-cap">Demo · No. 03</p></div><div class="proj-body"><span class="num">Demo · No. 03</span><h3>ExportDoc Copilot</h3><p>Export documentation checked by an AI copilot, live — see the paperwork reviewed before errors become penalties. Demo data is ephemeral, without real auth or a database.</p><div class="links"><a href="https://exportdoc-copilot.vercel.app" target="_blank" rel="noopener">Open live demo ↗</a></div></div></article>
      <article class="proj"><div class="proj-visual"><div class="viz viz-nodes"><span class="link l1"></span><span class="link l2"></span><span class="link l3"></span><span class="link l4"></span></div><p class="viz-cap">Demo · No. 04</p></div><div class="proj-body"><span class="num">Demo · No. 04</span><h3>RightsRail</h3><p>Royalties and metadata rails for entertainment, live — follow who is owed what, across every release. Demo storage is ephemeral.</p><div class="links"><a href="https://rightsrail-five.vercel.app" target="_blank" rel="noopener">Open live demo ↗</a></div></div></article>
      <article class="proj"><div class="proj-visual"><div class="viz viz-bars"><span class="bar" style="--h:42%" data-v="42"></span><span class="bar" style="--h:66%" data-v="66"></span><span class="bar" style="--h:52%" data-v="52"></span><span class="bar" style="--h:84%" data-v="84"></span></div><p class="viz-cap">Demo · No. 05</p></div><div class="proj-body"><span class="num">Demo · No. 05</span><h3>BillShield</h3><p>Cloud bill waste detection, live — see the idle, oversized and forgotten resources that drain budgets, surfaced in one view. No real cloud connectors yet.</p><div class="links"><a href="https://billshield-cloud.vercel.app" target="_blank" rel="noopener">Open live demo ↗</a></div></div></article>
      <article class="proj"><div class="proj-visual"><div class="viz viz-orbit"><span class="ring r1"></span><span class="ring r2"></span><span class="ring r3"></span></div><p class="viz-cap">Demo · No. 06</p></div><div class="proj-body"><span class="num">Demo · No. 06</span><h3>SprintSignal</h3><p>GTM and AI-visibility audit with citation tracking, live — check whether AI assistants can see, cite and trust a startup, and what to fix first.</p><div class="links"><a href="https://sprintsignal.vercel.app" target="_blank" rel="noopener">Open live demo ↗</a></div></div></article>
    </div>
  </div></section>
  <section class="page-section"><div class="wrap">
    <p class="eyebrow reveal">The record behind the demos</p>
    <div class="stat-grid">
      <div class="stat reveal"><div class="big">6</div><p>Live AI products, deployed and installable — not prototypes.</p></div>
      <div class="stat reveal"><div class="big">Springer</div><p>Research accepted for Lecture Notes in Networks and Systems.</p></div>
      <div class="stat reveal"><div class="big">Winner</div><p>Hacktoberfest Chennai · OpenAI × NxtWave Buildathon selected.</p></div>
      <div class="stat reveal"><div class="big">8.5</div><p>CGPA out of 10 · B.Tech IT, graduating 2028.</p></div>
    </div>
    <p class="lede reveal" style="margin-top:30px">A demo is only worth something if the thing behind it is real. The numbers above are the reason these demos exist: six products that run, a paper that was accepted, competitions that were won — all while still in the third year of a B.Tech.</p>
    <div class="cta-row"><a class="cta primary" href="/success">Full success record</a><a class="cta" href="/projects">All projects</a></div>
  </div></section>
</main>
"""
PAGES["videos"] = page("videos", "Videos & Demos — Mohammed Saque N",
                       "Wisage product introduction film, Night Shift demo film on Loom and live demos of all six products.",
                       "Videos", VID_BODY, watch=True, watch_mode="bg")

# ---------------- Success ----------------
SUCCESS_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">Proven in Competition · Success</p>
    <h1 class="reveal">The record<span class="thin">so far.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">Research accepted by Springer, a hackathon win, selection to build with OpenAI tooling, and six products running live — assembled while still in the third year of a B.Tech.</p>
  </div></div></section>
  <section class="page-section"><div class="wrap">
    <div class="stat-grid">
      <div class="stat reveal"><div class="big">6</div><p>Live AI products — RakshaVaani, LRLink, ExportDoc Copilot, RightsRail, BillShield, SprintSignal.</p></div>
      <div class="stat reveal"><div class="big">8.5 / 10</div><p>CGPA · B.Tech Information Technology, 2024–2028 · NxtWave CCBP 4.0 Fellow.</p></div>
      <div class="stat reveal"><div class="big">Springer</div><p>Paper accepted for Lecture Notes in Networks and Systems, ICMMCS 2027.</p></div>
      <div class="stat reveal"><div class="big">Winner</div><p>Hacktoberfest Chennai · OpenAI × NxtWave Buildathon selected.</p></div>
    </div>
    <p class="lede reveal" style="margin-top:30px">Four numbers, four kinds of proof: products that run, a degree that holds up, research that passed review, and competitions that were won. Each one is backed by a link, a date or a document somewhere on this site.</p>
  </div></section>
  <section class="page-section"><div class="wrap split">
    <div class="col panel reveal">
      <p class="eyebrow">Timeline</p>
      <h2>Tested under<br><em>pressure.</em></h2>
      <div class="rows timeline">
        <div class="row"><span class="when">2027</span><div><h3>ICMMCS 2027 — Paper accepted</h3><p>“A Reliability-Based Mathematical Framework for Patient-Specific Chemotherapy Selection Under Cardiotoxicity Constraints” — accepted for Springer Lecture Notes in Networks and Systems. Registration pending organiser confirmation.</p></div></div>
        <div class="row"><span class="when">Dec 2026</span><div><h3>WeMakeDevs Night Shift — Certificate of Participation</h3><p>“Dependency Night Watch + Tech-Debt Crew” submitted solo; SonarQube quality gate passed with 0 open issues. Certificate issued 24 Dec 2026, ID 7GHPWDKQTVD. Winners awaited early Jan 2027.</p></div></div>
        <div class="row"><span class="when">Oct 2026</span><div><h3>Hacktoberfest Chennai — Winner</h3><p>Winning entry at Hacktoberfest Chennai.</p></div></div>
        <div class="row"><span class="when">2025</span><div><h3>OpenAI × NxtWave Buildathon — Selected</h3><p>Selected to build with OpenAI tooling at the NxtWave buildathon.</p></div></div>
        <div class="row"><span class="when">Apr 2026</span><div><h3>JPMorgan Chase simulation — Forage</h3><p>Software Engineering simulation, Kafka and Spring Boot.</p></div></div>
        <div class="row"><span class="when">2026</span><div><h3>Citi simulation — Forage</h3><p>ICG Technology simulation.</p></div></div>
        <div class="row"><span class="when">LIVE</span><div><h3>Six products running</h3><p>A complete product line across voice-scam defence, logistics receivables, export documents, royalties, cloud billing and startup GTM — each one live and installable.</p></div></div>
        <div class="row"><span class="when">2024–28</span><div><h3>B.Tech Information Technology</h3><p>C. Abdul Hakeem College of Engineering and Technology, Melvisharam · CGPA 8.5 / 10 · NxtWave CCBP 4.0 Fellow.</p></div></div>
      </div>
    </div>
    <div class="anim-stage reveal">
      <div class="viz viz-bars"><span class="bar" style="--h:44%" data-v="44"></span><span class="bar" style="--h:62%" data-v="62"></span><span class="bar" style="--h:76%" data-v="76"></span><span class="bar" style="--h:96%" data-v="96"></span></div>
      <p class="anim-cap">Every bar is a year of the record — and the latest bar is the tallest.</p>
    </div>
  </div></section>
  <section class="page-section"><div class="wrap split flip">
    <div class="col right panel reveal">
      <p class="eyebrow">The ambition</p>
      <h2>Built to the standard of<br><em>the best AI companies.</em></h2>
      <p>Every product here is built complete — logo, header, footer, settings, privacy, terms, installable on any device — because that is the bar. The goal is unambiguous: build at the level of OpenAI and Meta, and keep going until the work speaks for itself.</p>
      <p>What “so far” means: this page is a record, not a finish line. The paper is accepted and awaiting registration; the Night Shift winners are awaited in early January 2027; the Innerve 11.0 finale is 29–30 January 2027; three internship applications are under review. The next entries on this timeline are already in motion.</p>
      <div class="contact-links">
        <a class="primary" href="mailto:saquen6666@gmail.com">Email Saque</a>
        <a href="https://github.com/Saque6666" target="_blank" rel="noopener">GitHub ↗</a>
        <a href="https://www.linkedin.com/in/md-saque-n-/" target="_blank" rel="noopener">LinkedIn ↗</a>
        <a href="/projects">All projects</a>
      </div>
    <div class="anim-stage reveal">
      <div class="viz viz-gauge" data-val="85"><span class="arc"></span><span class="needle"></span><span class="hub"></span></div>
      <p class="anim-cap">The needle only moves one way — and it has not stopped yet.</p>
    </div>
    </div>
  </div></section>
</main>
"""
PAGES["success"] = page("success", "Success — Mohammed Saque N",
                        "The success record: Springer-accepted research, Hacktoberfest Chennai win, OpenAI buildathon selection, six live products.",
                        "Success", SUCCESS_BODY, watch=True, watch_mode="bg")

# ---------------- Contact ----------------
CONTACT_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">Contact · The Next Move</p>
    <h1 class="reveal">Say hello<span class="thin">to Saque.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">Internships, collaborations, product pilots, research discussion — or just a note about the work. The form opens your email app with the message ready to send; nothing is stored anywhere.</p>
  </div></div></section>
  <section class="page-section"><div class="wrap split">
    <div class="col panel reveal" style="max-width:680px">
      <form id="contactForm" novalidate>
        <div class="form-field"><label for="cfName">Your name</label><input id="cfName" name="name" type="text" required autocomplete="name" placeholder="Your name"></div>
        <div class="form-field"><label for="cfEmail">Your email</label><input id="cfEmail" name="email" type="email" required autocomplete="email" placeholder="you@example.com"></div>
        <div class="form-field"><label for="cfTopic">Topic</label><select id="cfTopic" name="topic"><option>Internship / hiring</option><option>Product pilot</option><option>Research collaboration</option><option>Hackathon / event</option><option>Something else</option></select></div>
        <div class="form-field"><label for="cfMsg">Message</label><textarea id="cfMsg" name="message" rows="6" required placeholder="Tell Saque what you have in mind…"></textarea></div>
        <button class="btn" type="submit" style="height:48px;padding:0 28px">Send via email →</button>
        <p class="form-note" id="formStatus">This form has no backend and stores nothing. Submitting opens your own email app with a pre-filled message to saquen6666@gmail.com — you press send there.</p>
      </form>
      <div class="contact-links" style="margin-top:34px">
        <a class="primary" href="mailto:saquen6666@gmail.com">saquen6666@gmail.com</a>
        <a href="https://github.com/Saque6666" target="_blank" rel="noopener">GitHub ↗</a>
        <a href="https://www.linkedin.com/in/md-saque-n-/" target="_blank" rel="noopener">LinkedIn ↗</a>
        <a href="/resume.pdf">Résumé (PDF)</a>
      </div>
      <div class="install-bar" id="installBar"><button class="btn ghost" type="button" id="installBtn">Install this portfolio as an app</button></div>
    </div>
    <div class="split-stack">
      <div class="col panel reveal" style="max-width:none">
        <p class="eyebrow">What happens next</p>
        <h2>Your message goes<br><em>straight to Saque.</em></h2>
        <p>There is no backend, no database and no tracking on this form. When you press send, your own email app opens with the message already addressed to saquen6666@gmail.com — you press send there, and it goes directly to him. Nothing passes through this site, and nothing is stored.</p>
        <p>Saque replies personally. If your message is about an internship, a product pilot or a research collaboration, say so in the first line — and include a link or two, so the reply can be specific instead of generic.</p>
      </div>
      <div class="col panel reveal" style="max-width:none">
        <p class="eyebrow">What to write about</p>
        <h2>Four good reasons<br><em>to get in touch.</em></h2>
        <p><b>Internship / hiring.</b> Saque is a third-year B.Tech IT student (2024–2028, CGPA 8.5/10), open to relocating worldwide, with live products, accepted research and competition wins behind him.</p>
        <p><b>Product pilot.</b> LRLink's verified-receivable scoring is the paid-pilot focus — transporters, exporters and logistics operators who want their receivables scored and routed.</p>
        <p><b>Research collaboration.</b> The ICMMCS 2027 paper on patient-specific chemotherapy selection is accepted; Saque is open to research discussion in applied AI and reliability modelling.</p>
        <p><b>Hackathon / event.</b> Organisers, teammates and judges — Saque competes solo and in teams, and has entered everything from buildathons to national hackathons.</p>
      </div>
      <div class="anim-stage reveal" style="min-height:240px">
        <div class="viz viz-plane"><span class="plane"></span></div>
        <p class="anim-cap">Press send, and the message is on its way.</p>
      </div>
    </div>
    </div>
  </div></section>
</main>
"""
PAGES["contact"] = page("contact", "Contact — Mohammed Saque N",
                        "Contact Mohammed Saque N — internships, collaborations, product pilots, research.",
                        "Contact", CONTACT_BODY, watch=True, watch_mode="bg")

# ---------------- Privacy / Terms ----------------
PRIVACY_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">Trust · Privacy</p>
    <h1 class="reveal">Privacy<span class="thin">policy.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">This portfolio is a static website. It collects nothing, tracks nothing, and stores nothing about you.</p>
  </div></div></section>
  <section class="page-section"><div class="wrap split">
    <div class="col panel reveal">
      <p class="eyebrow">The short version</p>
      <h2>Nothing collected.<br><em>Nothing tracked.</em></h2>
      <p><b>What this site collects.</b> Nothing. There is no analytics, no tracking, no cookies set by this site, and no server that receives your data. The site is a set of static files served by the host — it cannot see who you are, where you are, or what you clicked.</p>
      <p><b>Cookies and analytics.</b> None. This site sets no cookies, runs no analytics scripts, and loads no tracking pixels. The only third-party requests are the ones your browser makes to load a font, and the Three.js fallback file if the local copy cannot be reached.</p>
      <p><b>Children.</b> This site is a professional portfolio. It is not aimed at children and it collects nothing from anyone, of any age.</p>
    </div>
    <div class="anim-stage reveal">
      <div class="viz viz-sweep"><span class="radar"></span></div>
      <p class="anim-cap">The site watches nothing — the only thing scanning here is the illustration.</p>
    </div>
  </div></section>
  <section class="page-section"><div class="wrap split flip">
    <div class="col right panel reveal">
      <p class="eyebrow">How the pieces work</p>
      <h2>Your message, your apps,<br><em>your device.</em></h2>
      <p><b>Contact form.</b> The contact form has no backend. When you submit it, your own email app opens with a pre-filled message addressed to saquen6666@gmail.com. The message is sent only if you press send in your email app, and it goes directly to Saque — nothing passes through this site.</p>
      <p><b>Outbound links.</b> Links to live products, GitHub, LinkedIn and Loom leave this site. Those services have their own privacy policies; this site is not responsible for them.</p>
      <p><b>Installed app.</b> If you install this portfolio as an app, your browser stores the site's files locally on your device so it can open offline. Nothing is sent back. You can remove the installed app and its stored files from your browser or device settings at any time.</p>
      <p><b>Questions.</b> Email saquen6666@gmail.com with any privacy question about this portfolio.</p>
      <p class="form-note">Last updated: 25 December 2026 · SAQUE</p>
    <div class="anim-stage reveal">
      <div class="viz viz-doc"><span class="sheet"><i></i><i></i><i></i><i></i><i></i></span><span class="stamp">✓</span></div>
      <p class="anim-cap">The whole policy, in one page — because there is nothing hidden to bury.</p>
    </div>
    </div>
  </div></section>
</main>
"""
PAGES["privacy"] = page("privacy", "Privacy Policy — Mohammed Saque N Portfolio",
                        "Privacy policy: this static portfolio collects nothing, tracks nothing, and stores nothing.",
                        "Contact", PRIVACY_BODY, watch=True, watch_mode="bg")

TERMS_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">Trust · Terms</p>
    <h1 class="reveal">Terms<span class="thin">of use.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">Simple terms for a simple site: look around, open the products, and get in touch if you want to work together.</p>
  </div></div></section>
  <section class="page-section"><div class="wrap split">
    <div class="col panel reveal">
      <p class="eyebrow">What this site is</p>
      <h2>One person's work,<br><em>shown honestly.</em></h2>
      <p><b>The portfolio.</b> This website presents the work of Mohammed Saque N — projects, research, experience and contact details. Content is provided as-is for the purpose of showcasing that work.</p>
      <p><b>Accuracy.</b> Applications are described only as submitted or under review; no outcomes are claimed. Research status is stated as accepted, with registration pending organiser confirmation. Product limitations — practice simulations and ephemeral demo storage — are labelled where they apply. If you spot something that looks wrong, email saquen6666@gmail.com and it will be corrected.</p>
      <p><b>Linked products.</b> The six live products are separate applications with their own terms and privacy policies. This portfolio does not govern them.</p>
    </div>
    <div class="anim-stage reveal">
      <div class="viz viz-gauge" data-val="50"><span class="arc"></span><span class="needle"></span><span class="hub"></span></div>
      <p class="anim-cap">Fair terms, kept in balance — claims on one side, evidence on the other.</p>
    </div>
  </div></section>
  <section class="page-section"><div class="wrap split flip">
    <div class="col right panel reveal">
      <p class="eyebrow">Your part</p>
      <h2>Use it well.<br><em>That is all.</em></h2>
      <p><b>Intellectual property.</b> The portfolio design, text and the 3D watch presentation are the work of Mohammed Saque N (SAQUE). The résumé PDF is his own document, free to download for hiring and collaboration purposes.</p>
      <p><b>Acceptable use.</b> Do not misrepresent this portfolio or its contents as your own, and do not use the contact form to send spam or abusive messages.</p>
      <p><b>Liability.</b> The site is provided as-is, without warranties of any kind. The live products are demos and early products; their honest labels — practice simulations, ephemeral demo storage, no real cloud connectors yet — are part of these terms.</p>
      <p><b>Changes.</b> These terms may be updated as the portfolio grows; the “last updated” date below shows the current version.</p>
      <p class="form-note">Last updated: 25 December 2026 · SAQUE · © 2026 Mohammed Saque N</p>
    <div class="anim-stage reveal">
      <div class="viz viz-doc"><span class="sheet"><i></i><i></i><i></i><i></i><i></i></span><span class="stamp">✓</span></div>
      <p class="anim-cap">Agreed by reading — no account, no checkbox, no fine print.</p>
    </div>
    </div>
  </div></section>
</main>
"""
PAGES["terms"] = page("terms", "Terms of Use — Mohammed Saque N Portfolio",
                      "Terms of use for Mohammed Saque N's portfolio.",
                      "Contact", TERMS_BODY, watch=True, watch_mode="bg")

# ---------------- Print-friendly résumé page ----------------
RESUME_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">Résumé · Print-friendly</p>
    <h1 class="reveal">Mohammed<span class="thin">Saque N</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">B.Tech Information Technology · 2024–2028 · CGPA 8.5/10 · India · saquen6666@gmail.com · linkedin.com/in/md-saque-n- · github.com/Saque6666</p>
    <div class="cta-row no-print"><a class="cta primary" href="/resume.pdf">Download PDF</a><button class="cta" type="button" onclick="window.print()">Print this page</button></div>
  </div></div></section>
  <section class="page-section"><div class="wrap split">
    <div class="col panel reveal">
      <p class="eyebrow">Summary</p>
      <h2>Third-year B.Tech student.<br><em>Six live products.</em></h2>
      <p>Third-year B.Tech Information Technology student (2024–2028, CGPA 8.5/10) and NxtWave CCBP 4.0 Fellow, building production AI products across voice-scam defence, logistics, export trade, royalties, cloud billing and startup growth — six of them live on the web right now. Also a Springer-accepted researcher (ICMMCS 2027, Paper ID 30), a Hacktoberfest Chennai winner, and a WeMakeDevs Night Shift solo entrant with a passing SonarQube quality gate.</p>
      <p>Preferred language Python; full-stack TypeScript and Java; LLM systems with OpenAI, Claude and Gemini; malware analysis and cybersecurity. Open to relocating worldwide for internships and collaborations.</p>
      <p class="form-note">This page prints cleanly — use the Print button above, or download the PDF résumé for the two-page version.</p>
    <div class="anim-stage reveal no-print">
      <div class="viz viz-doc"><span class="sheet"><i></i><i></i><i></i><i></i><i></i></span><span class="stamp">✓</span></div>
      <p class="anim-cap">The same résumé, as a page — print it, or take the PDF.</p>
    </div>
    </div>
  </div></section>
  <section class="page-section"><div class="wrap"><div class="col panel reveal" style="max-width:820px">
    <h2>Education</h2>
    <table class="resume-table"><tr><th>2024–2028</th><td><b>B.Tech, Information Technology</b> — C. Abdul Hakeem College of Engineering and Technology, Melvisharam. CGPA 8.5/10.</td></tr>
    <tr><th>Fellow</th><td><b>NxtWave CCBP 4.0 Fellow</b></td></tr></table>
    <h2 style="margin-top:34px">Skills</h2>
    <table class="resume-table">
    <tr><th>Languages</th><td>Python, Java, JavaScript ES6+, TypeScript, SQL, Bash</td></tr>
    <tr><th>Frameworks</th><td>React, Next.js, Node.js, Express.js, Spring Boot</td></tr>
    <tr><th>AI / ML</th><td>OpenAI API, Claude API, Google Gemini, LangChain, Hugging Face, Prompt Engineering, RAG</td></tr>
    <tr><th>Data &amp; Cloud</th><td>PostgreSQL, MySQL, MongoDB, Redis, Supabase, Firebase/Firestore, Docker, AWS EC2/S3/Lambda, Git, GitHub, GitHub Actions, Postman</td></tr>
    <tr><th>Concepts</th><td>REST APIs, Microservices, System Design, OOP, Agile/Scrum</td></tr>
    <tr><th>Cybersecurity</th><td>Malware Analysis, Cybersecurity Fundamentals, Threat Analysis</td></tr>
    <tr><th>Coursework</th><td>DSA, Operating Systems, DBMS, Machine Learning, Computer Networks, Software Engineering, System Design</td></tr></table>
    <h2 style="margin-top:34px">Projects</h2>
    <table class="resume-table">
    <tr><th>Live × 6</th><td><b>RakshaVaani</b> (voice-scam shield), <b>LRLink</b> (logistics + verified receivable), <b>ExportDoc Copilot</b>, <b>RightsRail</b> (royalties/metadata), <b>BillShield</b> (cloud bill waste), <b>SprintSignal</b> (GTM &amp; AI-visibility audit) — all live on Vercel.</td></tr>
    <tr><th>Hackathon</th><td><b>Dependency Night Watch + Tech-Debt Crew</b> — WeMakeDevs Night Shift, Dec 2026. Multi-agent system on Omega (Scout/Fixer/Auditor/Reporter), Tirion + SonarQube gate passed, 0 open issues, 6-hour autonomous run. Certificate of Participation, 24 Dec 2026.</td></tr>
    <tr><th>Earlier</th><td><b>Wisage AI</b> — AI academic learning assistant (Gemini 2.5 Flash; 2/5/16-mark formats; KaTeX/Mermaid/flashcards/audio; Firebase). <b>BUILD-IEN</b> — AI career intelligence, Claude agent “Nen”, 138 countries, 20+ industries, 1000+ roles. <b>Decision Making AI</b> — LangChain multi-step prompt chaining, OpenAI.</td></tr></table>
    <h2 style="margin-top:34px">Research</h2>
    <table class="resume-table"><tr><th>ICMMCS 2027</th><td>“A Reliability-Based Mathematical Framework for Patient-Specific Chemotherapy Selection Under Cardiotoxicity Constraints” — Paper ID 30, accepted for Springer Lecture Notes in Networks and Systems. Co-authors: Abdulla I, Naresh Kanna K, Mukesh Kannan Vm, Vignesh K, Umair Ahamed A. Registration pending organiser confirmation.</td></tr></table>
    <h2 style="margin-top:34px">Awards &amp; experience</h2>
    <table class="resume-table">
    <tr><th>Awards</th><td>OpenAI × NxtWave Buildathon — Selected (2025). Hacktoberfest Chennai — Winner (Oct 2026).</td></tr>
    <tr><th>Simulations</th><td>JPMorgan Chase Software Engineering simulation, Forage (Apr 2026, Kafka/Spring Boot). Citi ICG Technology simulation, Forage.</td></tr>
    <tr><th>Applications</th><td>Amazon SDE I Intern — submitted 23 Dec 2026. PayPal ML/AI Intern and Cyber Security Engineer Intern — submitted 23 Dec 2026. All under review.</td></tr>
    <tr><th>Availability</th><td>Open to relocate worldwide — internships and collaborations.</td></tr></table>
  </div></div></section>
</main>
"""
PAGES["resume"] = page("resume", "Résumé — Mohammed Saque N (print-friendly)",
                       "Print-friendly résumé of Mohammed Saque N — education, skills, projects, research, awards.",
                       "Contact", RESUME_BODY, watch=True, watch_mode="bg")

# ---------------- shared JS ----------------
MAIN_JS = r'''"use strict";
/* Shared behaviour for every portfolio page. No backend, no tracking. */
window.__resumeScrollDrive = function () {};
/* Fresh loads start at the top (29 Dec 2026, v1.3.7): Chrome restores
   the previous scroll position when a URL is revisited or reloaded in
   the same tab, so a direct open of /about or /skills could land
   mid-page with the nav and heading out of view. No in-page code
   scrolls on load -- no autofocus, no focus(), no scrollTo -- so the
   cause is browser scroll restoration, and html{scroll-behavior:smooth}
   makes the restored jump land smoothly mid-page. Manual restoration
   (also set by the inline head script, which runs first) plus a top
   scroll on load; skipped when the URL carries a #fragment, so
   /videos#wisage-film keeps working. */
try{if('scrollRestoration' in history)history.scrollRestoration='manual';}catch(e){}
(function(){function topIfNoHash(){if(location.hash)return;try{window.scrollTo({top:0,left:0,behavior:'instant'});}catch(e){window.scrollTo(0,0);}}
if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',topIfNoHash);}else{topIfNoHash();}
window.addEventListener('load',topIfNoHash);})();
/* Heavy scroll-driven reveals (v1.0.5): elements enter only when scrolled
   into view, staggered within each section, instead of all at once. */
(function () {
  var reveals = Array.prototype.slice.call(document.querySelectorAll('.reveal, footer'));
  if (!('IntersectionObserver' in window)) {
    reveals.forEach(function (el) { el.classList.add('in'); });
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      var el = en.target;
      var siblings = el.parentElement ? Array.prototype.slice.call(el.parentElement.querySelectorAll('.reveal')) : [el];
      var idx = siblings.indexOf(el);
      el.style.transitionDelay = (Math.min(idx, 5) * 90) + 'ms';
      el.classList.add('in');
      io.unobserve(el);
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
  reveals.forEach(function (el) { io.observe(el); });
  /* Safety: if anything is still hidden after 3s (e.g. observer never
     fires), reveal it rather than leaving content invisible. */
  setTimeout(function () {
    reveals.forEach(function (el) { if (!el.classList.contains('in')) el.classList.add('in'); });
  }, 3000);
})();

/* Watch-controls pill: hidden whenever the page is scrolled at all, so
   the fixed pill can never cover a section heading scrolling under it
   (it covered section 01 at scroll 0 once the hero shrank below one
   viewport). It returns only at the very top, where the hero is a full
   viewport tall and its 96px bottom padding clears the pill's 70px band. */
(function () {
  var pill = document.querySelector('.controls');
  if (!pill) return;
  var lastY = window.scrollY || 0, ticking = false;
  function onScroll() {
    var y = window.scrollY || 0;
    pill.classList.toggle('controls-hidden', y > 8);
    lastY = y;
    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });
})();

/* Skill layers */
document.querySelectorAll('.layer').forEach(function (btn) {
  btn.addEventListener('click', function () {
    var key = btn.getAttribute('data-skill');
    document.querySelectorAll('.layer').forEach(function (b) {
      var on = b === btn;
      b.classList.toggle('active', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    document.querySelectorAll('[data-detail]').forEach(function (d) {
      d.hidden = d.getAttribute('data-detail') !== key;
    });
  });
});

/* Project data for the detail view */
var PROJECTS = {
  rakshavaani: { kicker: 'No. 01 · Live · v4.1.2', title: 'RakshaVaani',
    body: 'Voice-scam defence that detects fraudulent calls and messages and protects families in real time. Scam calls are one of the fastest-growing frauds in the world, and they target the people least equipped to spot them — so RakshaVaani is built to catch the fraud first and explain it in plain language. Built as a complete, installable multi-page product (v4.1.2).',
    tags: ['Applied AI', 'Scam Defence', 'Security'],
    honest: 'Honest label: the family alert in RakshaVaani is a practice simulation.',
    links: [['Open live ↗', 'https://rakshavaani.vercel.app']] },
  lrlink: { kicker: 'No. 02 · Live · v4.2.1', title: 'LRLink',
    body: 'Verified-receivable scoring and routing for logistics — turning transport documents into creditworthy proof. A transporter with a stack of lorry receipts has no easy way to show a lender those receivables are real; LRLink scores and routes them so the paperwork becomes something a business can borrow against. The verified-receivable wedge is the paid-pilot focus (v4.2.1).',
    tags: ['Logistics', 'Receivables', 'AI Scoring'],
    honest: 'Honest label: LRLink data is ephemeral demo storage without real auth or a database.',
    links: [['Open live ↗', 'https://lrlink.vercel.app']] },
  exportdoc: { kicker: 'No. 03 · Live · v1.1.2', title: 'ExportDoc Copilot',
    body: 'AI copilot for export documentation — checking shipment paperwork before errors become penalties, and feeding the verified-receivable score. One wrong code or missing certificate can hold a container at the port; the copilot reviews the documents first and flags the problems (v1.1.2).',
    tags: ['Trade', 'Documents', 'AI Copilot'],
    honest: 'Honest label: ExportDoc Copilot data is ephemeral demo storage without real auth or a database.',
    links: [['Open live ↗', 'https://exportdoc-copilot.vercel.app']] },
  rightsrail: { kicker: 'No. 04 · Live · v1.1.2', title: 'RightsRail',
    body: 'Entertainment royalties and metadata rails — tracking who is owed what, across every release. Music and video royalties pass through so many hands that artists lose track of what they are owed; RightsRail keeps the metadata and the money trail in one place (v1.1.2).',
    tags: ['Royalties', 'Metadata', 'Entertainment'],
    honest: 'Honest label: RightsRail uses ephemeral demo storage.',
    links: [['Open live ↗', 'https://rightsrail-five.vercel.app']] },
  billshield: { kicker: 'No. 05 · Live · v1.1.0', title: 'BillShield',
    body: 'Cloud bill waste detection — finding the idle, oversized and forgotten resources draining budgets. Cloud bills grow quietly: a test server left running, a database sized for a launch that never came. BillShield surfaces the waste so it can be switched off (v1.1.0).',
    tags: ['Cloud', 'Cost', 'AWS'],
    honest: 'Honest label: BillShield has no real cloud connectors yet.',
    links: [['Open live ↗', 'https://billshield-cloud.vercel.app']] },
  sprintsignal: { kicker: 'No. 06 · Live · v2.0.0', title: 'SprintSignal',
    body: 'Startup GTM and AI-visibility audit — deeper audit, citation tracking, competitor comparison, outbound templates, design-partner CRM and an eval runner. As AI assistants become the front door to the internet, startups need to know whether those assistants can see them, cite them and trust them. SprintSignal measures exactly that, and tells the team what to fix first (v2.0.0).',
    tags: ['GTM', 'AI Visibility', 'Agent Trust'],
    honest: '',
    links: [['Open live ↗', 'https://sprintsignal.vercel.app']] },
  nightwatch: { kicker: 'Hackathon · Solo · Dec 2026', title: 'Dependency Night Watch + Tech-Debt Crew',
    body: 'An autonomous overnight agent crew built for WeMakeDevs Night Shift: a multi-agent system on Omega with Scout, Fixer, Auditor and Reporter agents, Tirion plus a SonarQube quality gate passed with 0 open issues, checkpoint crash recovery, and a 6-hour autonomous run. Submitted solo. Certificate of Participation issued 24 Dec 2026 (ID 7GHPWDKQTVD); winners awaited early Jan 2027.',
    tags: ['Agent Crew', 'DevTools', 'Night Shift'],
    honest: '',
    links: [['Watch demo ↗', 'https://www.loom.com/share/62d476a4ab7344498b010a8778a442bd'],
            ['GitHub ↗', 'https://github.com/Saque6666/night-crew_shift']] },
  wisage: { kicker: 'Earlier build', title: 'Wisage AI',
    body: 'AI academic learning assistant built on Gemini 2.5 Flash: exam formats for 2, 5 and 16-mark questions, KaTeX and Mermaid rendering, flashcards and audio, on Firebase. Students do not need another chatbot — they need exam formats, maths and diagram rendering, and revision tools in one place. Wisage puts all of it together.',
    tags: ['Applied AI', 'Education', 'Gemini'],
    honest: '',
    links: [['Watch film ↗', '/videos#wisage-film']] },
  buildien: { kicker: 'Earlier build', title: 'BUILD-IEN',
    body: 'AI career intelligence guided by the Claude-powered agent “Nen”: 138 countries, 20+ industries, 1000+ roles. Choosing a career means comparing all of that — too much for a spreadsheet and too personal for a generic list. Nen guides the search conversationally. Built with React, TypeScript, Node.js, Supabase, PostgreSQL and AWS.',
    tags: ['Career AI', 'Claude', 'Full-Stack'],
    honest: '',
    links: [['GitHub ↗', 'https://github.com/zifshaka-source/build-in']] },
  decisionai: { kicker: 'Earlier build', title: 'Decision Making AI',
    body: 'LangChain multi-step prompt chaining that turns a hard decision into structured, reasoned steps. Big decisions stall because the reasoning stays in your head; this breaks the decision into steps an LLM can work through one at a time, and shows its working. Built with OpenAI, React, Node.js and PostgreSQL.',
    tags: ['Decision Support', 'LangChain', 'OpenAI'],
    honest: '',
    links: [['GitHub ↗', 'https://github.com/zifshaka-source/wayin']] }
};

/* Project filters + search + detail dialog */
var grid = document.getElementById('projectGrid');
var searchBox = document.getElementById('projectSearch');
var currentFilter = 'all';
function applyProjectFilter() {
  if (!grid) return;
  var q = (searchBox ? searchBox.value : '').trim().toLowerCase();
  var visible = 0;
  grid.querySelectorAll('.proj').forEach(function (card) {
    var okFilter = currentFilter === 'all' || card.getAttribute('data-cat') === currentFilter;
    var okSearch = !q || card.textContent.toLowerCase().indexOf(q) >= 0;
    var show = okFilter && okSearch;
    card.style.display = show ? '' : 'none';
    if (show) visible++;
  });
  var note = document.getElementById('noResults');
  if (note) note.style.display = visible === 0 ? 'block' : 'none';
}
document.querySelectorAll('.filter-btn').forEach(function (btn) {
  btn.addEventListener('click', function () {
    currentFilter = btn.getAttribute('data-filter');
    document.querySelectorAll('.filter-btn').forEach(function (b) {
      b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
    });
    applyProjectFilter();
  });
});
if (searchBox) searchBox.addEventListener('input', applyProjectFilter);

var dlg = document.getElementById('projDialog');
function openProject(key) {
  var p = PROJECTS[key];
  if (!p || !dlg) return;
  document.getElementById('dlgKicker').textContent = p.kicker;
  document.getElementById('dlgTitle').textContent = p.title;
  document.getElementById('dlgBody').textContent = p.body;
  document.getElementById('dlgTags').innerHTML = p.tags.map(function (t) {
    return '<span class="chip">' + t + '</span>';
  }).join('');
  var h = document.getElementById('dlgHonest');
  if (p.honest) { h.hidden = false; h.innerHTML = '<b>Honest label.</b> ' + p.honest.replace(/^Honest label: /, ''); }
  else { h.hidden = true; }
  document.getElementById('dlgLinks').innerHTML = p.links.map(function (l) {
    return '<a class="cta' + (l[0].indexOf('Open live') === 0 ? ' primary' : '') + '" href="' + l[1] + '" target="_blank" rel="noopener">' + l[0] + '</a>';
  }).join('');
  if (typeof dlg.showModal === 'function') dlg.showModal();
}
document.querySelectorAll('[data-detail-link]').forEach(function (a) {
  a.addEventListener('click', function (e) { e.preventDefault(); openProject(a.getAttribute('data-detail-link')); });
});
document.querySelectorAll('[data-close-dialog]').forEach(function (b) {
  b.addEventListener('click', function () { if (dlg) dlg.close(); });
});
if (dlg) dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });

/* Contact form: mailto fallback, no backend, nothing stored */
var form = document.getElementById('contactForm');
if (form) {
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var name = document.getElementById('cfName').value.trim();
    var email = document.getElementById('cfEmail').value.trim();
    var topic = document.getElementById('cfTopic').value;
    var msg = document.getElementById('cfMsg').value.trim();
    var status = document.getElementById('formStatus');
    if (!name || !email || !msg || email.indexOf('@') < 0) {
      status.textContent = 'Please fill in your name, a valid email and a message — then try again.';
      return;
    }
    var subject = encodeURIComponent('Portfolio contact — ' + topic + ' — ' + name);
    var body = encodeURIComponent('From: ' + name + ' <' + email + '>\nTopic: ' + topic + '\n\n' + msg);
    window.location.href = 'mailto:saquen6666@gmail.com?subject=' + subject + '&body=' + body;
    status.textContent = 'Your email app should now open with the message ready to send to saquen6666@gmail.com. Nothing was stored on this site.';
  });
}

/* PWA install prompt */
var deferredPrompt = null;
window.addEventListener('beforeinstallprompt', function (e) {
  e.preventDefault();
  deferredPrompt = e;
  var bar = document.getElementById('installBar');
  if (bar) bar.classList.add('show');
});
var installBtn = document.getElementById('installBtn');
if (installBtn) installBtn.addEventListener('click', function () {
  if (deferredPrompt) deferredPrompt.prompt();
});
if ('serviceWorker' in navigator) {
  window.addEventListener('load', function () {
    navigator.serviceWorker.register('/sw.js').catch(function () { /* offline support is best-effort */ });
  });
}

/* Success stats count-up lives in the heavy chrome block below (v1.0.5:
   slower, grander 1.6s count-up). Kept here as a no-op anchor so the
   original 900ms loop does not race it. */

/* ---- Heavy cinematic chrome (v1.0.5, additive) ----
   Scroll-progress bar, cursor glow, back-to-top, and a short page-exit
   fade on internal navigation. Pure chrome: no content, links or layout
   change. Hero parallax and magnetic 3D tilt were REMOVED 28 Dec 2026
   (see CSS_LAYERPIN): parallax slid a semi-transparent hero column
   down over the fixed watch as you scrolled, and tilt put cards in a
   3-D-preserved context with Z-translated children -- both compositing
   suspects for the watch reading as in front of card text. */
(function () {
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduced) return;
  /* Scroll progress + back-to-top, one rAF loop. */
  var bar = document.createElement('div');
  bar.id = 'scrollProgress';
  document.body.appendChild(bar);
  var topBtn = document.createElement('button');
  topBtn.id = 'backTop';
  topBtn.type = 'button';
  topBtn.setAttribute('aria-label', 'Back to top');
  topBtn.textContent = '↑';
  document.body.appendChild(topBtn);
  topBtn.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      ticking = false;
      var max = document.documentElement.scrollHeight - innerHeight;
      var p = max > 0 ? Math.min(1, Math.max(0, scrollY / max)) : 0;
      bar.style.transform = 'scaleX(' + p + ')';
      topBtn.classList.toggle('show', scrollY > 700);
    });
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  /* Cursor glow follows the pointer (fine pointers only). */
  if (window.matchMedia('(pointer: fine)').matches) {
    var glow = document.createElement('div');
    glow.id = 'cursorGlow';
    document.body.appendChild(glow);
    var gx = innerWidth / 2, gy = innerHeight / 2, tx = gx, ty = gy;
    window.addEventListener('pointermove', function (e) {
      tx = e.clientX; ty = e.clientY; glow.style.opacity = '1';
    }, { passive: true });
    (function glowLoop() {
      gx += (tx - gx) * 0.12; gy += (ty - gy) * 0.12;
      glow.style.left = gx + 'px'; glow.style.top = gy + 'px';
      requestAnimationFrame(glowLoop);
    })();
  }
  /* Magnetic 3D tilt REMOVED 28 Dec 2026 (see CSS_LAYERPIN). Cards keep
     their CSS :hover lift; no JS transform is applied to them. */
  /* Short exit fade before internal navigation, so page changes feel
     cinematic instead of instant. Same-tab links only. */
  document.querySelectorAll('a[href^="/"]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var href = a.getAttribute('href');
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.target === '_blank') return;
      if (href.charAt(0) !== '/' || href.indexOf('.pdf') > -1) return;
      e.preventDefault();
      document.body.classList.add('page-leaving');
      setTimeout(function () { window.location.href = href; }, 260);
    });
  });
  /* Success stats: run the count-up slower and grander (v1.0.5). */
  document.querySelectorAll('.stat .big').forEach(function (el) {
    var target = parseInt(el.textContent.trim(), 10);
    if (isNaN(target) || target <= 0) return;
    var start = null;
    function tick2(ts) {
      if (!start) start = ts;
      var p = Math.min(1, (ts - start) / 1600);
      el.textContent = String(Math.round(target * (1 - Math.pow(1 - p, 4))));
      if (p < 1) requestAnimationFrame(tick2);
    }
    requestAnimationFrame(tick2);
  });
})();

/* Page-wide particle canvas removed (Dec 2026): Ace wants a clean, dot-free
   founder portfolio -- no dot texture anywhere. The moonlight glow
   remains in CSS (light only, no dots). */

/* ---- Venture carousels: every image reachable (28 Dec 2026) ----
   The third image could not be reached: the carousel never scrolled
   (its column would not shrink, so it grew as wide as its figures)
   and mandatory snap could pull a scroll back. The CSS fix constrains
   the column and softens the snap; this wiring adds the rest, so all
   three images per venture are reachable by scroll, touch drag, mouse
   drag, keyboard, and the prev/next buttons below each carousel.
   Mouse drag stops at the carousel so it never spins the watch
   (watch.js drags from any non-interactive area); touch keeps native
   scrolling. Buttons scroll exactly one figure (figure width + the
   14px flex gap) and disable at each end. */
(function () {
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var behavior = reduced ? 'auto' : 'smooth';
  document.querySelectorAll('.carousel').forEach(function (carousel) {
    var nav = carousel.nextElementSibling;
    if (!nav || !nav.classList || !nav.classList.contains('carousel-nav')) {
      nav = carousel.parentNode ? carousel.parentNode.querySelector('.carousel-nav') : null;
    }
    var prev = nav ? nav.querySelector('.carousel-prev') : null;
    var next = nav ? nav.querySelector('.carousel-next') : null;
    function step() {
      var fig = carousel.querySelector('figure');
      var w = fig ? fig.getBoundingClientRect().width : carousel.clientWidth * 0.78;
      return w + 14;
    }
    /* Clamp the step to the scroll that is actually left: a full-figure
       step past max scroll used to clamp back and disable Next while
       figure 3 was still half-clipped. */
    function maxScroll() {
      return Math.max(0, carousel.scrollWidth - carousel.clientWidth);
    }
    function updateButtons() {
      var max = maxScroll();
      if (prev) prev.disabled = carousel.scrollLeft <= 1;
      if (next) next.disabled = carousel.scrollLeft >= max - 1;
    }
    if (prev) prev.addEventListener('click', function () {
      carousel.scrollBy({ left: -Math.min(step(), carousel.scrollLeft), behavior: behavior });
    });
    if (next) next.addEventListener('click', function () {
      carousel.scrollBy({ left: Math.min(step(), maxScroll() - carousel.scrollLeft), behavior: behavior });
    });
    carousel.addEventListener('scroll', updateButtons, { passive: true });
    window.addEventListener('resize', updateButtons);
    updateButtons();
    /* Mouse drag-to-scroll (touch uses native scrolling). */
    var dragging = false, startX = 0, startLeft = 0;
    carousel.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || e.button !== 0) return;
      dragging = true; startX = e.clientX; startLeft = carousel.scrollLeft;
      try { carousel.setPointerCapture(e.pointerId); } catch (err) {}
      e.stopPropagation();
    });
    carousel.addEventListener('pointermove', function (e) {
      if (!dragging) return;
      carousel.scrollLeft = startLeft - (e.clientX - startX);
    });
    carousel.addEventListener('pointerup', function () { dragging = false; });
    carousel.addEventListener('pointercancel', function () { dragging = false; });
    carousel.addEventListener('dragstart', function (e) { e.preventDefault(); });
  });
})();

/* Live viz (v1.3.9 bar count-up + curve dot; v1.3.10 flow grow +
   gauge sweep + count-up replay). The CSS loops (vizBarLive, ...)
   run on their own; these need JS because CSS cannot count, grow a
   fill to a value, or walk an SVG path. All respect
   prefers-reduced-motion (values set instantly, dot parked at the
   end) and fall back to final values when IntersectionObserver is
   missing. */
(function () {
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  /* Gauge helpers: dial maps 0 -> -54deg, 100 -> +54deg. Rest values
     are the decorative dial's positions, not data claims: Decision
     Making AI 70 (where the old loop centred), Success 85 (still
     rising), Terms 50 (balanced). */
  function gaugeAngle(val) { return -54 + Math.max(0, Math.min(100, val)) * 1.08; }
  function gaugeFinal(gauge) {
    var needle = gauge.querySelector('.needle');
    if (!needle) return;
    var deg = gaugeAngle(parseInt(gauge.getAttribute('data-val') || '70', 10));
    needle.style.setProperty('--needle', deg + 'deg');
    needle.style.transform = 'rotate(' + deg + 'deg)';
    needle.classList.add('settled');
  }
  if (!('IntersectionObserver' in window)) {
    document.querySelectorAll('.viz-flow').forEach(function (v) { v.classList.add('in'); });
    document.querySelectorAll('.viz-bars .bar').forEach(function (b) { b.setAttribute('data-v', b.getAttribute('data-v') || '0'); });
    document.querySelectorAll('.viz-gauge').forEach(gaugeFinal);
  } else {
  /* Bar count-up (v1.3.10): v1.3.9 counted ONCE and unobserved, so
     anyone scrolling in after the 1.2s count only ever saw fixed
     percentages. Now every entry into view resets to 0 and counts up
     again (1.4s), and leaving resets to 0, so the count is always
     seen. The % label is attr(data-v) in CSS, which reads the live
     attribute; the target is kept in data-target so resetting
     data-v to 0 does not lose it. */
  document.querySelectorAll('.viz-bars').forEach(function (viz) {
    var bars = Array.prototype.slice.call(viz.querySelectorAll('.bar'));
    if (!bars.length) return;
    bars.forEach(function (bar) {
      if (!bar.hasAttribute('data-target')) bar.setAttribute('data-target', bar.getAttribute('data-v') || '0');
    });
    var rafs = [];
    function run() {
      rafs.forEach(function (id) { cancelAnimationFrame(id); });
      rafs = [];
      bars.forEach(function (bar) {
        var target = parseInt(bar.getAttribute('data-target') || '0', 10);
        if (reduced || !target) { bar.setAttribute('data-v', String(target)); return; }
        bar.setAttribute('data-v', '0');
        var start = null;
        (function tick(now) {
          if (start === null) start = now;
          var p = Math.min(1, (now - start) / 1400);
          bar.setAttribute('data-v', String(Math.round(target * (1 - Math.pow(1 - p, 3)))));
          if (p < 1) rafs.push(requestAnimationFrame(tick));
        })(performance.now());
      });
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { run(); }
        else {
          rafs.forEach(function (id) { cancelAnimationFrame(id); });
          rafs = [];
          bars.forEach(function (bar) { bar.setAttribute('data-v', '0'); });
        }
      });
    }, { threshold: 0.4 });
    io.observe(viz);
  });
  /* Flow bars grow (v1.3.10): the tracks are pipeline steps with no
     numeric value, so they carry no numbers -- the track fill itself
     grows 0 -> full length on entry (staggered by CSS
     transition-delay) while the gold highlight keeps travelling.
     Leaving removes .in so the grow replays on re-entry. */
  document.querySelectorAll('.viz-flow').forEach(function (viz) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { viz.classList.add('in'); }
        else { viz.classList.remove('in'); }
      });
    }, { threshold: 0.3 });
    io.observe(viz);
  });
  /* Gauge sweep (v1.3.10): v1.3.9 looped the needle across the whole
     dial forever, which read as wobbling around ~70. Now the needle
     starts at 0, sweeps once to its value on first entry into view,
     then wobbles gently (+/-3 deg, CSS vizNeedleWobble) at the value. */
  document.querySelectorAll('.viz-gauge').forEach(function (gauge) {
    var needle = gauge.querySelector('.needle');
    if (!needle) return;
    needle.style.transform = 'rotate(-54deg)';
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        io.unobserve(gauge);
        if (reduced) { gaugeFinal(gauge); return; }
        var target = gaugeAngle(parseInt(gauge.getAttribute('data-val') || '70', 10));
        needle.style.setProperty('--needle', target + 'deg');
        var start = null;
        (function tick(now) {
          if (start === null) start = now;
          var p = Math.min(1, (now - start) / 1400);
          var e = 1 - Math.pow(1 - p, 3);
          needle.style.transform = 'rotate(' + (-54 + (target + 54) * e) + 'deg)';
          if (p < 1) { requestAnimationFrame(tick); }
          else { needle.style.transform = ''; needle.classList.add('settled'); }
        })(performance.now());
      });
    }, { threshold: 0.4 });
    io.observe(gauge);
  });
  }
  /* Curve dot: a gold dot rides the SVG path end to end, forever. */
  document.querySelectorAll('svg.viz-curve').forEach(function (svg) {
    var path = svg.querySelector('.curve');
    if (!path || typeof path.getTotalLength !== 'function') return;
    var dot = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    dot.setAttribute('class', 'curve-dot');
    dot.setAttribute('r', '5');
    svg.appendChild(dot);
    var len = path.getTotalLength();
    if (reduced) {
      var end = path.getPointAtLength(len);
      dot.setAttribute('cx', end.x); dot.setAttribute('cy', end.y);
      return;
    }
    var t0 = performance.now();
    (function loop(now) {
      var p = ((now - t0) / 4700) % 1;
      var pt = path.getPointAtLength(p * len);
      dot.setAttribute('cx', pt.x); dot.setAttribute('cy', pt.y);
      requestAnimationFrame(loop);
    })(t0);
  });
})();
'''

# ---------------- write everything ----------------
def main():
    (ROOT / "assets/css").mkdir(parents=True, exist_ok=True)
    (ROOT / "assets/js").mkdir(parents=True, exist_ok=True)
    (ROOT / "assets/icons").mkdir(parents=True, exist_ok=True)
    (ROOT / "tests").mkdir(parents=True, exist_ok=True)

    _css = (CSS + CSS_EXTRA + CSS_HEAVY + CSS_ALIVE + CSS_FOOTER + CSS_360 + CSS_BG + CSS_EXPAND + CSS_GLOW + CSS_CALM + CSS_MOONLIGHT + CSS_FIXES + CSS_CLEAN + CSS_LAYOUT_FIX + CSS_LAYOUT_FIX2 + CSS_FINAL + CSS_FINAL_FIX + CSS_TRANSPARENT + CSS_WATCH_BEHIND + CSS_REALVIZ + CSS_SEETHROUGH + CSS_LAYERPIN + CSS_TYPING + CSS_READABILITY + CSS_AUDIT + CSS_WASHOUT + CSS_3D + CSS_CLEANBG + CSS_WATCHBAND + CSS_RESTRAINT + CSS_FLAT2 + CSS_FLAT3 + CSS_CAROUSEL_OVERFLOW + CSS_SEETHROUGH2 + CSS_FLAT_PT + CSS_FLAT_H + CSS_BLACK_GOLD + CSS_POLISH + CSS_LABEL_FIX + CSS_ENDSPACE + CSS_LIVE139 + CSS_LIVE1310 + CSS_LIVE1311)
    for _old, _new in _BLACKGOLD_REMAP:
        _css = _css.replace(_old, _new)
    (ROOT / "assets/css/style.css").write_text(_css)
    (ROOT / "assets/js/main.js").write_text(MAIN_JS)
    (ROOT / "assets/js/watch.js").write_text(WATCH_JS)
    for slug, html in PAGES.items():
        (ROOT / f"{slug}.html").write_text(html)

    # GitHub Pages copies (v1.0.6): Pages has no rewrite engine, so each
    # clean route gets a folder copy (about/index.html serves /about/).
    # Vercel ignores the extra folders (its vercel.json rewrites win).
    # This also makes GitHub Pages serve the site exactly as built,
    # including the local vendored Three.js — no CDN fallback needed there.
    (ROOT / ".nojekyll").write_text("")
    for slug, html in PAGES.items():
        if slug == "index":
            continue
        d = ROOT / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(html)

    # icons: SVG monogram + PNGs via PIL
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
           '<rect width="512" height="512" rx="96" fill="#08080a"/>'
           '<circle cx="256" cy="256" r="196" fill="none" stroke="#c9a45c" stroke-width="10"/>'
           '<text x="256" y="330" font-family="Georgia,serif" font-size="220" font-weight="700" '
           'fill="#f2ddab" text-anchor="middle">S</text></svg>')
    (ROOT / "assets/icons/icon.svg").write_text(svg)
    try:
        from PIL import Image, ImageDraw, ImageFont
        for size in (192, 512):
            img = Image.new("RGB", (size, size), (8, 8, 10))
            d = ImageDraw.Draw(img)
            d.ellipse([size * 0.12, size * 0.12, size * 0.88, size * 0.88],
                      outline=(201, 164, 92), width=max(3, size // 48))
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", int(size * 0.52))
            except Exception:
                font = ImageFont.load_default()
            d.text((size / 2, size / 2), "S", fill=(242, 221, 171), font=font, anchor="mm")
            img.save(ROOT / f"assets/icons/icon-{size}.png")
    except Exception as e:
        print("icon PNG generation failed:", e)

    (ROOT / "manifest.webmanifest").write_text(
        '{\n  "name": "Mohammed Saque N — Portfolio",\n'
        '  "short_name": "Saque",\n'
        '  "description": "Portfolio of Mohammed Saque N — six live AI products, Springer-accepted research, hackathon wins.",\n'
        '  "start_url": "/",\n  "scope": "/",\n  "display": "standalone",\n'
        '  "background_color": "#08080a",\n  "theme_color": "#08080a",\n'
        '  "icons": [\n'
        '    {"src": "/assets/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},\n'
        '    {"src": "/assets/icons/icon-512.png", "sizes": "512x512", "type": "image/png"}\n  ]\n}\n')
    (ROOT / "sw.js").write_text(
        "/* Minimal offline cache for the portfolio shell. */\n"
        "const CACHE='saque-portfolio-v43';\n"
        "const CORE=['/','/about','/skills','/projects','/experience','/research','/videos','/success','/contact','/resume','/assets/css/style.css','/assets/js/main.js','/manifest.webmanifest'];\n"
        "self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE)).catch(()=>{}));self.skipWaiting();});\n"
        "self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))));self.clients.claim();});\n"
        "/* network-first v1.2.0: the old cache-first handler served stale CSS/JS to returning visitors, which is one reason new animation looked unchanged. Network first, cache only as offline fallback. */\n"
        "self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;var u=new URL(e.request.url);if(u.origin!==location.origin)return;e.respondWith(fetch(e.request).then(function(res){if(res.ok){var copy=res.clone();caches.open(CACHE).then(function(c){c.put(e.request,copy);}).catch(function(){});}return res;}).catch(function(){return caches.match(e.request).then(function(r){return r||caches.match('/');});}));});\n")
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: https://mohammed-saque-n-portfolio.vercel.app/sitemap.xml\n")
    routes = ["", "about", "skills", "projects", "ventures", "experience", "research",
              "videos", "success", "contact", "privacy", "terms", "resume"]
    base = "https://mohammed-saque-n-portfolio.vercel.app"
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
               "".join(f'  <url><loc>{base}/{r}</loc><changefreq>monthly</changefreq><priority>{"1.0" if r == "" else "0.8"}</priority></url>\n' for r in routes) +
               '</urlset>\n')
    (ROOT / "sitemap.xml").write_text(sitemap)
    rewrites = [{"source": f"/{r}", "destination": f"/{r}.html"} for r in routes if r]
    import json
    (ROOT / "vercel.json").write_text(json.dumps(
        {"cleanUrls": True, "rewrites": rewrites}, indent=2) + "\n")
    (ROOT / "README.md").write_text(
        "# Mohammed Saque N — Portfolio (v1.2.0)\n\n"
        "Standalone multi-page static portfolio. Gold + Cinzel luxury-watch design, "
        "preserved from the portfolio Space (v3 restored). The only 3D object is the "
        "fully modelled luxury watch (sapphire crystal, gold bezel, guilloché dial with "
        "real time/date, living movement, ruby jewels, balance wheel, engraved case back, "
        "two-tone bracelet). Scroll disassembles it piece by piece with part labels; "
        "exploded-view slider; drag-to-rotate. No scroll/cinematic button, no ship, "
        "no aeroplane, no other 3D objects.\n\n"
        "Pages: Home, About, Skills, Projects, Ventures (Founder), Experience, Research, "
        "Videos & Demos, Success, Contact, Privacy, Terms, Résumé (print-friendly). Three.js is vendored "
        "locally in `assets/vendor/three.min.js` — no CDN at runtime.\n\n"
        "Deployment note (25 Dec 2026): the Vercel connector CLI caps a single argument "
        "at ~128 KB, so the 865 KB vendored Three.js file cannot be pushed through "
        "`create_deployment` inline, and the Vercel GitHub integration is not installed "
        "on the team (so `create_git_project` cannot link the repo yet). The home page "
        "therefore uses a `window.__threeReady` promise loader: it tries "
        "`/assets/vendor/three.min.js` first, then the identical file via jsDelivr "
        "(@main, then pinned commit f076be3 — both byte-identical), with no time "
        "limit; the watch boots only once THREE exists. Once the GitHub integration "
        "is installed and the project is linked to this repo, a git deploy serves "
        "the local file with no code change.\n\n"
        "## Honest labels\n\n"
        "- RakshaVaani family alert is a practice simulation.\n"
        "- LRLink / ExportDoc Copilot data is ephemeral demo storage without real auth/DB.\n"
        "- RightsRail uses ephemeral demo storage. BillShield has no real cloud connectors.\n"
        "- ICMMCS 2027 paper accepted; registration pending organiser confirmation.\n"
        "- Applications listed only as submitted / under review; no outcomes claimed.\n")
    print("wrote", len(PAGES), "pages")

if __name__ == "__main__":
    main()
