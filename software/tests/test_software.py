import json
import math
import random
import urllib.error
import urllib.request

import pytest

from lerobot_robot_chorearm import arm, cli, plan, practice
from lerobot_robot_chorearm.chore import Chore, load, names
from lerobot_robot_chorearm.guard import Guard
from lerobot_robot_chorearm.phone import StopPage


class Clock:
    t = 100.0

    def __call__(self):
        return self.t


def start(chore="practice", minutes=0.0):
    clock = Clock()
    return Guard(load(chore), clock, minutes), clock, dict(practice.HOME)


@pytest.mark.parametrize("name", names())
def test_chores_load_and_make_commands(name):
    c = load(name)
    s = {"hf_user": "me", "arm_port": "A", "leader_port": "B", "top_camera": 0, "wrist_camera": 1, "phone_port": 8080}
    for step in ("teach", "train", "run"):
        words = cli.command(step, c, s, policy="smolvla")
        assert words[0].startswith("lerobot-")
    assert ("--robot.phone_port=8080" in words) == c.phone


def test_chores_that_make_no_sense_are_refused():
    good = {k: v for k, v in vars(load("shower")).items()}
    for bad in ({"phone": False}, {"speed": 200}, {"push": 90.0}, {"point": "knife"}, {"kind": "x"}, {"box": [[0, 1], [0, 1], [-50, 9]]}):
        with pytest.raises(ValueError):
            Chore(**{**good, **bad})


def test_reach_is_the_opposite_of_tip():
    rng = random.Random(1)
    hits = 0
    for _ in range(500):
        want = (rng.uniform(80, 330), rng.uniform(-250, 250), rng.uniform(5, 250))
        q = arm.reach(*want, down=rng.uniform(20, 90), point="food pusher")
        if q:
            hits += 1
            assert math.dist(arm.tip({**q, "gripper": 0}, "food pusher"), want) < 1e-6
    assert hits > 50


def test_practice_arm_feeds_pieces():
    for seed in range(4):
        world, guard = plan.run(load("practice"), 60, seed)
        assert world.fed >= 8 and world.missed == 0 and not guard.tripped


def test_wild_model_stays_inside_its_limits():
    rng = random.Random(3)
    chore = load("practice")
    last = {}
    far = [0.0]

    def wild(t, want, world):
        return {j: rng.uniform(-400, 400) for j in arm.JOINTS}

    def watch(world, guard, want):
        assert guard.outside(guard.goal) < 0.01
        far[0] = max(far[0], guard.outside(world.q))
        assert max(arm.weight(guard.goal).values()) <= 62.1
        if last:
            for j in arm.JOINTS[:5]:
                assert abs(guard.goal[j] - last[j]) <= chore.speed / 30 + 1e-6
        last.update(guard.goal)
        for j, (lo, hi) in arm.LIMITS.items():
            assert lo - 1e-9 <= guard.goal[j] <= hi + 1e-9

    plan.run(chore, 120, 5, watch, wild)
    # The arm itself lags its goal, so it may cut a corner a little
    assert far[0] < 15


def test_nonsense_command_stops_for_good():
    guard, clock, q = start()
    guard.check(q, q)
    held = guard.check({**q, "elbow_flex": math.nan}, q)
    assert guard.tripped and held == q
    clock.t += 0.03
    assert guard.check({**q, "elbow_flex": 20.0}, q) == q


def test_missing_joint_stops():
    guard, clock, q = start()
    guard.check({k: v for k, v in q.items() if k != "gripper"}, q)
    assert guard.tripped


def test_pushing_too_hard_stops_but_a_short_bump_does_not():
    guard, clock, q = start()
    hard = {**dict.fromkeys(arm.JOINTS, 5.0), "elbow_flex": -75.0}
    for _ in range(4):
        clock.t += 0.1
        guard.watch(q, hard)
    assert not guard.tripped
    guard.watch(q, dict.fromkeys(arm.JOINTS, 5.0))
    for _ in range(9):
        clock.t += 0.1
        guard.watch(q, hard)
    assert "elbow_flex" in guard.tripped


def test_hot_servo_and_bad_reading_stop():
    guard, clock, q = start()
    guard.watch(q, None, {"shoulder_lift": 66})
    assert "hot" in guard.tripped
    guard, clock, q = start()
    guard.check(q, q)
    guard.watch({**q, "wrist_flex": math.inf})
    assert guard.tripped and guard.check(q, q) == q


def test_time_limit_is_for_running_only():
    for minutes, stops in ((1, True), (0, False)):
        guard, clock, q = start(minutes=minutes)
        guard.watch(q)
        clock.t += 120
        guard.watch(q)
        assert bool(guard.tripped) == stops


