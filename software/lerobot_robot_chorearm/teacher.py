"""Stands in for the leader arm when you practice in simulation."""

from functools import cached_property

from lerobot.teleoperators import Teleoperator

from . import arm, practice
from .config_chorearm import PracticeTeacherConfig
from .plan import Plan


class PracticeTeacher(Teleoperator):
    config_class = PracticeTeacherConfig
    name = "chorearm_practice"
    is_connected = False
    is_calibrated = True

    def __init__(self, config):
        super().__init__(config)
        self.plan = None

    @cached_property
    def action_features(self):
        return {f"{j}.pos": float for j in arm.JOINTS}

    feedback_features = {}

    def connect(self, calibrate=True):
        if practice.CURRENT is None:
            raise RuntimeError("The practice teacher only works with --robot.simulate=true")
        self.plan = Plan(practice.CURRENT)
        self.is_connected = True

    def calibrate(self):
        pass

    def configure(self):
        pass

    def get_action(self):
        return {f"{j}.pos": float(v) for j, v in self.plan.goal().items()}

    def send_feedback(self, feedback):
        pass

    def disconnect(self):
        self.is_connected = False
