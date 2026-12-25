"""The arm as LeRobot sees it: an SO-101 follower with a guard in front."""

import logging
import time

from lerobot.robots.so_follower import SO101Follower
from lerobot.utils.decorators import check_if_not_connected

from . import arm
from .chore import load
from .config_chorearm import ChoreArmConfig
from .guard import Guard
from .phone import StopPage

log = logging.getLogger(__name__)


class ChoreArm(SO101Follower):
    config_class = ChoreArmConfig
    name = "chorearm"
    # Save the moves that were really sent, so that the model learns the limits
    record_sent_action = True

    def __init__(self, config):
        self.chore = load(config.chore)
        if self.chore.phone and not config.phone_port and not config.simulate:
            raise ValueError(f"{self.chore.title} needs --robot.phone_port=8080, to stop it from another room")
        self.flip = [j for j in config.flip.split(",") if j]
        if set(self.flip) - set(arm.JOINTS):
            raise ValueError(f"flip must be joint names: {', '.join(arm.JOINTS)}")
        super().__init__(config)
        self.world = None
        if config.simulate:
            from .practice import SimBus, World

            self.world = World()
            self.bus = SimBus(self.world, self.bus.motors)
            self.cameras = self.world.cameras()
        self.guard = None
        self.page = None

    def configure(self):
        super().configure()
        for motor in self.bus.motors:
            if motor != "gripper":
                # 1000 is full strength. The servo's own cut-out, which would
                # drop the arm, comes at 80 percent.
                self.bus.write("Torque_Limit", motor, 780)

    def connect(self, calibrate=True):
        super().connect(calibrate)
        self.guard = Guard(self.chore, time.monotonic, self.config.minutes)
        self.said = False
        self.looked = 0.0
        self.loads = None
        if self.config.phone_port:
            self.page = StopPage(self.config.phone_port, self.chore.title)
            print(f"\nOpen this on your phone: {self.page.url}\nThe arm moves only while the page is open.\n")

    def get_observation(self):
        obs = super().get_observation()
        q = arm.from_lerobot({j: obs[f"{j}.pos"] for j in arm.JOINTS}, self.flip)
        obs.update({f"{j}.pos": v for j, v in q.items()})
        return obs

    @check_if_not_connected
    def send_action(self, action):
        want = {k.removesuffix(".pos"): float(v) for k, v in action.items() if k.endswith(".pos")}
        tries = self.config.num_read_retries
        present = arm.from_lerobot(self.bus.sync_read("Present_Position", num_retry=tries), self.flip)
        temps = None
        if time.monotonic() - self.looked > 0.2:
            self.looked = time.monotonic()
            # Load comes in tenths of a percent
            load = self.bus.sync_read("Present_Load", num_retry=tries)
            self.loads = {j: v / 10 for j, v in load.items()}
            temps = self.bus.sync_read("Present_Temperature", num_retry=tries)
        self.guard.watch(present, self.loads, temps)
        if self.page:
            if self.page.stopped:
                self.guard.trip("stopped from the phone", present)
            elif self.page.quiet():
                # Wait where it is, and carry on when the phone comes back
                want = self.guard.goal or present
        goal = self.guard.check(want, present)
        self.bus.sync_write("Goal_Position", arm.to_lerobot(goal, self.flip))
        if self.guard.tripped and not self.said:
            self.said = True
            log.error("STOPPED: %s. The arm is holding still. Hold it up, then press Ctrl+C.", self.guard.tripped)
        if self.page:
            self.page.say = self.guard.tripped
        return {f"{j}.pos": goal[j] for j in arm.JOINTS}

    def disconnect(self):
        if self.page:
            self.page.close()
            self.page = None
        super().disconnect()
