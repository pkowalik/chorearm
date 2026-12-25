"""The `chorearm` command. It fills in LeRobot's long commands for you."""

import argparse
import shlex
import subprocess
import sys
import tomllib
from pathlib import Path

from .chore import KINDS, load, names

SETTINGS = Path("chorearm.toml")
FIRST = """# Settings for your arm. `lerobot-find-port` and `lerobot-find-cameras` tell you what goes here.
hf_user = "your-name"            # your Hugging Face name
arm_port = "/dev/ttyACM0"        # on Windows, something like COM5
leader_port = "/dev/ttyACM1"
top_camera = 0
wrist_camera = 2
phone_port = 8080
flip = ""                        # `chorearm joints` tells you if this needs anything
"""


def settings(practice):
    if SETTINGS.exists():
        return tomllib.loads(SETTINGS.read_text(encoding="utf-8"))
    if practice:
        return {"hf_user": "local"}
    SETTINGS.write_text(FIRST, encoding="utf-8")
    raise ValueError(f"I made {SETTINGS}. Fill it in, then run this again.")


def robot(c, s, practice):
    out = ["--robot.type=chorearm", "--robot.id=chorearm", f"--robot.chore={c.source}"]
    if practice:
        return out + ["--robot.simulate=true", "--robot.port=practice"]
    cam = "{{type: opencv, index_or_path: {}, width: 640, height: 480, fps: 30}}"
    out += [
        f"--robot.port={s['arm_port']}",
        f"--robot.cameras={{top: {cam.format(s['top_camera'])}, wrist: {cam.format(s['wrist_camera'])}}}",
    ]
    if s.get("flip"):
        out.append(f"--robot.flip={s['flip']}")
    if c.phone:
        out.append(f"--robot.phone_port={s['phone_port']}")
    return out


def dataset(c, s):
    return f"{s['hf_user']}/chorearm-{c.name}"


def command(step, c, s, practice=False, policy="act", steps=None, model=None, upload=False, resume=False, episodes=None, device="cuda"):
    """The LeRobot command for one step, as a list of words."""
    trained = f"outputs/{c.name}-{policy}"
    hub = "true" if upload else "false"
    data = [f"--dataset.repo_id={dataset(c, s)}"]
    # SmolVLA has its own names for the cameras
    names_ = '--rename_map={"observation.images.top": "observation.images.camera1", "observation.images.wrist": "observation.images.camera2"}'
    if step == "teach":
        teacher = (
            ["--teleop.type=chorearm_practice"]
            if practice
            else ["--teleop.type=so101_leader", f"--teleop.port={s['leader_port']}", "--teleop.id=leader"]
        )
        return [
            "lerobot-record", *robot(c, s, practice), *teacher, *data,
            f"--dataset.single_task={c.task}",
            f"--dataset.num_episodes={episodes or c.episodes}",
            f"--dataset.episode_time_s={c.episode_s}",
            f"--dataset.reset_time_s={c.reset_s}",
            f"--dataset.push_to_hub={hub}",
            "--dataset.no_stamp=true",
            *(["--resume=true"] if resume else []),
            *(["--play_sounds=false"] if practice else []),
        ]
    if step == "train":
        if policy == "smolvla":
            kind = ["--policy.path=lerobot/smolvla_base", names_, "--batch_size=16"]
        else:
            kind = ["--policy.type=act", "--batch_size=8"]
        return [
            "lerobot-train", *data, *kind,
            f"--steps={steps or (20000 if policy == 'smolvla' else 80000)}",
            f"--output_dir={trained}", f"--job_name=chorearm-{c.name}",
            f"--policy.device={device}", f"--policy.push_to_hub={hub}",
            *([f"--policy.repo_id={dataset(c, s)}-{policy}"] if upload else []),
        ]
    return [
        "lerobot-rollout", "--strategy.type=base", *robot(c, s, practice),
        f"--policy.path={model or trained + '/checkpoints/last/pretrained_model'}",
        f"--device={device}",
        *([names_] if policy == "smolvla" else []),
        f"--task={c.task}", f"--duration={int(c.minutes * 60)}", f"--robot.minutes={c.minutes + 0.5:g}",
        *(["--play_sounds=false"] if practice else []),
    ]


def show(c):
    print(f"\n{c.title}\n{'=' * len(c.title)}\nWhy: {c.why}.")
    print(f"Tool: {c.tool} ({KINDS[c.kind]})")
    for title, lines in (("Before", c.before), ("You", c.you), ("The arm", c.arm), ("Afterward", c.after)):
        print(f"\n{title}:")
        for line in lines:
            print(f"  - {line}")
    x, y, z = c.box
    print(f"\nLimits: {c.speed:g} degrees a second, stops if a joint pushes {c.push:g} % too hard, {c.minutes:g} minutes.")
    print(f"The {c.point} stay{'' if c.point == 'fingers' else 's'} {x[0]} to {x[1]} mm in front, {-y[0]} mm right to {y[1]} mm left, {z[0]} to {z[1]} mm up.")
    print(f"Done when: {c.done}.\n")


