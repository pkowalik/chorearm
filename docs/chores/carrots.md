# Teach it to slice carrots

**Saves you from:** knife cuts, and a sore wrist from chopping pounds of vegetables.

The arm never holds a blade. It feeds a **bought electric slicer** that keeps its blades inside.

## What you need

- An electric slicer with a deep chute and a **safety lock**, so that it can't run open. Pick the **narrowest, deepest** chute you can, so that the fingers don't fit. See the [parts list](../PARTS.md#for-each-chore)
- The green **food pusher**, clean silicone finger covers, a tray with a rim, and a bowl

## Set it up

1. Put the tray in front of the arm and the slicer to its right. The chute's top must be **100 to 160 mm above the counter, and about 220 mm from the middle of the turntable**. Raise the slicer or the arm on a firm board if it isn't. Tape around both.
2. **Unplug the slicer and measure its chute.** The pusher reaches 45 mm below its stop plate. It must end at least 15 mm above the blade, and the plate must be wider than the chute. If not, change the pusher and print it again.
3. Run `chorearm new my-carrots --from carrots`. Open `my-carrots.toml`, and set the last number of `keep_out` to the chute's height plus 15. That keeps the fingers above the slicer. Then use `my-carrots.toml` in place of `carrots` in every command.
4. Fasten the pusher's stand on the left, with the grip block 320 mm from the middle of the turntable.
5. Aim the top camera at the tray and the chute.

## Teach it: 50 tries, slicer unplugged

| Tries | The tray | Teach this |
|---|---|---|
| 1–10 | One carrot in the middle | Pick it up, lift it, drop it in the chute, push it with the pusher, go back |
| 11–20 | One carrot, left side | The same |
| 21–30 | One carrot, right side | The same |
| 31–40 | One, turned a different way each time | Turn the wrist to match before grabbing |
| 41–50 | Three carrots, thick and thin | Take the nearest first, and do all three |

- Halve long carrots. Pieces of about 100 mm drop in best.
- Let go **above** the chute. Never teach the fingers to go into it.
- To push, tip the hand **30° down**. That points the pusher straight down the chute.
- Push gently and lift at once. A carrot that jams is your job.

## Use it

1. Get 20 good tries in a row with the slicer unplugged.
2. Wash the tray, pusher and finger covers. Lay out the carrots.
3. Shut the slicer, plug it in and switch it on. Then run `chorearm run my-carrots.toml`.
4. Stay beside it, out of the arm's reach. Throw away any food that a finger or a piece of plastic fell into.
5. **Unplug the slicer before you clear a jam or reach in.**
