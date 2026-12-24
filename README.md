# Zoo Breakout

A 3D kids' adventure game that runs in the browser. Pick a fox, a bunny or a raccoon and find your way home across three levels. Along the way, the other animals will help you, but first each one challenges you to a mini-game.

**Level 1: Sunny Hill Zoo**

- **Coco the monkey**: Banana Catch
- **Bubbles the hippo**: Bubble Memory
- **Big Mo the elephant**: trace shapes in the sand
- **Stretch the giraffe**: find glowing leaves (some are up high, so jump!)

**Level 2: Frosty Ice Park**

- **Bruno the polar bear**: Snowball Toss
- **Splash the seal**: Fish Catch, then hop across drifting ice floes
- **Pip the penguin**: Fish Flip, a matching-pairs game

**Level 3: Moonlight Farm** (at night)

- **Benny the beaver**: trace a star, a zigzag and a moon to plan a bridge
- **Ollie the owl**: Firefly Catch
- **Honey the bear**: find berries on the hay bales

Watch out for the keepers! A zookeeper, a park ranger and a farmer patrol each level. If you step into their yellow lookout zone they chase you. Run far enough away, or hop up on a crate or hay bale, and they give up. If they catch you, they carry you back to the start of that area.

Every level hides three gold stars. Progress is saved in the browser, and finishing a level unlocks the next one.

Play it at https://kyleaddis.com/zoo-breakout/

## Controls

- Move with WASD, the arrow keys, or by clicking the ground
- Jump with Space, talk with E
- On a tablet or phone, tap the ground or use the on-screen stick and Jump button

## Notes

The game is `index.html` plus the models and ground textures in `assets/`, with no build step. It uses Three.js r128 from a CDN and a copy of its GLTFLoader in `vendor/`. The models load over HTTP, so opening `index.html` straight from disk won't work. To run it locally, start `python3 -m http.server` in this folder and open http://localhost:8000.

Add `#dev` to the URL to get a "Win (test)" button in challenges and a P key that jumps to the next animal, and to unlock every level.

## Wind

One wind blows through each level. `gust()` in the shader and `gustWave()` in JavaScript are the same formula, so grass, trees, flags, pinwheels, blowing leaves and snow all feel the same gust. The `WIND` table in `index.html` sets how much each model bends, flutters, hangs or flaps. If a device struggles, the game thins out the grass by itself. People who ask their device for reduced motion get a gentler breeze.

## Models

Every animal, keeper and prop is made in Blender by the Python scripts in `tools/blender/`:

- `animals.py`, `props.py` and `landscape.py` describe the models
- `ground.py` renders the seamless grass, path, sand, snow and water textures
- `kit.py` is the modelling toolkit: it sculpts smooth shapes, paints them and bakes in soft shading
- `./tools/blender/build.sh` rebuilds everything, and `./tools/blender/build.sh props barn` rebuilds one prop

You need Blender 5 on your PATH to rebuild them, but not to play or change the game.
