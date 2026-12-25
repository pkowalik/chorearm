"""These run only where LeRobot is installed."""

import pytest

pytest.importorskip("lerobot")
from lerobot.robots import make_robot_from_config  # noqa: E402

from lerobot_robot_chorearm import ChoreArmConfig, arm, chorearm, practice  # noqa: E402


@pytest.fixture
def robot(tmp_path):
    r = make_robot_from_config(ChoreArmConfig(port="none", simulate=True, calibration_dir=tmp_path))
    r.connect()
    yield r
    r.disconnect()


def test_moves_through_the_guard(robot):
    home = {f"{j}.pos": v for j, v in practice.HOME.items()}
    robot.send_action(home)
    sent = robot.send_action({**home, "shoulder_pan.pos": 90.0})
    assert set(sent) == set(robot.action_features)
    assert sent["shoulder_pan.pos"] < 6
    assert robot.bus.written["Torque_Limit", "elbow_flex"] < 800
    obs = robot.get_observation()
    assert obs["top"].shape == robot.observation_features["top"]


def test_stops_when_a_servo_is_hot(robot):
    robot.world.temp["elbow_flex"] = 70
    robot.looked = 0
    home = {f"{j}.pos": v for j, v in practice.HOME.items()}
    robot.send_action(home)
    assert "hot" in robot.guard.tripped


def test_waits_for_the_phone(tmp_path):
    port = 18473
    r = make_robot_from_config(ChoreArmConfig(port="none", simulate=True, phone_port=port, calibration_dir=tmp_path))
    r.connect()
    try:
        want = {f"{j}.pos": v for j, v in practice.HOME.items()} | {"shoulder_pan.pos": 50.0}
        for _ in range(5):
            assert abs(r.send_action(want)["shoulder_pan.pos"]) < 1e-6
        r.page.stopped = True
        r.send_action(want)
        assert "phone" in r.guard.tripped
    finally:
        r.disconnect()


def test_chemical_chores_need_a_phone():
    with pytest.raises(ValueError, match="phone_port"):
        chorearm.ChoreArm(ChoreArmConfig(port="none", chore="oven"))


def test_joint_names_match_lerobot(robot):
    assert tuple(robot.bus.motors) == arm.JOINTS
