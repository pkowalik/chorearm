# Train it to do a chore

You do the chore yourself about 50 times, by moving a small **leader arm** that ChoreArm copies. The computer records the cameras and the joints. Then it trains a model that copies you.

**The model only learns what you show it.** It has no common sense, and it can fail in ways that you never saw while teaching.

First [build and set up the arm](SETUP.md). Then follow these steps with one chore's page beside you:

| Chore | Its page |
|---|---|
| Slice carrots | [carrots](chores/carrots.md) |
| Load a potato peeler | [potatoes](chores/potatoes.md) |
| Scrub shower tile | [shower](chores/shower.md) |
| Scrub a cold oven | [oven](chores/oven.md) |
| Scrub a toilet bowl | [toilet](chores/toilet.md) |
| Scoop cat litter | [litter](chores/litter.md) |
| Your own | [Add a chore](#add-your-own-chore) |

Start with **carrots**. It's the easiest one to teach.

## 0. Practice without the arm

This runs LeRobot's real recorder, trainer and runner on a simulated arm that teaches itself:

```bash
chorearm teach practice --practice --episodes 30
chorearm train practice --practice
chorearm run practice --practice
```

Now you know what each step looks like. Don't expect a perfect model. In our test, 30 tries and a short training of a cut-down ACT model (2,000 steps, about 35 minutes with no graphics card) fed 3 pieces in 90 seconds. The simulated teacher feeds about 15. The same model fed **none** when the computer was too busy to keep up, at 6 moves a second in place of 30. So close other programs while it runs.

## 1. Set the scene

- Clamp the arm down and mark its place with tape. If it moves, the model is lost.
- Aim the top camera so that it sees everything the arm uses. Tape the camera's place too.
- Use steady lamp light. Close the curtains.
- Look at the camera pictures. **If you couldn't do the chore from them, the model can't either.**

## 2. Teach

```bash
chorearm teach carrots
```

It records each try, then gives you time to reset. LeRobot's own keys work while it records: **→** ends a try early, **←** throws it out and records it again, and **Esc** stops.

How to teach well:

- **Move slowly and smoothly, the same way each time.** Mixed styles confuse the model.
- **Change one thing between tries,** as the chore's page says. Do 10 tries for each of 5 starting places.
- **Finish every try,** and end with the arm back at the start.
- **Throw out bad tries.** But do show it small rescues, such as picking up a dropped carrot.
- Watch the screens, not your hands, now and then. That's all the model will see.

Add more later with `--resume`. Look through what you recorded with `lerobot-dataset-viz`.

## 3. Train

```bash
chorearm train carrots
```

| | `--policy act` (default) | `--policy smolvla` |
|---|---|---|
| What it is | A small model, trained from nothing | A small vision-language model that has already seen other robots |
| Good for | One chore, always in the same place | More variety, and a task that you give in words |
| Install | `pip install "./software[robot]"` | `pip install "./software[smolvla]"` |
| Graphics card | About 8 GB (*est.*) | 16 GB (*est.*), with the small batch that `chorearm` sets |
| Time | A few hours (*est.*) | Several hours (*est.*) |

With no graphics card, rent one for a few hours, or use a free online notebook. Training runs on any Linux computer with LeRobot.

**Your videos show your home.** Everything stays on your computer unless you add `--upload`.

## 4. Let it try

Go in this order. Move on only after **20 tries in a row with no stop and no surprise**:

1. **Dry.** No machine plugged in, no chemicals, soft things in place of hard ones. Hold the red button's box in your hand, beyond the arm's reach.
2. **Real things, still unplugged,** or with plain water.
3. **For real,** the way the chore's page says.

```bash
chorearm run carrots
```

Go back to step 1 of this list after you train again, move a camera or change a tool.

## 5. Fix what fails

| What you see | What to do |
|---|---|
| Misses to one side | Check that nothing moved. Then teach 10 more with things on that side |
| Hovers and never grabs | Teach 10 more that start from where it gets stuck |
| Works by day, not by night | Teach 10 more under the lamp alone |
| Grabs too early | You went too fast. Record slower tries |
| Good at first, then it wanders | Teach rescues: start from a wrong spot and put it right |
| `STOPPED: … pushing too hard` | Something is in the way, or the box in the chore file is too low |
| `STOPPED: … servo is hot` | Let it cool. Work closer in, and add rests |

After adding tries with `--resume`, train again.

## What the limits do

Every move passes through a guard that the model can't change. It holds the tool inside a box, limits the speed, and stops if a joint pushes too hard, a motor gets hot or the time is up. It also refuses poses that would strain the motors. **It doesn't know what a person, a pet or a blade is.** You keep those away.

If the **computer freezes**, the motors hold their last pose and the phone's Stop does nothing. Use the red button, or pull the 12 V plug. When a run ends, the arm goes back to where it started and **goes limp**, so start it resting on a towel.

## Add your own chore

```bash
chorearm new dust-shelf
chorearm show dust-shelf.toml
```

Edit the file that it makes. Set the box a little larger than the space you need, and start slow. Then use the file's name in every command, such as `chorearm teach dust-shelf.toml`.

First ask: *if the arm did the worst thing it can reach, would anyone get hurt?* If so, pick another chore. See [chores to avoid](CHORES.md#not-for-this-arm).
