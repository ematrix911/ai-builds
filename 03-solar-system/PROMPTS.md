# AI Builds #3: 3D solar system

Build times (Claude Code): prompt 1 = 59 s, prompt 2 = 1 min 59 s, prompt 3 = 50 s.

## Prompt 1

Make a 3D solar system in a single index.html using three.js loaded from a CDN (unpkg, ES modules with an importmap). The sun, eight planets orbiting at different speeds and distances, a starfield, and thin orbit lines. Add an autopilot camera, toggled with the P key, that flies smoothly between the planets by itself. Use only code, no external models or images. Please don't open a browser, I will test it myself.

## Prompt 2

Keep index.html exactly as it is. Create v2.html: the same solar system with much better realism. Strong light from the sun with a glowing corona, planet surfaces generated with canvas textures in code, Saturn's rings, Earth with a cloud layer and a moon, and an asteroid belt between Mars and Jupiter. Keep autopilot on P. Please don't open a browser, I will test it myself.

## Prompt 3

Keep the other files as they are. Create v3.html from v2.html and add: floating labels with each planet's name, a camera that swoops close to each planet in turn, a comet with a glowing tail crossing the system, soft engine whoosh sound with the Web Audio API, and a speed boost on the Shift key. Keep autopilot on P. Please don't open a browser, I will test it myself.
