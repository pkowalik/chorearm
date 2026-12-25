"""ChoreArm. With LeRobot installed, importing this adds --robot.type=chorearm."""

from importlib.util import find_spec

if find_spec("lerobot"):
    from .config_chorearm import ChoreArmConfig, PracticeTeacherConfig  # noqa: F401
    from .chorearm import ChoreArm  # noqa: F401
    from .teacher import PracticeTeacher  # noqa: F401
