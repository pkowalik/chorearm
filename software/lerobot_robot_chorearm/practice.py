"""A drawn arm at a drawn counter, to practice on before you build anything.

It has servos that lag, one piece of carrot, and a chute. There is no real
weight or friction, so it tests the steps and the limits, not the arm.
"""

import math
import random
import time
from contextlib import contextmanager

import cv2
import numpy as np

from . import arm

CHUTE = (190.0, -140.0, 80.0)  # its middle, and the height of its rim
HOME = {"shoulder_pan": 0.0, "shoulder_lift": -40.0, "elbow_flex": 30.0, "wrist_flex": 70.0, "wrist_roll": 0.0, "gripper": 80.0}
CURRENT = None  # the latest world, for the practice teacher

BOARD, COUNTER, WHITE, TEAL, ORANGE = (196, 226, 240), (168, 170, 164), (244, 246, 248), (140, 130, 40), (30, 120, 240)


class World:
    def __init__(self, seed=None, clock=time.monotonic):
        global CURRENT
        CURRENT = self
        self.random = random.Random(seed)
        self.clock = clock
        self.then = clock()
        self.q = dict(HOME)
        self.goal = dict(HOME)
        self.load = dict.fromkeys(arm.JOINTS, 6.0)
        self.temp = dict.fromkeys(arm.JOINTS, 31.0)
        self.held = False
        self.fed = self.missed = 0
        self.new_piece()

    def new_piece(self):
        a = self.random.uniform(-0.15, 0.75)
        r = self.random.uniform(190, 280)
        self.piece = [r * math.cos(a), r * math.sin(a), 10.0]
        self.turn = self.random.uniform(-25, 25)

    def step(self):
        now = self.clock()
        dt = min(now - self.then, 0.1)
        self.then = now
        for j, goal in self.goal.items():
            move = (goal - self.q[j]) * (1 - math.exp(-dt / 0.07))
            most = 200 * dt
            self.q[j] += min(max(move, -most), most)
        tip = arm.tip(self.q)
        if self.held:
            self.q["gripper"] = max(self.q["gripper"], 30.0)
            self.piece = [*tip[:2], max(tip[2], 10.0)]
            if self.goal["gripper"] > 50:
                self.held = False
                over = math.dist(self.piece[:2], CHUTE[:2]) < 26 and self.piece[2] > CHUTE[2]
                if over:
                    self.fed += 1
                    self.new_piece()
                else:
                    self.missed += 1
                    self.piece[2] = 10.0
                    if arm.reach(*self.piece[:2], 20.0) is None:
                        self.new_piece()
        elif self.goal["gripper"] < 40 and 25 < self.q["gripper"] < 45 and math.dist(tip, self.piece) < 16:
            self.held = True

    # Pictures, in blue, green, red
    def _top(self, w=320, h=240):
        img = np.full((h, w, 3), COUNTER, np.uint8)

        def at(x, y):
            return int(round(w / 2 - y * 0.48)), int(round(h - 24 - x * 0.48))

        cv2.rectangle(img, at(300, 250), at(150, -70), BOARD, -1)
        cv2.circle(img, at(*CHUTE[:2]), 19, WHITE, -1, cv2.LINE_AA)
        cv2.circle(img, at(*CHUTE[:2]), 13, (60, 60, 60), -1, cv2.LINE_AA)
        if not self.held:
            self._piece(img, at(*self.piece[:2]), self.turn, 9)
        pts = [at(*p[:2]) for p in arm.points(self.q)]
        cv2.circle(img, at(0, 0), 20, WHITE, -1, cv2.LINE_AA)
        for a, b in zip(pts, pts[1:]):
            cv2.line(img, a, b, WHITE, 11, cv2.LINE_AA)
        for p in pts[:3]:
            cv2.circle(img, p, 7, TEAL, -1, cv2.LINE_AA)
        if self.held:
            self._piece(img, pts[3], self.turn, 9)
        self._fingers(img, pts[3], math.radians(self.q["shoulder_pan"]), 0.12)
        return img

    def _wrist(self, w=320, h=240):
        img = np.full((h, w, 3), COUNTER, np.uint8)
        tip = arm.tip(self.q)
        pan = math.radians(-self.q["shoulder_pan"])
        zoom = 1.9 / (1 + max(tip[2], 0) / 120)

        def at(x, y):
            dx, dy = x - tip[0], y - tip[1]
            ahead = dx * math.cos(pan) + dy * math.sin(pan)
            side = -dx * math.sin(pan) + dy * math.cos(pan)
            return int(round(w / 2 - side * zoom)), int(round(h * 0.6 - ahead * zoom))

        board = [at(150, 250), at(300, 250), at(300, -70), at(150, -70)]
        cv2.fillPoly(img, [np.array(board)], BOARD, cv2.LINE_AA)
        for r, c in ((40, WHITE), (27, (60, 60, 60))):
            cv2.circle(img, at(*CHUTE[:2]), max(int(r * zoom), 1), c, -1, cv2.LINE_AA)
        self._piece(img, at(*self.piece[:2]), self.turn - self.q["shoulder_pan"], 19 * (1.9 if self.held else zoom))
        self._fingers(img, (w // 2, int(h * 0.6)), 0.0, 0.5)
        return img

    def _piece(self, img, at, turn, size):
        cv2.ellipse(img, at, (max(int(size * 1.5), 2), max(int(size * 0.8), 1)), turn, 0, 360, ORANGE, -1, cv2.LINE_AA)

    def _fingers(self, img, at, pan, size):
        gap = (18 + self.q["gripper"] * 0.9) * size
        for side in (-1, 1):
            x = at[0] + side * gap * math.cos(pan)
            y = at[1] + side * gap * math.sin(pan)
            cv2.circle(img, (int(x), int(y)), max(int(13 * size), 3), (20, 60, 200), -1, cv2.LINE_AA)

    def cameras(self):
        return {"top": SimCamera(self._top), "wrist": SimCamera(self._wrist)}


class SimCamera:
    # Small pictures, so that you can train on an ordinary laptop
    width, height, fps = 160, 120, 30
    use_rgb = True
    is_connected = True

    def __init__(self, draw):
        self.draw = draw

    def connect(self, warmup=True):
        pass

    def disconnect(self):
        pass

    def read_latest(self, *args, **kwargs):
        small = cv2.resize(self.draw(), (self.width, self.height), interpolation=cv2.INTER_AREA)
        return cv2.cvtColor(small, cv2.COLOR_BGR2RGB)


class SimBus:
    """As much of LeRobot's motor bus as the arm uses."""

    is_calibrated = True

    def __init__(self, world, motors):
        self.world = world
        self.motors = motors
        self.is_connected = False
        self.written = {}

    def connect(self, *args, **kwargs):
        self.is_connected = True

    def disconnect(self, *args, **kwargs):
        self.is_connected = False
        print(f"Practice: {self.world.fed} pieces fed, {self.world.missed} dropped beside the chute.")

    @contextmanager
    def torque_disabled(self, *args, **kwargs):
        yield

    def configure_motors(self, *args, **kwargs):
        pass

    def set_operating_mode(self, *args, **kwargs):
        pass

    def write(self, name, motor, value, **kwargs):
        self.written[name, motor] = value

    def sync_read(self, name, *args, **kwargs):
        self.world.step()
        if name == "Present_Position":
            return arm.to_lerobot(self.world.q)
        if name == "Present_Load":
            return {j: v * 10 for j, v in self.world.load.items()}
        if name == "Present_Temperature":
            return dict(self.world.temp)
        raise KeyError(name)

    def sync_write(self, name, values, **kwargs):
        if name != "Goal_Position":
            raise KeyError(name)
        self.world.step()
        self.world.goal.update(arm.from_lerobot(values))
