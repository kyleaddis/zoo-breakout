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

It's a single `index.html` file that uses Three.js r128 from a CDN, with no build step. Add `#dev` to the URL to get a "Win (test)" button in challenges and a P key that jumps to the next animal, and to unlock every level.
