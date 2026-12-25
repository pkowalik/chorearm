"""How the practice teacher moves: it knows where the piece and the chute are."""

from . import arm, practice


class Plan:
    def __init__(self, world):
        self.world = world
        self.step = "over"
        self.wait = None

    def goal(self):
        w = self.world
        x, y, z = w.piece
        cx, cy, cz = practice.CHUTE
        shut, wide = 25.0, 80.0
        if self.step in ("over", "down", "grab") and w.held:
            self.step = "lift"
        spots = {
            "over": (x, y, 75, wide, "down"),
            "down": (x, y, 12, wide, "grab"),
            "grab": (x, y, 12, shut, "over"),
            "lift": (x, y, 115, shut, "carry"),
            "carry": (cx, cy, 115, shut, "drop"),
            "drop": (cx, cy, 100, wide, "over"),
        }
        if self.step == "lift":
            tx, ty = arm.tip(w.q)[:2]
            spots["lift"] = (tx, ty, 115, shut, "carry")
        tx, ty, tz, grip, after = spots[self.step]
        # Lean the hand outward where it can't point straight down
        tries = (arm.reach(tx, ty, tz, down) for down in range(90, 29, -5))
        q = next(filter(None, tries), None) or dict(practice.HOME)
        q["gripper"] = grip
        off = max(abs(w.q[j] - q[j]) for j in arm.JOINTS if j != "gripper")
        if off < 2.0:
            now = w.clock()
            self.wait = now if self.wait is None else self.wait
            pause = 0.6 if self.step in ("grab", "drop") else 0.1
            if now - self.wait > pause:
                self.step, self.wait = after, None
        else:
            self.wait = None
        return q


def run(chore, seconds, seed=0, watch=None, spoil=None):
    """Run the practice arm on a fast clock. Returns the world and the guard."""
    from .guard import Guard

    t = [0.0]
    world = practice.World(seed, clock=lambda: t[0])
    guard = Guard(chore, clock=lambda: t[0])
    plan = Plan(world)
    while t[0] < seconds:
        t[0] += 1 / 30
        world.step()
        want = plan.goal()
        if spoil:
            want = spoil(t[0], want, world)
        guard.watch(world.q, world.load, world.temp)
        world.goal = guard.check(want, world.q)
        if watch:
            watch(world, guard, want)
    return world, guard


