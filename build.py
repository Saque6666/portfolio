#!/usr/bin/env python3
"""Generate Mohammed Saque N's multi-page portfolio from the restored v3
Space design (gold + Cinzel luxury watch). Reuses the v3 CSS and the
fully-modelled 3D watch scene verbatim; adds real separate pages."""
import re, pathlib

ROOT = pathlib.Path(__file__).parent
V3 = pathlib.Path.home() / "workspace/ts-spaces/mohammed-saque-n-portfolio/index.html"
v3 = V3.read_text()

CSS = re.search(r"<style>(.*?)</style>", v3, re.S).group(1)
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
# accelerate as the movement opens, and a livelier balance wheel and dust.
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
    # sway and breathing, a longer 3s intro, brighter dust — and one full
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

# Watch on every page (v1.1.0, additive): the watch animation only ever
# appeared on Home -- the other 11 pages never loaded Three.js at all
# (the test suite even asserted that). Now every subpage carries the
# SAME 3D watch, in a compact hero banner (mini mode): same scene,
# same parts, same disassembly, same 360-degree turntable and drag --
# only the renderer is sized to the banner instead of the full window,
# the watch is centred (no side-to-side scroll travel) and scaled to
# fit the banner, and part labels are positioned inside the banner.
# No new 3D objects, no content change.
WATCH_MINI = [
    ("var stage=document.getElementById('stage');",
     "var stage=document.getElementById('stage');\n"
     "var mini=stage&&stage.dataset&&stage.dataset.mode==='mini';\n"
     "function stageSize(){if(mini){var r=stage.getBoundingClientRect();"
     "return{w:Math.max(320,r.width||innerWidth),h:Math.max(300,r.height||innerHeight)};}"
     "return{w:innerWidth,h:innerHeight};}"),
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
     "var p=scrollProgress(),mobile=(mini?stageSize().w:innerWidth)<821;"),
    ("var targetX=mobile?0:side*3.0,targetY=mobile?3.2:0;",
     "var targetX=mini?0:(mobile?0:side*3.0),targetY=mini?0:(mobile?3.2:0);"),
    ("watch.scale.setScalar((mobile?0.46:0.84)*(1-e*0.08)*(0.62+0.38*introE)*(1+Math.sin(t*1.1)*0.03));",
     "watch.scale.setScalar((mini?0.72:(mobile?0.46:0.84))*(1-e*0.08)*(0.62+0.38*introE)*(1+Math.sin(t*1.1)*0.03));"),
    ("    var showLabels=e>0.45&&!mobile;",
     "    var showLabels=e>0.45&&!mobile;\n"
     "    var _lw=mini?stageSize().w:innerWidth,_lh=mini?stageSize().h:innerHeight;"),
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
body.subpage{background:radial-gradient(1100px 700px at 68% 12%,rgba(201,164,92,.12),transparent 60%),radial-gradient(900px 900px at 15% 90%,rgba(70,80,110,.14),transparent 60%),#08080a}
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
dialog#projDialog p{line-height:1.7;color:#d8d0bf;font-size:15px}
dialog#projDialog .dlg-close{float:right;background:none;border:1px solid var(--line);color:var(--gold2);border-radius:999px;width:44px;height:44px;font-size:18px;cursor:pointer}
.honest{border-left:3px solid var(--gold);background:rgba(201,164,92,.08);border-radius:0 12px 12px 0;padding:14px 18px;margin-top:18px;font-size:14px;line-height:1.65;color:#d8d0bf}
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
.hero .col,.page-hero .col{will-change:transform}
nav{animation:navDrop .9s cubic-bezier(.2,.7,.2,1) .15s both}
@keyframes navDrop{from{opacity:0;transform:translateY(-18px)}to{opacity:1;transform:none}}
h1,h2{will-change:transform}
.page-hero h1,.hero h1{animation:heroTitle 1.2s cubic-bezier(.16,.7,.2,1) .2s both}
@keyframes heroTitle{0%{opacity:0;transform:translateY(46px);letter-spacing:.12em}100%{opacity:1;transform:none}}
.page-hero .rule,.hero .rule{animation:ruleSweep 1.4s cubic-bezier(.2,.7,.2,1) .55s both}
@keyframes ruleSweep{0%{transform:scaleX(0);opacity:0}100%{transform:scaleX(1);opacity:1}}
.eyebrow{animation:eyebrowIn 1s ease .35s both}
@keyframes eyebrowIn{from{opacity:0;letter-spacing:.5em}to{opacity:1}}
.cta,.contact-links a{transition:transform .3s cubic-bezier(.2,.7,.2,1),box-shadow .3s,border-color .3s,background .3s,filter .3s}
.cta:hover,.contact-links a:hover{transform:translateY(-3px) scale(1.02);box-shadow:0 14px 34px rgba(0,0,0,.55),0 0 22px rgba(201,164,92,.28);border-color:var(--gold)}
.cta.primary:hover{filter:brightness(1.12)}
.tilt{transform-style:preserve-3d;transition:transform .35s cubic-bezier(.2,.7,.2,1),border-color .35s,box-shadow .35s}
.tilt:hover{border-color:rgba(201,164,92,.75);box-shadow:0 24px 60px rgba(0,0,0,.6),0 0 0 1px rgba(201,164,92,.25),0 0 34px rgba(201,164,92,.18)}
.tilt .go,.tilt h3{transform:translateZ(24px)}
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
   unchanged. This layer makes motion CONTINUOUS and unmistakable: gold
   dust drifts over every page forever (ambient canvas, wired in main.js),
   each page's signature block loops visibly, entrances are bigger and
   slower, and the watch plays one full open-and-reassemble demo by
   itself if the visitor has not scrolled after 5s. Content, links,
   layout and design tokens do not change. Disabled under
   prefers-reduced-motion. */
#ambient{position:fixed;inset:0;z-index:2;pointer-events:none}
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
@keyframes travelDot{0%{top:0;opacity:0}8%{opacity:1}92%{opacity:1}100%{top:100%;opacity:0}}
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
/* Experience + Success: a gold dot travels down the timeline, forever */
body[data-motion="experience"] .timeline::after,body[data-motion="success"] .timeline::after{content:"";position:absolute;left:-4px;top:0;width:10px;height:10px;border-radius:50%;background:#f2ddab;box-shadow:0 0 18px rgba(242,221,171,.95);animation:travelDot 6s linear infinite}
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
  #ambient,body::after{display:none}
  body[data-motion] .products .product,body[data-motion] .fact,body[data-motion] .skill-detail .chips .chip,body[data-motion] .card-grid .proj,body[data-motion] .timeline::after,body[data-motion] .page-section .panel::after,body[data-motion] .stat .big,body[data-motion] .contact-links a,body[data-motion] .page-hero .rule{animation:none}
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
   fixed watch-controls pill on Home, so it now applies to Home only;
   every other page gets normal padding. One matching animation only:
   a slow gold thread sweeping the footer's top hairline (same gold,
   same language as the .rule and the entrance veil), plus the footer
   rising in through the existing reveal observer when it enters view.
   Disabled under prefers-reduced-motion. */
html{min-height:100%}
body{display:flex;flex-direction:column;min-height:100vh;min-height:100svh}
main{flex:1 0 auto;width:100%}
footer{margin-top:auto;flex-shrink:0;width:100%;padding:34px 6vw 48px;border-top:1px solid rgba(201,164,92,.18);background:linear-gradient(180deg,rgba(201,164,92,.05),transparent 70%)}
body[data-motion="home"] footer{padding-bottom:120px}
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


CSS_MINI = """
/* ---- watch on every page (v1.1.0, additive only) ----
   Compact hero banner carrying the SAME 3D watch on every subpage:
   480px tall (380px on small screens), full width, below the nav and
   above the page hero. The stage/vignette/labels/error/controls live
   INSIDE the banner (absolute, not fixed), so the watch never covers
   page text and the footer needs no extra clearance. Same gold
   language as Home; caption is the page's own line. Disabled under
   prefers-reduced-motion only via the watch itself (reduced-motion
   visitors get drag, no auto-turntable). */
.mini-watch{position:relative;height:480px;overflow:hidden;z-index:3;border-bottom:1px solid rgba(201,164,92,.18);background:radial-gradient(1100px 700px at 68% 42%,rgba(201,164,92,.14),transparent 60%),radial-gradient(900px 900px at 15% 85%,rgba(70,80,110,.16),transparent 60%),radial-gradient(closest-side at 50% 50%,#17171c,#08080a 78%)}
.mini-watch #stage{position:absolute;inset:0;z-index:0}
.mini-watch .vignette{position:absolute;inset:0;z-index:1}
.mini-watch #labels{position:absolute;inset:0;z-index:2}
.mini-watch #err{position:absolute;left:12px;right:12px;bottom:64px;z-index:5}
.mini-watch .controls{position:absolute;left:50%;transform:translateX(-50%);bottom:14px;z-index:10}
.mini-watch .watch-caption{position:absolute;top:20px;left:50%;transform:translateX(-50%);z-index:4;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11px;letter-spacing:.26em;text-transform:uppercase;color:var(--gold2);text-shadow:0 1px 10px #000;white-space:nowrap;pointer-events:none}
@media (max-width:820px){
  .mini-watch{height:380px}
  .mini-watch .watch-caption{font-size:9.5px;letter-spacing:.18em}
  .mini-watch .controls .ctl-hint{display:none}
}
@media print{
  .mini-watch{display:none}
}
"""

NAV = [("Home", "/"), ("About", "/about"), ("Skills", "/skills"),
       ("Projects", "/projects"), ("Experience", "/experience"),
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
          '<a href="/projects">Projects</a><a href="/experience">Experience</a>'
          '<a href="/research">Research</a><a href="/videos">Videos &amp; Demos</a>'
          '<a href="/success">Success</a><a href="/contact">Contact</a>'
          '<a href="/resume">Résumé</a><a href="/privacy">Privacy</a><a href="/terms">Terms</a></div>'
          '<p class="footer-line">© 2026 Mohammed Saque N · SAQUE</p>'
          '<p class="footer-sub">Portfolio v1.1.0 — gold luxury-watch edition</p></footer>')

BASE_DESC = ("Mohammed Saque N — B.Tech Information Technology, builder of six "
             "live AI products, Springer-accepted researcher, hackathon winner.")

MINI_CAPTIONS = {
    "about": "The movement, up close — drag to spin 360°",
    "skills": "Every wheel in its place — drag to spin 360°",
    "projects": "Six movements, running live — drag to spin 360°",
    "experience": "Tested under pressure — drag to spin 360°",
    "research": "Precision, piece by piece — drag to spin 360°",
    "videos": "See it move — drag to spin 360°",
    "success": "The movement, complete — drag to spin 360°",
    "contact": "The movement is running — drag to spin 360°",
    "privacy": "The movement — drag to spin 360°",
    "terms": "The movement — drag to spin 360°",
    "resume": "The movement — drag to spin 360°",
}

def page(slug, title, desc, active, body, extra_head="", body_class="subpage",
         watch=False, motion="", watch_mode="full"):
    stage = ""
    mini_watch = ""
    if watch and watch_mode == "mini":
        mini_watch = ('<div class="mini-watch" role="img" aria-label="The 3D luxury watch — drag to spin it 360 degrees, scroll to open the movement">'
                      '<div id="stage" data-mode="mini" aria-hidden="true"></div>'
                      '<div class="vignette" aria-hidden="true"></div>'
                      '<div id="labels" aria-hidden="true"></div>'
                      '<div id="err" role="alert"></div>'
                      f'<div class="watch-caption">{MINI_CAPTIONS.get(slug, "The movement — drag to spin 360°")}</div>'
                      '<div class="controls" role="group" aria-label="Watch controls">'
                      '<span class="ctl-label">Exploded view</span>'
                      '<input id="explode" type="range" min="0" max="1000" value="0" '
                      'aria-label="Explode the watch" title="Drag to open the movement — scrolling drives it too">'
                      '<button id="spinToggle" type="button" aria-pressed="true" '
                      'title="Pause or resume the 360° turntable — drag the watch to spin it yourself">⟳ 360°: on</button>'
                      '<span class="ctl-hint">Drag the watch to spin it 360°</span>'
                      '<span class="clock" id="clock" title="The watch keeps your real time">--:--:--</span></div></div>')
    elif watch:
        stage = ('<div id="stage" aria-hidden="true"></div>'
                 '<div class="vignette" aria-hidden="true"></div>'
                 '<div id="labels" aria-hidden="true"></div>'
                 '<div id="err" role="alert"></div>')
    scripts = (THREE_LOADER + '\n<script src="/assets/js/watch.js?v=110" defer></script>') if watch else ""
    controls = ('<div class="controls" role="group" aria-label="Watch controls">'
                '<span class="ctl-label">Exploded view</span>'
                '<input id="explode" type="range" min="0" max="1000" value="0" '
                'aria-label="Explode the watch" title="Drag to open the movement — scrolling drives it too">'
                '<button id="spinToggle" type="button" aria-pressed="true" '
                'title="Pause or resume the 360° turntable — drag the watch to spin it yourself">⟳ 360°: on</button>'
                '<span class="ctl-hint">Drag the watch to spin it 360°</span>'
                '<span class="clock" id="clock" title="The watch keeps your real time">--:--:--</span></div>') if watch and watch_mode == "full" else ""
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
<link rel="stylesheet" href="/assets/css/style.css?v=110">
{extra_head}</head>
<body class="{body_class}" data-motion="{motion or slug}">
{stage}
{header(active)}
{mini_watch}
{body}
{FOOTER}
{controls}
<script src="/assets/js/main.js?v=110" defer></script>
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

  <section id="products"><div class="wrap"><div class="col reveal" style="max-width:640px">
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
  </div></div></section>

  <section id="work"><div class="wrap"><div class="col right panel reveal">
    <p class="eyebrow">03 · Proven in Competition</p>
    <h2>Tested under<br><em>pressure.</em></h2>
    <div class="rows">
      <div class="row"><span class="when">2027</span><div><h3>ICMMCS 2027 — Paper accepted</h3><p>“A Reliability-Based Mathematical Framework for Patient-Specific Chemotherapy Selection Under Cardiotoxicity Constraints” — accepted for Springer Lecture Notes in Networks and Systems.</p></div></div>
      <div class="row"><span class="when">2026</span><div><h3>OpenAI × NxtWave Buildathon — Selected</h3><p>Selected to build with OpenAI tooling at the NxtWave buildathon.</p></div></div>
      <div class="row"><span class="when">2026</span><div><h3>Hacktoberfest Chennai — Winner</h3><p>Winning entry at Hacktoberfest Chennai.</p></div></div>
      <div class="row"><span class="when">2026</span><div><h3>WeMakeDevs Night Shift</h3><p>“Dependency Night Watch + Tech-Debt Crew” — an autonomous overnight agent crew, submitted solo with a passing SonarQube quality gate.</p></div></div>
      <div class="row"><span class="when">BUILDS</span><div><h3>Wisage AI · Build-IEN · Decision Making AI</h3><p>Earlier AI builds spanning an academic learning assistant, career intelligence across 138 countries, and multi-step decision support.</p></div></div>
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
    <p class="lede reveal">Mohammed Saque N is a third-year B.Tech Information Technology student who builds production AI products, publishes research, and competes — all at the same time, and all in public.</p>
  </div></div></section>
  <section class="page-section"><div class="wrap"><div class="col panel reveal" style="max-width:760px">
    <p class="eyebrow">The story</p>
    <h2>From India,<br><em>for the world.</em></h2>
    <p>Based in India, Saque studies at C. Abdul Hakeem College of Engineering and Technology, Melvisharam (B.Tech IT, 2024–2028, CGPA 8.5/10) and is a NxtWave CCBP 4.0 Fellow. His work sits where applied AI meets real operations: voice-scam defence, logistics receivables, export documents, royalties, cloud billing and startup go-to-market.</p>
    <p>He does not build demos and call them products. Each of the six products in the collection ships as a complete, installable, multi-page application — brand, header and footer, settings, privacy and terms — and each one is live on the web right now.</p>
    <p>Alongside the products: malware analysis and cybersecurity, competitive hackathons, and research accepted for Springer Lecture Notes in Networks and Systems. The goal is unambiguous — build at the level of the best AI companies in the world, and keep shipping until the work speaks for itself.</p>
    <div class="facts">
      <div class="fact"><div class="k">Education</div><div class="v">B.Tech IT, 2024–2028<span>C. Abdul Hakeem College of Engg. &amp; Tech., Melvisharam</span></div></div>
      <div class="fact"><div class="k">Standing</div><div class="v">CGPA 8.5 / 10<span>NxtWave CCBP 4.0 Fellow</span></div></div>
      <div class="fact"><div class="k">Focus</div><div class="v">Applied AI products<span>Agents · LLM systems · Security</span></div></div>
      <div class="fact"><div class="k">Availability</div><div class="v">Open to relocate<span>Internships &amp; collaborations, worldwide</span></div></div>
      <div class="fact"><div class="k">Email</div><div class="v">saquen6666@gmail.com<span>Replies personally</span></div></div>
      <div class="fact"><div class="k">Elsewhere</div><div class="v">GitHub Saque6666<span>linkedin.com/in/md-saque-n-</span></div></div>
    </div>
    <div class="cta-row"><a class="cta primary" href="/resume.pdf">Download résumé (PDF)</a><a class="cta" href="/projects">See the work</a><a class="cta" href="/contact">Get in touch</a></div>
  </div></div></section>
</main>
"""
PAGES["about"] = page("about", "About — Mohammed Saque N",
                      "About Mohammed Saque N: B.Tech IT student, NxtWave Fellow, builder of six live AI products.",
                      "About", ABOUT_BODY, watch=True, watch_mode="mini")

# ---------------- Skills ----------------
SKILLS_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">The Calibre · Skills</p>
    <h1 class="reveal">The skill<span class="thin">stack.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">Five layers, one movement. Languages at the base, frameworks above them, AI and data carrying the products, and cybersecurity running through everything. Select a layer to inspect it.</p>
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
          <p class="eyebrow">Layer 01 · Languages</p>
          <h2>Python first.<br><em>Fluent across the stack.</em></h2>
          <p>Python is the preferred language for AI and security work, with Java for backend systems and JavaScript / TypeScript carrying the product front ends end to end. SQL and Bash cover data and automation.</p>
          <div class="chips"><span class="chip hot">Python</span><span class="chip">Java</span><span class="chip">JavaScript ES6+</span><span class="chip">TypeScript</span><span class="chip">SQL</span><span class="chip">Bash</span></div>
        </div>
        <div data-detail="frameworks" hidden>
          <p class="eyebrow">Layer 02 · Frameworks</p>
          <h2>Complete products,<br><em>not prototypes.</em></h2>
          <p>React and Next.js on the front end, Node.js and Express.js for APIs, Spring Boot for enterprise-style backend systems — the same stack that carries all six live products.</p>
          <div class="chips"><span class="chip">React</span><span class="chip">Next.js</span><span class="chip">Node.js</span><span class="chip">Express.js</span><span class="chip">Spring Boot</span></div>
        </div>
        <div data-detail="ai" hidden>
          <p class="eyebrow">Layer 03 · AI / ML</p>
          <h2>Intelligence,<br><em>put to work.</em></h2>
          <p>LLM systems and agent crews that do real operational work — detecting voice scams in RakshaVaani, auditing AI visibility in SprintSignal, chaining prompts in Decision Making AI, and running an autonomous overnight crew in Dependency Night Watch.</p>
          <div class="chips"><span class="chip hot">OpenAI API</span><span class="chip">Claude API</span><span class="chip">Google Gemini</span><span class="chip">LangChain</span><span class="chip">Hugging Face</span><span class="chip">Prompt Engineering</span><span class="chip">RAG</span></div>
        </div>
        <div data-detail="data" hidden>
          <p class="eyebrow">Layer 04 · Data &amp; Cloud</p>
          <h2>Deployed,<br><em>and running.</em></h2>
          <p>Relational and document data, caching, backend-as-a-service, containerised services and cloud deployment — plus the tooling that keeps shipping reliable: Git, GitHub Actions, Postman.</p>
          <div class="chips"><span class="chip">PostgreSQL</span><span class="chip">MySQL</span><span class="chip">MongoDB</span><span class="chip">Redis</span><span class="chip">Supabase</span><span class="chip">Firebase / Firestore</span><span class="chip">Docker</span><span class="chip">AWS EC2 / S3 / Lambda</span><span class="chip">Git</span><span class="chip">GitHub</span><span class="chip">GitHub Actions</span><span class="chip">Postman</span></div>
        </div>
        <div data-detail="security" hidden>
          <p class="eyebrow">Layer 05 · Cybersecurity</p>
          <h2>Know the attack.<br><em>Build the shield.</em></h2>
          <p>Malware analysis and cybersecurity fundamentals applied to defence — understanding how fraudulent calls, messages and malicious software actually work, then engineering the detection that stops them.</p>
          <div class="chips"><span class="chip hot">Malware Analysis</span><span class="chip">Cybersecurity Fundamentals</span><span class="chip">Threat Analysis</span><span class="chip">Voice-Scam Defence</span></div>
        </div>
      </div>
    </div>
  </div></section>
  <section class="page-section"><div class="wrap"><div class="col panel reveal" style="max-width:760px">
    <p class="eyebrow">Concepts &amp; coursework</p>
    <h2>The thinking<br><em>underneath.</em></h2>
    <div class="skill-group"><h3>Engineering concepts</h3><div class="chips"><span class="chip">REST APIs</span><span class="chip">Microservices</span><span class="chip">System Design</span><span class="chip">OOP</span><span class="chip">Agile / Scrum</span></div></div>
    <div class="skill-group"><h3>Coursework</h3><div class="chips"><span class="chip">Data Structures &amp; Algorithms</span><span class="chip">Operating Systems</span><span class="chip">DBMS</span><span class="chip">Machine Learning</span><span class="chip">Computer Networks</span><span class="chip">Software Engineering</span><span class="chip">System Design</span></div></div>
    <div class="cta-row"><a class="cta primary" href="/projects">See it in the projects</a><a class="cta" href="/videos">Watch the demos</a></div>
  </div></div></section>
</main>
"""
PAGES["skills"] = page("skills", "Skills — Mohammed Saque N",
                       "The full skill stack: languages, frameworks, AI/ML, data & cloud, cybersecurity, concepts and coursework.",
                       "Skills", SKILLS_BODY, watch=True, watch_mode="mini")

# ---------------- Projects ----------------
PROJECTS_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">The Collection · Projects</p>
    <h1 class="reveal">Every project,<span class="thin">in one place.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">Six live AI products, the earlier AI builds that led to them, and the autonomous agent crew built overnight at WeMakeDevs Night Shift. Search, filter, then open any piece for the full detail.</p>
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
      <article class="proj" data-cat="live" data-proj="rakshavaani"><span class="num">No. 01 · Live · v4.1.2</span><h3>RakshaVaani</h3><p>Voice-scam defence that detects fraudulent calls and messages and protects families in real time.</p><div class="tags"><span class="tag">Applied AI</span><span class="tag">Scam Defence</span><span class="tag">Security</span></div><div class="links"><a href="https://rakshavaani.vercel.app" target="_blank" rel="noopener">Open live ↗</a><a href="#" data-detail-link="rakshavaani">Details →</a></div></article>
      <article class="proj" data-cat="live" data-proj="lrlink"><span class="num">No. 02 · Live · v4.2.1</span><h3>LRLink</h3><p>Verified-receivable scoring and routing for logistics — turning transport documents into creditworthy proof.</p><div class="tags"><span class="tag">Logistics</span><span class="tag">Receivables</span><span class="tag">AI Scoring</span></div><div class="links"><a href="https://lrlink.vercel.app" target="_blank" rel="noopener">Open live ↗</a><a href="#" data-detail-link="lrlink">Details →</a></div></article>
      <article class="proj" data-cat="live" data-proj="exportdoc"><span class="num">No. 03 · Live · v1.1.2</span><h3>ExportDoc Copilot</h3><p>AI copilot for export documentation — checking shipment paperwork before errors become penalties.</p><div class="tags"><span class="tag">Trade</span><span class="tag">Documents</span><span class="tag">AI Copilot</span></div><div class="links"><a href="https://exportdoc-copilot.vercel.app" target="_blank" rel="noopener">Open live ↗</a><a href="#" data-detail-link="exportdoc">Details →</a></div></article>
      <article class="proj" data-cat="live" data-proj="rightsrail"><span class="num">No. 04 · Live · v1.1.2</span><h3>RightsRail</h3><p>Entertainment royalties and metadata rails — tracking who is owed what, across every release.</p><div class="tags"><span class="tag">Royalties</span><span class="tag">Metadata</span><span class="tag">Entertainment</span></div><div class="links"><a href="https://rightsrail-five.vercel.app" target="_blank" rel="noopener">Open live ↗</a><a href="#" data-detail-link="rightsrail">Details →</a></div></article>
      <article class="proj" data-cat="live" data-proj="billshield"><span class="num">No. 05 · Live · v1.1.0</span><h3>BillShield</h3><p>Cloud bill waste detection — finding the idle, oversized and forgotten resources draining budgets.</p><div class="tags"><span class="tag">Cloud</span><span class="tag">Cost</span><span class="tag">AWS</span></div><div class="links"><a href="https://billshield-cloud.vercel.app" target="_blank" rel="noopener">Open live ↗</a><a href="#" data-detail-link="billshield">Details →</a></div></article>
      <article class="proj" data-cat="live" data-proj="sprintsignal"><span class="num">No. 06 · Live · v2.0.0</span><h3>SprintSignal</h3><p>Startup GTM and AI-visibility audit — citation tracking, competitor comparison, outbound templates, design-partner CRM and an eval runner.</p><div class="tags"><span class="tag">GTM</span><span class="tag">AI Visibility</span><span class="tag">Agent Trust</span></div><div class="links"><a href="https://sprintsignal.vercel.app" target="_blank" rel="noopener">Open live ↗</a><a href="#" data-detail-link="sprintsignal">Details →</a></div></article>
      <article class="proj" data-cat="hackathon" data-proj="nightwatch"><span class="num">Hackathon · Solo · Dec 2026</span><h3>Dependency Night Watch + Tech-Debt Crew</h3><p>An autonomous overnight agent crew built for WeMakeDevs Night Shift — submitted solo with a passing SonarQube quality gate and a Certificate of Participation.</p><div class="tags"><span class="tag">Agent Crew</span><span class="tag">DevTools</span><span class="tag">Night Shift</span></div><div class="links"><a href="https://www.loom.com/share/62d476a4ab7344498b010a8778a442bd" target="_blank" rel="noopener">Watch demo ↗</a><a href="https://github.com/Saque6666/night-crew_shift" target="_blank" rel="noopener">GitHub ↗</a><a href="#" data-detail-link="nightwatch">Details →</a></div></article>
      <article class="proj" data-cat="earlier" data-proj="wisage"><span class="num">Earlier build</span><h3>Wisage AI</h3><p>AI academic learning assistant — exam formats for 2, 5 and 16-mark questions, KaTeX and Mermaid rendering, flashcards and audio.</p><div class="tags"><span class="tag">Applied AI</span><span class="tag">Education</span><span class="tag">Gemini</span></div><div class="links"><a href="#" data-detail-link="wisage">Details →</a></div></article>
      <article class="proj" data-cat="earlier" data-proj="buildien"><span class="num">Earlier build</span><h3>Build-IEN</h3><p>AI career intelligence across 138 countries, 20+ industries and 1000+ roles, guided by the Claude-powered agent “Nen”.</p><div class="tags"><span class="tag">Career AI</span><span class="tag">Claude</span><span class="tag">Full-Stack</span></div><div class="links"><a href="https://github.com/zifshaka-source/build-in" target="_blank" rel="noopener">GitHub ↗</a><a href="#" data-detail-link="buildien">Details →</a></div></article>
      <article class="proj" data-cat="earlier" data-proj="decisionai"><span class="num">Earlier build</span><h3>Decision Making AI</h3><p>LangChain multi-step prompt chaining that turns a hard decision into structured, reasoned steps.</p><div class="tags"><span class="tag">Decision Support</span><span class="tag">LangChain</span><span class="tag">OpenAI</span></div><div class="links"><a href="https://github.com/zifshaka-source/wayin" target="_blank" rel="noopener">GitHub ↗</a><a href="#" data-detail-link="decisionai">Details →</a></div></article>
    </div>
    <p class="empty-note" id="noResults">No projects match that search. Try a different word, or clear the search.</p>
    <div class="honest"><b>Honest labels.</b> The family alert in RakshaVaani is a practice simulation. LRLink and ExportDoc Copilot use ephemeral demo storage without real auth or a database. RightsRail uses ephemeral demo storage. BillShield has no real cloud connectors yet.</div>
    <div class="cta-row"><a class="cta primary" href="/videos">Videos &amp; live demos</a><a class="cta" href="https://github.com/Saque6666" target="_blank" rel="noopener">GitHub ↗</a></div>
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
                         "Projects", PROJECTS_BODY, watch=True, watch_mode="mini")

# ---------------- Experience ----------------
EXP_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">Experience · The Record</p>
    <h1 class="reveal">Education, simulations<span class="thin">&amp; competitions.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">Where Saque studied, what he simulated inside real companies' workflows, and what he entered — with applications stated exactly as they are: submitted, under review, outcome not claimed.</p>
  </div></div></section>
  <section class="page-section"><div class="wrap"><div class="col panel reveal" style="max-width:760px">
    <p class="eyebrow">Education &amp; fellowship</p>
    <h2>Built on<br><em>real study.</em></h2>
    <div class="rows timeline">
      <div class="row"><span class="when">2024–2028</span><div><h3>B.Tech, Information Technology</h3><p>C. Abdul Hakeem College of Engineering and Technology, Melvisharam · CGPA 8.5 / 10 · Graduating 2028.</p></div></div>
      <div class="row"><span class="when">FELLOW</span><div><h3>NxtWave CCBP 4.0 Fellow</h3><p>Full-stack and AI fellowship programme with NxtWave.</p></div></div>
    </div>
  </div></div></section>
  <section class="page-section"><div class="wrap"><div class="col right panel reveal" style="max-width:760px">
    <p class="eyebrow">Industry simulations · Forage</p>
    <h2>Inside real<br><em>workflows.</em></h2>
    <div class="rows timeline">
      <div class="row"><span class="when">Apr 2026</span><div><h3>JPMorgan Chase — Software Engineering Simulation</h3><p>Forage job simulation: Kafka and Spring Boot, working through the bank's engineering workflow.</p></div></div>
      <div class="row"><span class="when">2026</span><div><h3>Citi — ICG Technology Simulation</h3><p>Forage job simulation in Citi's Institutional Clients Group technology track.</p></div></div>
    </div>
  </div></div></section>
  <section class="page-section"><div class="wrap"><div class="col panel reveal" style="max-width:760px">
    <p class="eyebrow">Hackathons &amp; competitions</p>
    <h2>Tested under<br><em>pressure.</em></h2>
    <div class="rows timeline">
      <div class="row"><span class="when">Dec 2026</span><div><h3>WeMakeDevs Night Shift — Solo entry</h3><p>“Dependency Night Watch + Tech-Debt Crew”, a multi-agent system on Omega with Scout, Fixer, Auditor and Reporter agents; Tirion plus a SonarQube quality gate passed with 0 open issues; checkpoint crash recovery; a 6-hour autonomous run. Certificate of Participation issued 24 Dec 2026 (ID 7GHPWDKQTVD). Winners awaited early Jan 2027.</p></div></div>
      <div class="row"><span class="when">Oct 2026</span><div><h3>Hacktoberfest Chennai — Winner</h3><p>Winning entry at Hacktoberfest Chennai.</p></div></div>
      <div class="row"><span class="when">2025</span><div><h3>OpenAI × NxtWave Buildathon — Selected</h3><p>Selected to build with OpenAI tooling at the NxtWave buildathon.</p></div></div>
      <div class="row"><span class="when">Jan 2027</span><div><h3>Innerve 11.0 — RakshaVaani, under review</h3><p>Submitted; finale 29–30 Jan 2027 in Pune. Outcome not yet known.</p></div></div>
      <div class="row"><span class="when">2026</span><div><h3>EY Techathon 7.0 — Round 1 submitted</h3><p>Round 1 submitted. Outcome not yet known.</p></div></div>
    </div>
  </div></div></section>
  <section class="page-section"><div class="wrap"><div class="col right panel reveal" style="max-width:760px">
    <p class="eyebrow">Applications — stated honestly</p>
    <h2>Submitted.<br><em>Under review.</em></h2>
    <div class="rows timeline">
      <div class="row"><span class="when">23 Dec 2026</span><div><h3>Amazon — SDE I Intern</h3><p>Submitted 23 Dec 2026. Under review; no outcome claimed.</p></div></div>
      <div class="row"><span class="when">23 Dec 2026</span><div><h3>PayPal — ML/AI Intern</h3><p>Submitted 23 Dec 2026. Under review; no outcome claimed.</p></div></div>
      <div class="row"><span class="when">23 Dec 2026</span><div><h3>PayPal — Cyber Security Engineer Intern</h3><p>Submitted 23 Dec 2026. Under review; no outcome claimed.</p></div></div>
    </div>
    <p class="form-note">Applications are listed only as submitted or under review. No offers, interviews or outcomes are claimed anywhere on this site.</p>
    <div class="cta-row"><a class="cta primary" href="/projects">See the work</a><a class="cta" href="/contact">Get in touch</a></div>
  </div></div></section>
</main>
"""
PAGES["experience"] = page("experience", "Experience — Mohammed Saque N",
                           "Education, NxtWave fellowship, JPMorgan and Citi Forage simulations, hackathons and applications — stated honestly.",
                           "Experience", EXP_BODY, watch=True, watch_mode="mini")

# ---------------- Research ----------------
RES_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">Research · ICMMCS 2027</p>
    <h1 class="reveal">Accepted research,<span class="thin">stated honestly.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">A reliability-based mathematical framework for patient-specific chemotherapy selection under cardiotoxicity constraints — accepted for Springer Lecture Notes in Networks and Systems.</p>
  </div></div></section>
  <section class="page-section"><div class="wrap"><div class="col panel reveal" style="max-width:760px">
    <p class="eyebrow">Paper ID 30 · ICMMCS 2027</p>
    <h2>“A Reliability-Based Mathematical Framework for Patient-Specific Chemotherapy Selection Under Cardiotoxicity Constraints”</h2>
    <p>The paper proposes a reliability-based mathematical framework that helps select chemotherapy for an individual patient while respecting cardiotoxicity constraints — matching treatment to the patient, with the heart's limits built into the decision rather than added afterwards.</p>
    <div class="facts">
      <div class="fact"><div class="k">Conference</div><div class="v">ICMMCS 2027<span>Paper ID 30</span></div></div>
      <div class="fact"><div class="k">Proceedings</div><div class="v">Springer LNNS<span>Lecture Notes in Networks and Systems</span></div></div>
      <div class="fact"><div class="k">Status</div><div class="v">Accepted<span>Registration pending organiser confirmation</span></div></div>
      <div class="fact"><div class="k">Role</div><div class="v">Co-author<span>Content idea by Mohammed Saque N</span></div></div>
    </div>
    <div class="skill-group"><h3>Co-authors</h3><div class="chips"><span class="chip hot">Abdulla I</span><span class="chip">Mohammed Saque N</span><span class="chip">Naresh Kanna K</span><span class="chip">Mukesh Kannan Vm</span><span class="chip">Vignesh K</span><span class="chip">Umair Ahamed A</span></div></div>
    <div class="honest"><b>Honest status.</b> The paper is accepted. Registration is pending organiser confirmation — the fee has not been paid yet, and no registration, publication or conference attendance is claimed until that confirmation arrives.</div>
    <div class="cta-row"><a class="cta primary" href="/success">The success record</a><a class="cta" href="/contact">Discuss the research</a></div>
  </div></div></section>
</main>
"""
PAGES["research"] = page("research", "Research — Mohammed Saque N | ICMMCS 2027 Paper ID 30",
                         "ICMMCS 2027 Paper ID 30, accepted for Springer LNNS — reliability-based chemotherapy selection under cardiotoxicity constraints.",
                         "Research", RES_BODY, watch=True, watch_mode="mini")

# ---------------- Videos & Demos ----------------
VID_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">In Motion · Videos &amp; Demos</p>
    <h1 class="reveal">Watch it<span class="thin">run.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">The Night Shift demo film, and every live product open as a working demo — no mock-ups, no screenshots standing in for software. What you open is what runs.</p>
  </div></div></section>
  <section class="page-section"><div class="wrap"><div class="panel reveal">
    <div class="feature-demo">
      <div>
        <p class="eyebrow">Featured demo · WeMakeDevs Night Shift</p>
        <h2>Dependency Night Watch<br><em>+ Tech-Debt Crew</em></h2>
        <p>An autonomous agent crew that worked through the night — watching dependencies and clearing tech debt while its builder slept. Multi-agent system on Omega with Scout, Fixer, Auditor and Reporter agents; Tirion plus a SonarQube quality gate passed with 0 open issues; checkpoint crash recovery; a 6-hour autonomous run. Submitted solo; Certificate of Participation issued 24 Dec 2026.</p>
        <div class="cta-row"><a class="cta primary" href="https://www.loom.com/share/62d476a4ab7344498b010a8778a442bd" target="_blank" rel="noopener">▶ Watch on Loom</a><a class="cta" href="https://github.com/Saque6666/night-crew_shift" target="_blank" rel="noopener">View the code ↗</a></div>
      </div>
      <a class="play-disc" href="https://www.loom.com/share/62d476a4ab7344498b010a8778a442bd" target="_blank" rel="noopener" aria-label="Watch the Dependency Night Watch demo on Loom">▶</a>
    </div>
    <div style="margin-top:28px;position:relative;padding-top:56.25%;border-radius:14px;overflow:hidden;border:1px solid rgba(201,164,92,.25)">
      <iframe src="https://www.loom.com/embed/62d476a4ab7344498b010a8778a442bd" title="Dependency Night Watch + Tech-Debt Crew — demo video" style="position:absolute;inset:0;width:100%;height:100%;border:0" allow="autoplay; fullscreen" allowfullscreen></iframe>
    </div>
  </div></div></section>
  <section class="page-section"><div class="wrap">
    <p class="eyebrow reveal">Live demos · Six products</p>
    <h2 class="reveal">Open one.<br><em>It runs.</em></h2>
    <div class="card-grid">
      <article class="proj"><span class="num">Demo · No. 01</span><h3>RakshaVaani</h3><p>Voice-scam defence, live — see how fraudulent calls and messages are caught. Family alert is a practice simulation.</p><div class="links"><a href="https://rakshavaani.vercel.app" target="_blank" rel="noopener">Open live demo ↗</a></div></article>
      <article class="proj"><span class="num">Demo · No. 02</span><h3>LRLink</h3><p>Verified-receivable scoring and routing for logistics, live. Demo data is ephemeral, without real auth or a database.</p><div class="links"><a href="https://lrlink.vercel.app" target="_blank" rel="noopener">Open live demo ↗</a></div></article>
      <article class="proj"><span class="num">Demo · No. 03</span><h3>ExportDoc Copilot</h3><p>Export documentation checked by an AI copilot, live. Demo data is ephemeral, without real auth or a database.</p><div class="links"><a href="https://exportdoc-copilot.vercel.app" target="_blank" rel="noopener">Open live demo ↗</a></div></article>
      <article class="proj"><span class="num">Demo · No. 04</span><h3>RightsRail</h3><p>Royalties and metadata rails for entertainment, live. Demo storage is ephemeral.</p><div class="links"><a href="https://rightsrail-five.vercel.app" target="_blank" rel="noopener">Open live demo ↗</a></div></article>
      <article class="proj"><span class="num">Demo · No. 05</span><h3>BillShield</h3><p>Cloud bill waste detection, live. No real cloud connectors yet.</p><div class="links"><a href="https://billshield-cloud.vercel.app" target="_blank" rel="noopener">Open live demo ↗</a></div></article>
      <article class="proj"><span class="num">Demo · No. 06</span><h3>SprintSignal</h3><p>GTM and AI-visibility audit with citation tracking, live.</p><div class="links"><a href="https://sprintsignal.vercel.app" target="_blank" rel="noopener">Open live demo ↗</a></div></article>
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
    <div class="cta-row"><a class="cta primary" href="/success">Full success record</a><a class="cta" href="/projects">All projects</a></div>
  </div></section>
</main>
"""
PAGES["videos"] = page("videos", "Videos & Demos — Mohammed Saque N",
                       "Night Shift demo film on Loom and live demos of all six products.",
                       "Videos", VID_BODY, watch=True, watch_mode="mini")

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
  </div></section>
  <section class="page-section"><div class="wrap"><div class="col right panel reveal" style="max-width:700px">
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
  </div></div></section>
  <section class="page-section"><div class="wrap"><div class="col reveal">
    <p class="eyebrow">The ambition</p>
    <h2>Built to the standard of<br><em>the best AI companies.</em></h2>
    <p class="lede">Every product here is built complete — logo, header, footer, settings, privacy, terms, installable on any device — because that is the bar. The goal is unambiguous: build at the level of OpenAI and Meta, and keep shipping until the work speaks for itself.</p>
    <div class="contact-links">
      <a class="primary" href="mailto:saquen6666@gmail.com">Email Saque</a>
      <a href="https://github.com/Saque6666" target="_blank" rel="noopener">GitHub ↗</a>
      <a href="https://www.linkedin.com/in/md-saque-n-/" target="_blank" rel="noopener">LinkedIn ↗</a>
      <a href="/projects">All projects</a>
    </div>
  </div></div></section>
</main>
"""
PAGES["success"] = page("success", "Success — Mohammed Saque N",
                        "The success record: Springer-accepted research, Hacktoberfest Chennai win, OpenAI buildathon selection, six live products.",
                        "Success", SUCCESS_BODY, watch=True, watch_mode="mini")

# ---------------- Contact ----------------
CONTACT_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">Contact · The Next Move</p>
    <h1 class="reveal">Say hello<span class="thin">to Saque.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">Internships, collaborations, product pilots, research discussion — or just a note about the work. The form opens your email app with the message ready to send; nothing is stored anywhere.</p>
  </div></div></section>
  <section class="page-section"><div class="wrap"><div class="col panel reveal" style="max-width:680px">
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
  </div></div></section>
</main>
"""
PAGES["contact"] = page("contact", "Contact — Mohammed Saque N",
                        "Contact Mohammed Saque N — internships, collaborations, product pilots, research.",
                        "Contact", CONTACT_BODY, watch=True, watch_mode="mini")

# ---------------- Privacy / Terms ----------------
PRIVACY_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">Trust · Privacy</p>
    <h1 class="reveal">Privacy<span class="thin">policy.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">This portfolio is a static website. It collects nothing, tracks nothing, and stores nothing about you.</p>
  </div></div></section>
  <section class="page-section"><div class="wrap"><div class="col panel reveal" style="max-width:760px">
    <p><b>What this site collects.</b> Nothing. There is no analytics, no tracking, no cookies set by this site, and no server that receives your data.</p>
    <p><b>Contact form.</b> The contact form has no backend. When you submit it, your own email app opens with a pre-filled message addressed to saquen6666@gmail.com. The message is sent only if you press send in your email app, and it goes directly to Saque — nothing passes through this site.</p>
    <p><b>Outbound links.</b> Links to live products, GitHub, LinkedIn and Loom leave this site. Those services have their own privacy policies; this site is not responsible for them.</p>
    <p><b>Installed app.</b> If you install this portfolio as an app, your browser stores the site's files locally on your device so it can open offline. Nothing is sent back.</p>
    <p><b>Questions.</b> Email saquen6666@gmail.com with any privacy question about this portfolio.</p>
    <p class="form-note">Last updated: 25 December 2026 · SAQUE</p>
  </div></div></section>
</main>
"""
PAGES["privacy"] = page("privacy", "Privacy Policy — Mohammed Saque N Portfolio",
                        "Privacy policy: this static portfolio collects nothing, tracks nothing, and stores nothing.",
                        "Contact", PRIVACY_BODY, watch=True, watch_mode="mini")

TERMS_BODY = """
<main>
  <section class="page-hero"><div class="wrap"><div class="col">
    <p class="eyebrow reveal">Trust · Terms</p>
    <h1 class="reveal">Terms<span class="thin">of use.</span></h1>
    <div class="rule reveal"></div>
    <p class="lede reveal">Simple terms for a simple site: look around, open the products, and get in touch if you want to work together.</p>
  </div></div></section>
  <section class="page-section"><div class="wrap"><div class="col panel reveal" style="max-width:760px">
    <p><b>The portfolio.</b> This website presents the work of Mohammed Saque N — projects, research, experience and contact details. Content is provided as-is for the purpose of showcasing that work.</p>
    <p><b>Accuracy.</b> Applications are described only as submitted or under review; no outcomes are claimed. Research status is stated as accepted, with registration pending organiser confirmation. Product limitations — practice simulations and ephemeral demo storage — are labelled where they apply.</p>
    <p><b>Linked products.</b> The six live products are separate applications with their own terms and privacy policies. This portfolio does not govern them.</p>
    <p><b>Intellectual property.</b> The portfolio design, text and the 3D watch presentation are the work of Mohammed Saque N (SAQUE). The résumé PDF is his own document, free to download for hiring and collaboration purposes.</p>
    <p><b>Acceptable use.</b> Do not misrepresent this portfolio or its contents as your own, and do not use the contact form to send spam or abusive messages.</p>
    <p class="form-note">Last updated: 25 December 2026 · SAQUE · © 2026 Mohammed Saque N</p>
  </div></div></section>
</main>
"""
PAGES["terms"] = page("terms", "Terms of Use — Mohammed Saque N Portfolio",
                      "Terms of use for Mohammed Saque N's portfolio.",
                      "Contact", TERMS_BODY, watch=True, watch_mode="mini")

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
    <tr><th>Earlier</th><td><b>Wisage AI</b> — AI academic learning assistant (Gemini 2.5 Flash; 2/5/16-mark formats; KaTeX/Mermaid/flashcards/audio; Firebase). <b>Build-IEN</b> — AI career intelligence, Claude agent “Nen”, 138 countries, 20+ industries, 1000+ roles. <b>Decision Making AI</b> — LangChain multi-step prompt chaining, OpenAI.</td></tr></table>
    <h2 style="margin-top:34px">Research</h2>
    <table class="resume-table"><tr><th>ICMMCS 2027</th><td>“A Reliability-Based Mathematical Framework for Patient-Specific Chemotherapy Selection Under Cardiotoxicity Constraints” — Paper ID 30, accepted for Springer Lecture Notes in Networks and Systems. Co-authors: Abdulla I, Naresh Kanna K, Mukesh Kannan Vm, Vignesh K, Umair Ahamed A. Registration pending organiser confirmation.</td></tr></table>
    <h2 style="margin-top:34px">Awards &amp; experience</h2>
    <table class="resume-table">
    <tr><th>Awards</th><td>OpenAI × NxtWave Buildathon — Selected (2025). Hacktoberfest Chennai — Winner (Oct 2026).</td></tr>
    <tr><th>Simulations</th><td>JPMorgan Chase Software Engineering simulation, Forage (Apr 2026, Kafka/Spring Boot). Citi ICG Technology simulation, Forage.</td></tr>
    <tr><th>Applications</th><td>Amazon SDE I Intern — submitted 23 Dec 2026. PayPal ML/AI Intern and Cyber Security Engineer Intern — submitted 23 Dec 2026. All under review.</td></tr></table>
  </div></div></section>
</main>
"""
PAGES["resume"] = page("resume", "Résumé — Mohammed Saque N (print-friendly)",
                       "Print-friendly résumé of Mohammed Saque N — education, skills, projects, research, awards.",
                       "Contact", RESUME_BODY, watch=True, watch_mode="mini")

# ---------------- shared JS ----------------
MAIN_JS = r'''"use strict";
/* Shared behaviour for every portfolio page. No backend, no tracking. */
window.__resumeScrollDrive = function () {};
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
    body: 'Voice-scam defence that detects fraudulent calls and messages and protects families in real time. Built as a complete, installable multi-page product.',
    tags: ['Applied AI', 'Scam Defence', 'Security'],
    honest: 'Honest label: the family alert in RakshaVaani is a practice simulation.',
    links: [['Open live ↗', 'https://rakshavaani.vercel.app']] },
  lrlink: { kicker: 'No. 02 · Live · v4.2.1', title: 'LRLink',
    body: 'Verified-receivable scoring and routing for logistics — turning transport documents into creditworthy proof. The verified-receivable wedge is the paid-pilot focus.',
    tags: ['Logistics', 'Receivables', 'AI Scoring'],
    honest: 'Honest label: LRLink data is ephemeral demo storage without real auth or a database.',
    links: [['Open live ↗', 'https://lrlink.vercel.app']] },
  exportdoc: { kicker: 'No. 03 · Live · v1.1.2', title: 'ExportDoc Copilot',
    body: 'AI copilot for export documentation — checking shipment paperwork before errors become penalties, and feeding the verified-receivable score.',
    tags: ['Trade', 'Documents', 'AI Copilot'],
    honest: 'Honest label: ExportDoc Copilot data is ephemeral demo storage without real auth or a database.',
    links: [['Open live ↗', 'https://exportdoc-copilot.vercel.app']] },
  rightsrail: { kicker: 'No. 04 · Live · v1.1.2', title: 'RightsRail',
    body: 'Entertainment royalties and metadata rails — tracking who is owed what, across every release.',
    tags: ['Royalties', 'Metadata', 'Entertainment'],
    honest: 'Honest label: RightsRail uses ephemeral demo storage.',
    links: [['Open live ↗', 'https://rightsrail-five.vercel.app']] },
  billshield: { kicker: 'No. 05 · Live · v1.1.0', title: 'BillShield',
    body: 'Cloud bill waste detection — finding the idle, oversized and forgotten resources draining budgets.',
    tags: ['Cloud', 'Cost', 'AWS'],
    honest: 'Honest label: BillShield has no real cloud connectors yet.',
    links: [['Open live ↗', 'https://billshield-cloud.vercel.app']] },
  sprintsignal: { kicker: 'No. 06 · Live · v2.0.0', title: 'SprintSignal',
    body: 'Startup GTM and AI-visibility audit — deeper audit, citation tracking, competitor comparison, outbound templates, design-partner CRM and an eval runner.',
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
    body: 'AI academic learning assistant built on Gemini 2.5 Flash: exam formats for 2, 5 and 16-mark questions, KaTeX and Mermaid rendering, flashcards and audio, on Firebase.',
    tags: ['Applied AI', 'Education', 'Gemini'],
    honest: '',
    links: [] },
  buildien: { kicker: 'Earlier build', title: 'Build-IEN',
    body: 'AI career intelligence guided by the Claude-powered agent “Nen”: 138 countries, 20+ industries, 1000+ roles. Built with React, TypeScript, Node.js, Supabase, PostgreSQL and AWS.',
    tags: ['Career AI', 'Claude', 'Full-Stack'],
    honest: '',
    links: [['GitHub ↗', 'https://github.com/zifshaka-source/build-in']] },
  decisionai: { kicker: 'Earlier build', title: 'Decision Making AI',
    body: 'LangChain multi-step prompt chaining that turns a hard decision into structured, reasoned steps. Built with OpenAI, React, Node.js and PostgreSQL.',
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
   Scroll-progress bar, cursor glow, back-to-top, hero parallax,
   magnetic 3D tilt on cards, and a short page-exit fade on internal
   navigation. Pure chrome: no content, links or layout change. */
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
  var heroCol = document.querySelector('.hero .col, .page-hero .col');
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
      if (heroCol && scrollY < innerHeight) {
        heroCol.style.transform = 'translateY(' + (scrollY * 0.32) + 'px)';
        heroCol.style.opacity = String(Math.max(0.35, 1 - scrollY / (innerHeight * 1.1)));
      }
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
  /* Magnetic 3D tilt on cards (desktop pointers only). */
  if (window.matchMedia('(pointer: fine)').matches) {
    document.querySelectorAll('.proj, .product, .pillar, .layer').forEach(function (card) {
      card.classList.add('tilt');
      card.addEventListener('pointermove', function (e) {
        var r = card.getBoundingClientRect();
        var rx = ((e.clientY - r.top) / r.height - 0.5) * -7;
        var ry = ((e.clientX - r.left) / r.width - 0.5) * 9;
        card.style.transform = 'perspective(900px) rotateX(' + rx.toFixed(2) + 'deg) rotateY(' + ry.toFixed(2) + 'deg) translateY(-6px)';
      });
      card.addEventListener('pointerleave', function () { card.style.transform = ''; });
    });
  }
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

/* ---- Living ambient motion (v1.0.7) ----
   A fixed gold-dust canvas drifts over every page, forever — so the site
   is visibly alive the moment it loads and never goes still. This is the
   fix for "the animation looks the same": earlier motion was entrance-only
   and finished in ~2s. Pure 2D canvas, ~46 particles, no libraries. */
(function () {
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduced) return;
  var cv = document.createElement('canvas');
  cv.id = 'ambient';
  cv.setAttribute('aria-hidden', 'true');
  document.body.appendChild(cv);
  var ctx = cv.getContext('2d');
  var W = 0, H = 0, parts = [], N = 46, t0 = performance.now();
  function size() { W = cv.width = innerWidth; H = cv.height = innerHeight; }
  size();
  window.addEventListener('resize', size);
  for (var i = 0; i < N; i++) {
    parts.push({ x: Math.random(), y: Math.random(), r: 0.7 + Math.random() * 2.1,
      s: 0.00005 + Math.random() * 0.00013, drift: 0.00002 + Math.random() * 0.00007,
      tw: Math.random() * Math.PI * 2, ts: 0.4 + Math.random() * 0.9 });
  }
  function tick(now) {
    var t = (now - t0) / 1000;
    ctx.clearRect(0, 0, W, H);
    for (var j = 0; j < parts.length; j++) {
      var p = parts[j];
      var x = ((p.x + t * p.drift) % 1) * W;
      var y = (((p.y - t * p.s) % 1) + 1) % 1 * H;
      var a = 0.16 + 0.5 * Math.abs(Math.sin(t * p.ts + p.tw));
      ctx.beginPath(); ctx.arc(x, y, p.r * 3, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(232,207,154,' + (a * 0.14).toFixed(3) + ')'; ctx.fill();
      ctx.beginPath(); ctx.arc(x, y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(242,221,171,' + a.toFixed(3) + ')'; ctx.fill();
    }
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
'''

# ---------------- write everything ----------------
def main():
    (ROOT / "assets/css").mkdir(parents=True, exist_ok=True)
    (ROOT / "assets/js").mkdir(parents=True, exist_ok=True)
    (ROOT / "assets/icons").mkdir(parents=True, exist_ok=True)
    (ROOT / "tests").mkdir(parents=True, exist_ok=True)

    (ROOT / "assets/css/style.css").write_text(CSS + CSS_EXTRA + CSS_HEAVY + CSS_ALIVE + CSS_FOOTER + CSS_360 + CSS_MINI)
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
           'fill="#e8cf9a" text-anchor="middle">S</text></svg>')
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
            d.text((size / 2, size / 2), "S", fill=(232, 207, 154), font=font, anchor="mm")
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
        "const CACHE='saque-portfolio-v8';\n"
        "const CORE=['/','/about','/skills','/projects','/experience','/research','/videos','/success','/contact','/resume','/assets/css/style.css','/assets/js/main.js','/manifest.webmanifest'];\n"
        "self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE)).catch(()=>{}));self.skipWaiting();});\n"
        "self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))));self.clients.claim();});\n"
        "/* network-first v1.1.0: the old cache-first handler served stale CSS/JS to returning visitors, which is one reason new animation looked unchanged. Network first, cache only as offline fallback. */\n"
        "self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;var u=new URL(e.request.url);if(u.origin!==location.origin)return;e.respondWith(fetch(e.request).then(function(res){if(res.ok){var copy=res.clone();caches.open(CACHE).then(function(c){c.put(e.request,copy);}).catch(function(){});}return res;}).catch(function(){return caches.match(e.request).then(function(r){return r||caches.match('/');});}));});\n")
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: https://mohammed-saque-n-portfolio.vercel.app/sitemap.xml\n")
    routes = ["", "about", "skills", "projects", "experience", "research",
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
        "# Mohammed Saque N — Portfolio (v1.1.0)\n\n"
        "Standalone multi-page static portfolio. Gold + Cinzel luxury-watch design, "
        "preserved from the portfolio Space (v3 restored). The only 3D object is the "
        "fully modelled luxury watch (sapphire crystal, gold bezel, guilloché dial with "
        "real time/date, living movement, ruby jewels, balance wheel, engraved case back, "
        "two-tone bracelet). Scroll disassembles it piece by piece with part labels; "
        "exploded-view slider; drag-to-rotate. No scroll/cinematic button, no ship, "
        "no aeroplane, no other 3D objects.\n\n"
        "Pages: Home, About, Skills, Projects, Experience, Research, Videos & Demos, "
        "Success, Contact, Privacy, Terms, Résumé (print-friendly). Three.js is vendored "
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