def test_stop_keeps_the_grip():
    guard, clock, q = start()
    guard.check(q, q)
    for _ in range(40):
        clock.t += 0.03
        guard.check({**q, "gripper": 10.0}, {**q, "gripper": 30.0})
    guard.trip("test", {**q, "gripper": 30.0})
    assert guard.goal["gripper"] == 10.0


def test_slow_computer_makes_no_jump():
    guard, clock, q = start()
    guard.check(q, q)
    clock.t += 5
    goal = guard.check({**q, "shoulder_pan": 90.0}, q)
    assert goal["shoulder_pan"] <= 4.6


def test_goal_waits_for_a_blocked_arm():
    guard, clock, q = start()
    for _ in range(100):
        clock.t += 0.033
        goal = guard.check({**q, "shoulder_pan": 40.0}, q)
    assert goal["shoulder_pan"] < 14


def post(page, path, key):
    r = urllib.request.Request(f"http://127.0.0.1:{page.port}{path}", b"", {"X-Key": key}, method="POST")
    return json.load(urllib.request.urlopen(r, timeout=3))


def test_stop_page():
    page = StopPage(0, "Test", limit=0.3)
    try:
        assert page.quiet()
        with pytest.raises(urllib.error.HTTPError):
            post(page, "/here", "wrong")
        assert page.quiet()
        post(page, "/here", page.key)
        assert not page.quiet()
        assert post(page, "/stop", page.key)["stopped"] and page.stopped
        assert post(page, "/here", page.key)["stopped"]
        html = urllib.request.urlopen(f"http://127.0.0.1:{page.port}/").read().decode()
        assert page.key not in html
    finally:
        page.close()


def test_command_line(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert cli.main(["list"]) == 0
    assert cli.main(["show", "nothing"]) == 2
    assert cli.main(["new", "dust", "--from", "shower"]) == 0 and cli.main(["show", "dust.toml"]) == 0
    assert cli.main(["teach", "carrots", "--print"]) == 2  # it writes the settings first
    assert cli.main(["teach", "carrots", "--print"]) == 0
    assert "so101_leader" in capsys.readouterr().out


def test_its_own_weight_is_not_pushing():
    guard, clock, _ = start()
    q = {**practice.HOME, "shoulder_lift": 70.0, "elbow_flex": -60.0, "wrist_flex": 0.0}
    own = arm.weight(q, "fingers", 30)
    assert own["shoulder_lift"] > 45
    for _ in range(20):
        clock.t += 0.1
        guard.watch(q, {**dict.fromkeys(arm.JOINTS, 5.0), **own})
    assert not guard.tripped


def test_shape_matches_the_drawings():
    zero = dict.fromkeys(arm.JOINTS, 0.0)
    _, elbow, wrist, tip = arm.points(zero)
    assert elbow == pytest.approx((28, 0, 230)) and wrist == pytest.approx((154, 0, 258)) and tip == pytest.approx((328, 0, 258))
    assert arm.tip({**zero, "shoulder_pan": 90.0})[1] < 0  # positive turns right
    assert arm.tip(zero, "food pusher") == pytest.approx((154 + 251.5, 0, 258 - 58.2))
    assert arm.weight({**zero, "shoulder_lift": 88.0, "elbow_flex": -88.0})["shoulder_lift"] == pytest.approx(61, abs=2)


def test_flipped_motors_come_back_the_same():
    q = {j: 20.0 for j in arm.JOINTS}
    flip = ["elbow_flex", "gripper"]
    raw = arm.to_lerobot(q, flip)
    assert arm.from_lerobot(raw, flip) == pytest.approx(q)
    assert raw["gripper"] == 80 and raw["elbow_flex"] == pytest.approx(-(20 - arm.MIDDLE["elbow_flex"]))


def test_leader_and_arm_agree_where_zero_is():
    q = {j: 10.0 for j in arm.JOINTS}
    assert arm.to_lerobot(arm.from_lerobot(q)) == pytest.approx(q)
    for j in arm.JOINTS[:4]:
        # The calibration sweep's middle must be the middle of the real travel
        assert arm.from_lerobot({j: 0.0})[j] == pytest.approx(sum(arm.LIMITS[j]) / 2)


def test_fingers_stay_above_the_slicer():
    rng = random.Random(2)
    chore = load("carrots")
    guard, clock, q = start("carrots")
    for _ in range(4000):
        clock.t += 1 / 30
        q = guard.check({j: rng.uniform(*arm.LIMITS[j]) for j in arm.JOINTS}, q)
        x, y, z = arm.tip(q)
        (x0, x1), (y0, y1), (_, top) = chore.keep_out
        assert not (x0 + 0.01 < x < x1 and y0 < y < y1 - 0.01 and z < top - 0.01)
