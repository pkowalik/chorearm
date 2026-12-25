# ChoreArm

**A robot arm that you print, and teach your worst chores.**

Move a small leader arm to do the chore yourself about 50 times. ChoreArm records it, and trains a model that copies you. It's built for jobs that cut, burn, strain or gas people: feeding a slicer, scrubbing with harsh cleaner, scooping cat litter.

![ChoreArm with its tools](docs/images/robot.png)

> **Status: a first design.** Nobody has printed or built one yet, and no model has been trained for a real chore. The parts were checked in software, and the whole teach, train and run path was tested on a simulated arm, where a briefly trained model [fed 3 pieces in 90 seconds](docs/TRAINING.md#0-practice-without-the-arm). Expect to adjust things, and please [tell us what you find](CONTRIBUTING.md).

## What it does

- **Learns from you.** It uses [LeRobot](https://github.com/huggingface/lerobot) with two models: ACT, which is small, or [SmolVLA](https://huggingface.co/lerobot/smolvla_base), which takes a task in words
- **Swaps tools by itself.** Green ones for food, red ones for cleaning, so they never mix
- **Holds no blade.** It feeds a bought slicer or peeler that keeps its blades inside
- **Checks every move.** A guard outside the AI limits speed, reach and force, and stops on trouble
- **Lets you leave the room.** Your phone has a stop button, and the arm waits if the phone goes quiet
- **Works with what's out there:** the same six motors, joint names and leader arm as the [SO-101](https://github.com/TheRobotStudio/SO-ARM100)

[![Practice arm in simulation](docs/images/simulation.gif)](docs/simulation.mp4)

*The practice arm, simulated and sped up. [Watch the full video](docs/simulation.mp4).*

## Chores with a training guide

| Chore | What it saves you from | Guide |
|---|---|---|
| Slice carrots | Cuts, sore wrists | [Teach it](docs/chores/carrots.md) |
| Load a potato peeler | Cuts, sore wrists | [Teach it](docs/chores/potatoes.md) |
| Scrub shower tile | Fumes, burned skin | [Teach it](docs/chores/shower.md) |
| Scrub a cold oven | Caustic cleaner, sore knees | [Teach it](docs/chores/oven.md) |
| Scrub a toilet bowl | Splashes, fumes | [Teach it](docs/chores/toilet.md) |
| Scoop cat litter | Dust, germs, bending | [Teach it](docs/chores/litter.md) |

**[18 more ideas](docs/CHORES.md#next-ideas)**, and [how to add your own](docs/TRAINING.md#add-your-own-chore).

## Try it without a robot

You need Python 3.12 or newer. This runs a simulated arm for a minute:

```bash
git clone https://github.com/pkowalik/chorearm.git
cd chorearm
pip install ./software
chorearm simulate
chorearm list
```

With `pip install "./software[robot]"`, you can also [teach, train and run](docs/TRAINING.md#0-practice-without-the-arm) the simulated arm with the real LeRobot.

## Build one

| Step | Guide |
|---|---|
| 1. Buy the parts, about $530 with the leader arm's motors | [Parts list with store links](docs/PARTS.md) |
| 2. Print the parts, about 1.8 kg of PETG | [Print settings](#print-settings) |
| 3. Put it together | [Assembly](docs/ASSEMBLY.md) |
| 4. Set it up and test the stop | [Setup](docs/SETUP.md) |
| 5. Teach it a chore | [Training](docs/TRAINING.md) |

**Main components:** six Feetech STS3215 12 V bus servos, a Waveshare Bus Servo Adapter (A), two USB cameras, a 12 V 5 A power supply, a boxed emergency stop, and an SO-101 leader arm. Store links for each are in the [parts list](docs/PARTS.md).

## Print settings

Use **PETG** with 0.2 mm layers, and TPU for the clamp pads. STL files are already turned the right way up. Ready-made plates are in [`hardware/3mf`](hardware/3mf), and STEP files in [`hardware/step`](hardware/step). **Measure one of your motors first**, as [assembly step 1](docs/ASSEMBLY.md) says.

| File | Copies | Walls | Infill |
|---|---|---|---|
| `base.stl` | 1 | 4 | 25 % |
| `lid.stl` | 1 | 5 | 40 % |
| `bearing_ring.stl`, `turret_ring.stl` | 1 each | 5 | 100 % |
| `turret.stl` (supports) | 1 | 5 | 40 % |
| `turret_cheek.stl` | 1 | 4 | 60 % |
| `clamp.stl` (some supports) | 3 | 8 | 60 % |
| `clamp_knob.stl` | 3 | 5 | 50 % |
| `clamp_pad.stl`, in TPU | 3 | 4 | 60 % |
| `link_core.stl` | 2 | 5 | 30 % |
| `link_plate_a.stl`, `link_plate_b.stl` (supports) | 2 each | 6 | 100 % |
| `wrist_core.stl` | 1 | 5 | 35 % |
| `wrist_plate_a.stl`, `wrist_plate_b.stl` | 1 each | 6 | 100 % |
| `wrist_cap.stl`, `hub.stl` | 1 each | 5 | 60 % |
| `gripper.stl`, `jaw_core.stl` | 1 each | 5 | 40 % |
| `gripper_plate_a.stl`, `gripper_plate_b.stl` | 1 each | 4 | 50 % |
| `jaw_plate_a.stl`, `jaw_plate_b.stl`, `camera_arm.stl` | 1 each | 5 | 50 % |
| `mast_foot.stl`, `mast_head.stl` | 1 each | 5 | 40 % |

**Green tools, for food:** `food_pusher.stl` (supports; 5 walls, 25 %), `button_poker.stl` (8 walls, 60 %), `stand_food.stl` × 2 (3 walls, 20 %).

**Red tools, for cleaning:** `pad_holder.stl`, `brush_holder.stl` and `litter_scoop.stl` (supports; 8 walls, 40 %), `stand_clean.stl` × 3 (3 walls, 20 %).

## Safety

- **A trained model can do something wild at any time.** The guard limits it, but it can't see a person, a pet or a blade. Stay out of its reach, about 70 cm (28 in), while it has power.
- **The arm drops whenever it loses power,** on purpose or not. Keep a towel under it and nothing fragile.
- **Never mix cleaners.** Use one, follow its label, and [spread it only while the arm is unplugged](docs/chores/shower.md#use-it).
- **The motors aren't waterproof.** No running water. Keep the power supply outside wet rooms, on a GFCI outlet.
- **Unplug the slicer or peeler** before you reach in or clear a jam.
- **Keep children and pets out of the room.** Fingers can be pinched in the joints and the gripper.
- Don't leave it running when nobody is home.
- It isn't a certified appliance. Have somebody qualified check your build before you rely on it.

## Limits

- It lifts about **200 g (7 oz)**, and that only within 30 cm (12 in). Its own weight takes over half its shoulder's strength when it's stretched out.
- It scrubs gently, one patch of about 30 cm at a time. You move it.
- Each model learns **one chore in one place**. Move a camera, and you may have to teach it more.
- You need an NVIDIA graphics card for training, your own or rented.

## How it works

| Piece | What it does |
|---|---|
| [`arm.py`](software/lerobot_robot_chorearm/arm.py) | The arm's shape and weight |
| [`guard.py`](software/lerobot_robot_chorearm/guard.py) | Limits every move, and stops on trouble |
| [`chores/`](software/lerobot_robot_chorearm/chores) | One text file for each chore: its task, tool and limits |
| [`chorearm.py`](software/lerobot_robot_chorearm/chorearm.py) | The LeRobot plugin, `--robot.type=chorearm` |
| [`phone.py`](software/lerobot_robot_chorearm/phone.py) | The stop page |
| [`practice.py`](software/lerobot_robot_chorearm/practice.py) | The simulated arm |

The arm was designed in 3D Builds. Its STEP files open in any CAD program.

## Help out

[Teach it a chore and tell us how it went](CONTRIBUTING.md). Failures are useful too.

## Thanks

To [LeRobot](https://github.com/huggingface/lerobot) and the [SO-101](https://github.com/TheRobotStudio/SO-ARM100), which made arms like this possible. ChoreArm isn't connected with either.

## License

[Apache 2.0](LICENSE), for the software and the hardware files.