def main(argv=None):
    p = argparse.ArgumentParser(prog="chorearm", description="Teach a robot arm your chores.")
    sub = p.add_subparsers(dest="do", required=True)
    sub.add_parser("list", help="every chore")
    sub.add_parser("simulate", help="run the practice arm for a minute, without LeRobot")
    sub.add_parser("joints", help="check which way each joint turns, with the motors loose")
    a = sub.add_parser("show", help="one chore: what you do, what it does, and its limits")
    a.add_argument("chore")
    a = sub.add_parser("new", help="start your own chore, or change one of these")
    a.add_argument("chore")
    a.add_argument("--from", dest="base", default="practice", help="which chore to copy")
    for step, text in (("teach", "record yourself doing it"), ("train", "train a model on it"), ("run", "let the model try")):
        a = sub.add_parser(step, help=text)
        a.add_argument("chore")
        a.add_argument("--practice", action="store_true", help="use the simulated arm")
        a.add_argument("--print", action="store_true", dest="only_print", help="only print LeRobot's command")
        a.add_argument("--policy", choices=["act", "smolvla"], default="act")
        a.add_argument("--upload", action="store_true", help="share it on Hugging Face. Videos may show your home")
        a.add_argument("--resume", action="store_true", help="add to what you recorded before")
        a.add_argument("--episodes", type=int)
        a.add_argument("--steps", type=int)
        a.add_argument("--minutes", type=float, help="run for less time than the chore allows")
        a.add_argument("--model", help="a trained model's folder or Hugging Face name")
        a.add_argument("--device", default="cuda", help="cuda, mps or cpu")
    o = p.parse_args(argv)
    try:
        return act(o)
    except (ValueError, KeyError) as e:
        print(f"chorearm: {e}", file=sys.stderr)
        return 2


def act(o):
    if o.do == "list":
        for n in names():
            c = load(n)
            print(f"{n:<10} {c.title:<22} {c.tool:<13} {c.why}")
        return 0
    if o.do == "simulate":
        from .plan import run

        world, guard = run(load("practice"), 60)
        print(f"In a minute it fed {world.fed} pieces and dropped {world.missed}. {guard.tripped or 'Nothing stopped it.'}")
        return 0 if world.fed and not world.missed else 1
    if o.do == "joints":
        return joints(settings(False))
    if o.do == "new":
        path = Path(f"{o.chore}.toml")
        if path.exists() or not o.chore.replace("-", "").replace("_", "").isalnum():
            raise ValueError(f"Pick another name than {o.chore}")
        if o.base not in names():
            raise ValueError(f"There is no chore called {o.base}")
        text = (Path(__file__).parent / "chores" / f"{o.base}.toml").read_text(encoding="utf-8")
        path.write_text(text, encoding="utf-8")
        print(f"I made {path}, a copy of {o.base}. Change it, then look it over: chorearm show {path}")
        return 0
    c = load(o.chore)
    if o.do == "show":
        show(c)
        return 0
    if o.minutes:
        c.minutes = min(c.minutes, o.minutes)
    s = settings(o.practice)
    words = command(o.do, c, s, o.practice, o.policy, o.steps, o.model, o.upload, o.resume, o.episodes, o.device)
    if o.only_print:
        print(" \\\n  ".join(shlex.quote(w) for w in words))
        return 0
    if o.do != "train" and not o.practice:
        show(c)
        if c.kind == "chemical" and o.do == "run":
            print("Test the red button and the phone's Stop with plain water first, and only then use a cleaner.")
            print("Never spread or pour a cleaner while the arm has power. It moves as soon as your phone connects.")
        else:
            print("Test the red button now. Hold the arm up, press it, and check that the arm goes limp.")
        print("Leave the arm resting on its towel. It goes back to where it starts, and drops when it ends.")
        if input("Type yes when everything above is ready: ").strip().lower() != "yes":
            return 1
    return subprocess.call(words)


JOINT_WORDS = {
    "shoulder_pan": ("turned left", "turned right"),
    "shoulder_lift": ("leaning back", "leaning forward"),
    "elbow_flex": ("elbow opened up", "elbow folded down"),
    "wrist_flex": ("hand bent up", "hand bent down"),
    "wrist_roll": ("rolled left", "rolled right"),
    "gripper": ("nearly closed", "open"),
}


def joints(s, seconds=600):
    """Show what the arm thinks its joints are doing, with the motors loose."""
    import time

    from . import arm
    from .chorearm import ChoreArm
    from .config_chorearm import ChoreArmConfig

    robot = ChoreArm(ChoreArmConfig(port=s["arm_port"], id="chorearm", flip=s.get("flip", "")))
    robot.bus.connect()
    if not robot.is_calibrated:
        robot.calibrate()
    robot.bus.disable_torque()
    print("The motors are loose. Move one joint at a time by hand, and check that the words are true.")
    print("If a joint says the opposite, add its name to flip in chorearm.toml. Ctrl+C ends this.\n")
    end = time.monotonic() + seconds
    try:
        while time.monotonic() < end:
            q = arm.from_lerobot(robot.bus.sync_read("Present_Position", num_retry=3), robot.flip)
            print("   ".join(f"{j} {v:+.0f} {JOINT_WORDS[j][v > (50 if j == 'gripper' else 0)]}" for j, v in q.items()), end="    \r")
            time.sleep(0.2)
    except KeyboardInterrupt:
        print()
    finally:
        robot.bus.disconnect(True)
    return 0
