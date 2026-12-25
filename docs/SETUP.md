# Set it up

You need a Linux, Mac or Windows computer with Python 3.12 or newer and two free USB ports for the arms, plus two for the cameras. Training needs an NVIDIA graphics card, in this computer or a rented one.

## 1. Install the software

```bash
git clone https://github.com/pkowalik/chorearm.git
cd chorearm
python -m venv env
source env/bin/activate          # on Windows: env\Scripts\activate
pip install "./software[robot]"
```

Run the `activate` line again in every new terminal. You also need [ffmpeg](https://ffmpeg.org/download.html).

Then make sure it works, before you own any parts:

```bash
chorearm simulate
chorearm teach practice --practice --episodes 2
```

## 2. Number the motors

Do this **on the bench, before you build anything**, with one motor plugged in at a time. Both arms use LeRobot's own tool, which tells you when to plug in each one:

```bash
lerobot-find-port
lerobot-setup-motors --robot.type=so101_follower --robot.port=/dev/ttyACM0
lerobot-setup-motors --teleop.type=so101_leader --teleop.port=/dev/ttyACM1
```

The first line is ChoreArm, with **12 V** motors. The second is the leader arm, with **7.4 V** motors on its own power supply. **Never plug a 7.4 V motor into the 12 V board.**

Now build ChoreArm with the [assembly guide](ASSEMBLY.md), and the leader arm with [LeRobot's SO-101 guide](https://huggingface.co/docs/lerobot/so101).

## 3. Fill in your settings

Run `chorearm teach carrots --print` once. It makes a file called `chorearm.toml`. Put in your ports, and the camera numbers that `lerobot-find-cameras opencv` shows.

## 4. Test the red button

1. Clear the counter. Keep faces, hands, children and pets away from the arm.
2. **Hold the arm up**, and switch the power on.
3. Press the red button. It's in a box on a cable, so that you can hold it beyond the arm's reach. Every motor must go limp. **The arm always drops when it stops,** so keep a folded towel under it.
4. Lift the arm, twist the button to let it up, and check that it doesn't move by itself.

Do this before every job.

## 5. Calibrate both arms

```bash
chorearm joints
lerobot-calibrate --teleop.type=so101_leader --teleop.port=/dev/ttyACM1 --teleop.id=leader
```

Each asks you to put the arm in the middle, then move every joint from stop to stop. **Go all the way to both stops.** The software works out where zero is from them.

`chorearm joints` then shows what it thinks each joint is doing. Move one joint at a time by hand, and read the words:

- If a joint says the opposite of what you see, add its name to `flip` in `chorearm.toml`, such as `flip = "elbow_flex,gripper"`.
- **Don't skip this.** The box that keeps the tool in is only right if these are right.

## 6. Move it slowly

```bash
chorearm teach practice --episodes 1
```

Hold the leader arm in the same pose as ChoreArm before you start. Then move slowly, with nothing in the gripper and one hand near the red button. Check that:

- Every joint follows the leader the same way round
- It stops at the edge of its box, and slides along it
- It stops, and says so, if you push back firmly on the hand
- No cable pulls tight

Then go on to [training](TRAINING.md).

## If something is wrong

| What you see | Try this |
|---|---|
| A motor isn't found | Its cable, its number, and the 12 V supply |
| It jumps when it starts | The leader wasn't in the same pose, or `flip` is wrong |
| `servo is hot` | Let it cool. Work closer to the base, and don't hold a load still for long |
| It sags or shakes | Too much weight, too far out, or a loose horn screw |
| The clamp slips | Tighten it before each job. Printed clamps loosen slowly |

## Your home and your data

The recordings stay on your computer unless you add `--upload`. They show your kitchen or bathroom, so look before you share. The phone stop page works only on your own network. Anyone with its link can stop the arm, but nobody can start or steer it from there.
