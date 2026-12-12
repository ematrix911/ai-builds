# AI Builds #4: 3D penalty shootout

Build times (Claude Code): prompt 1 = 4 min 50 s, prompt 2 = 2 min 43 s, prompt 3 = 1 min 43 s (first attempt at prompt 3 was blocked by Claude Code's safety check, then re-run).

## Prompt 1

Make a photorealistic 3D football penalty shootout in a single index.html using three.js loaded from a CDN (unpkg, ES modules with an importmap, including the postprocessing addons). Broadcast-quality graphics: a full stadium bowl with tiered stands, instanced crowd members in varied colours, four floodlight towers with real light, a night sky, and a pitch with realistic mown stripes and grass made from many instanced blades or a detailed shader. Use PBR materials, ACES filmic tone mapping, soft shadows from the floodlights, bloom and a little depth of field. Two generic teams in plain red and blue kits, no logos or real names. A striker and a goalkeeper built from smooth rounded shapes with a believable run-up, kick, dive and idle animation. A ball with real physics, spin and curve, a goal with net that moves when hit. Keys: Space to shoot, arrow keys to aim. Add an autopilot toggled with the P key that takes penalties by itself and keeps score. Use only code, no external models or images. Please don't open a browser, I will test it myself.

## Prompt 2

Keep index.html exactly as it is. Create v2.html: the same game but even more cinematic. A slow-motion broadcast replay after every goal from a low side angle, a dramatic camera cut to the goalkeeper before each kick, lens flare from the floodlights, light rain with a wet shiny pitch, camera shake on a goal, crowd members who jump up and wave after a goal, and confetti. Keep autopilot on P. Please don't open a browser, I will test it myself.

## Prompt 3

Keep the other files as they are. Create v3.html from v2.html and add: a TV-style score overlay with Team Red vs Team Blue, a goal banner, a shot-speed readout, real crowd noise that swells on a goal, a referee whistle, the sound of the ball being kicked and hitting the net, all made with the Web Audio API, and a final winner screen after five penalties each. Keep autopilot on P. Please don't open a browser, I will test it myself.
