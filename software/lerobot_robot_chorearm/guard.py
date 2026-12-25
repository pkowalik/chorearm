"""The guard. Every move, from a teacher or a trained model, goes through here.

A trained model can ask for anything. The guard doesn't try to judge what it
wants: it only keeps the arm inside limits that a person wrote down.
"""

import math

from . import arm


HOLD = 62.0  # percent of a servo's strength that holding still may take


class Guard:
    def __init__(self, chore, clock, minutes=0.0):
        self.box = chore.box
        self.keep_out = chore.keep_out
        self.point = chore.point
        self.carry = chore.carry
        self.speed = chore.speed
        self.push = chore.push
        self.seconds = minutes * 60  # 0 means no limit
        self.clock = clock
        self.goal = None  # the last goal that was allowed
        self.now = None
        self.tripped = ""  # why it stopped. Only a restart clears it.
        self.started = None
        self.pushing = None

    def outside(self, q):
        """How far a pose breaks the rules. 0 is fine. It's the worst of how many
        mm the tool is outside its box, how many mm the elbow or wrist is too
        low, and how many percent too hard the arm must work to hold it."""
        _, elbow, wrist, (x, y, z) = arm.points(q, self.point)
        (x0, x1), (y0, y1), (z0, z1) = self.box
        over = max(x0 - x, x - x1, y0 - y, y - y1, z0 - z, z - z1, 0.0)
        if self.keep_out:
            (x0, x1), (y0, y1), (z0, z1) = self.keep_out
            over = max(over, min(x - x0, x1 - x, y - y0, y1 - y, z - z0, z1 - z))
        low = 30.0 - min(elbow[2], wrist[2])
        work = max(abs(v) for v in arm.weight(q, self.point, self.carry).values()) - HOLD
        return max(over, low, work, 0.0)

    def trip(self, why, present=None):
        """Stop for good, and hold still where the arm is."""
        if not self.tripped:
            self.tripped = why
            if present and all(math.isfinite(v) for v in present.values()):
                # Keep the grip as it was, so that it doesn't drop the tool
                grip = self.goal["gripper"] if self.goal else present["gripper"]
                self.goal = {**present, "gripper": grip}

    def watch(self, present, loads=None, temps=None):
        """Look for trouble. loads are in percent of a servo's full strength."""
        now = self.clock()
        if self.started is None:
            self.started = now
        if any(not math.isfinite(v) for v in present.values()):
            return self.trip("a servo gave a bad reading")
        for j, t in (temps or {}).items():
            if t >= 65:
                return self.trip(f"the {j} servo is hot ({t:.0f} °C)", present)
        # Some of the load is only the arm's own weight. The rest is pushing.
        own = arm.weight(present, self.point, self.carry)
        hard = [
            j for j, v in (loads or {}).items()
            if j != "gripper" and abs(v) - abs(own.get(j, 0.0)) >= self.push
        ]
        if not hard:
            self.pushing = None
        elif self.pushing is None:
            self.pushing = now
        elif now - self.pushing > 0.6:
            return self.trip(f"the {hard[0]} joint is pushing too hard", present)
        if self.seconds and now - self.started > self.seconds:
            self.trip("time is up", present)

    def check(self, want, present):
        """The goal to send instead of `want`."""
        now = self.clock()
        if self.goal is None:
            self.goal = dict(present)
            self.now = now
        if self.tripped:
            return dict(self.goal)
        if set(want) != set(arm.JOINTS) or any(not math.isfinite(v) for v in want.values()):
            self.trip("got a command that makes no sense", present)
            return dict(self.goal)

        # A slow computer must not turn into one big jump
        dt = min(max(now - self.now, 0.0), 0.1)
        self.now = now
        step = {}
        for j, v in want.items():
            lo, hi = arm.LIMITS[j]
            most = (150.0 if j == "gripper" else self.speed) * dt
            step[j] = min(max(min(max(v, lo), hi) - self.goal[j], -most), most)
            # Don't run ahead of a joint that is held back
            ahead = self.goal[j] + step[j] - present[j]
            if j != "gripper" and abs(ahead) > 12 and ahead * step[j] > 0:
                step[j] = 0.0

        goal = dict(self.goal)
        worst = self.outside(goal) + 1e-6
        whole = {j: goal[j] + step[j] for j in step}
        if self.outside(whole) <= worst:
            goal = whole
        else:
            # At the edge of its space, move only the joints that keep it in.
            # That lets it slide along the edge. If it starts outside, it may
            # only come back in.
            for j in step:
                moved = {**goal, j: goal[j] + step[j]}
                if self.outside(moved) <= worst:
                    goal = moved
        self.goal = goal
        return dict(goal)
