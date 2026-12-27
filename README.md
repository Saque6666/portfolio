# Mohammed Saque N — Portfolio (v1.2.0)

Standalone multi-page static portfolio. Gold + Cinzel luxury-watch design, preserved from the portfolio Space (v3 restored). The only 3D object is the fully modelled luxury watch (sapphire crystal, gold bezel, guilloché dial with real time/date, living movement, ruby jewels, balance wheel, engraved case back, two-tone bracelet). Scroll disassembles it piece by piece with part labels; exploded-view slider; drag-to-rotate. No scroll/cinematic button, no ship, no aeroplane, no other 3D objects.

Pages: Home, About, Skills, Projects, Ventures (Founder), Experience, Research, Videos & Demos, Success, Contact, Privacy, Terms, Résumé (print-friendly). Three.js is vendored locally in `assets/vendor/three.min.js` — no CDN at runtime.

Deployment note (25 Dec 2026): the Vercel connector CLI caps a single argument at ~128 KB, so the 865 KB vendored Three.js file cannot be pushed through `create_deployment` inline, and the Vercel GitHub integration is not installed on the team (so `create_git_project` cannot link the repo yet). The home page therefore uses a `window.__threeReady` promise loader: it tries `/assets/vendor/three.min.js` first, then the identical file via jsDelivr (@main, then pinned commit f076be3 — both byte-identical), with no time limit; the watch boots only once THREE exists. Once the GitHub integration is installed and the project is linked to this repo, a git deploy serves the local file with no code change.

## Honest labels

- RakshaVaani family alert is a practice simulation.
- LRLink / ExportDoc Copilot data is ephemeral demo storage without real auth/DB.
- RightsRail uses ephemeral demo storage. BillShield has no real cloud connectors.
- ICMMCS 2027 paper accepted; registration pending organiser confirmation.
- Applications listed only as submitted / under review; no outcomes claimed.
