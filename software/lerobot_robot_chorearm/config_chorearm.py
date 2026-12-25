from dataclasses import dataclass

from lerobot.robots import RobotConfig
from lerobot.robots.so_follower import SO101FollowerConfig
from lerobot.teleoperators import TeleoperatorConfig


@RobotConfig.register_subclass("chorearm")
@dataclass
class ChoreArmConfig(SO101FollowerConfig):
    # Which chore's limits to use: a name such as "carrots", or a .toml file
    chore: str = "practice"
    # Joints whose motor counts the other way, such as "elbow_flex,gripper".
    # `chorearm joints` shows you which.
    flip: str = ""
    # No arm and no cameras: a drawn arm at a drawn counter
    simulate: bool = False
    # Serve the stop page to your phone on this port. 0 turns it off, which
    # only chores that you stay beside allow.
    phone_port: int = 0
    # Stop after this long. 0 means no limit, for teaching.
    minutes: float = 0.0


@TeleoperatorConfig.register_subclass("chorearm_practice")
@dataclass
class PracticeTeacherConfig(TeleoperatorConfig):
    """Teaches the simulated arm by itself, so that you can try every step."""
