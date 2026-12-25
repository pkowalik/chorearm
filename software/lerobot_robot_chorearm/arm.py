"""Where the arm's parts are, in mm and degrees.

x points forward from the base, y to the arm's left, z up from the counter.
At zero the upper arm points up, and the forearm and hand point forward, as in
LeRobot's calibration drawing. Positive turns right, leans forward, folds down
or bends the hand down.
"""

import math

JOINTS = ("shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper")

SHOULDER_Z = 104.0
LINK = math.hypot(126.0, 28.0)  # both links, from joint to joint
BEND = math.degrees(math.atan2(28.0, 126.0))  # each link's joints sit to one side
FINGERS = 174.0  # wrist joint to the finger tips
BLOCK = 134.0  # wrist joint to the middle of a tool's grip block

# The working point of each tool: how far ahead of the wrist, and how far above
# the hand's middle line
POINTS = {
    "fingers": (FINGERS, 0.0),
    "button poker": (BLOCK + 128.5, 0.0),
    "food pusher": (BLOCK + 117.5, -58.2),
    "scrub pad": (BLOCK + 110.7, -17.1),
    "round brush": (BLOCK + 287.0, 0.0),
    "litter scoop": (BLOCK + 188.0, -17.4),
}

# How far each joint may turn, 2 degrees short of its stops. The gripper runs
# from 0 (closed) to 100 (open).
LIMITS = {
    "shoulder_pan": (-108.0, 108.0),
    "shoulder_lift": (-98.0, 88.0),
    "elbow_flex": (-93.0, 53.0),
    "wrist_flex": (-93.0, 93.0),
    "wrist_roll": (-158.0, 158.0),
    "gripper": (0.0, 100.0),
}

# LeRobot calls the middle of each joint's travel zero. This arm bends further
# one way than the other, but the leader arm doesn't. So add these to LeRobot's
# numbers, or the two arms would point different ways.
MIDDLE = {j: (lo + hi) / 2 for j, (lo, hi) in LIMITS.items()}
MIDDLE["wrist_roll"] = MIDDLE["gripper"] = 0.0

# About how heavy each piece is (kg), and how far along it that weight sits (mm)
UPPER_KG, UPPER_AT = 0.28, 75.0
FORE_KG, FORE_AT = 0.20, 75.0
HAND_KG, HAND_AT = 0.35, 90.0
STALL = 2.94  # newton metres that a servo can hold for a moment


def from_lerobot(q, flip=()):
    """LeRobot's angles in this file's angles. `flip` lists the joints whose
    motor counts the other way."""
    out = {}
    for j, v in q.items():
        if j in flip:
            v = 100 - v if j == "gripper" else -v
        out[j] = v + MIDDLE[j]
    return out


def to_lerobot(q, flip=()):
    out = {}
    for j, v in q.items():
        v -= MIDDLE[j]
        if j in flip:
            v = 100 - v if j == "gripper" else -v
        out[j] = v
    return out


def side(q, point="fingers"):
    """Elbow, wrist and tool as (distance forward, height), before the base turns."""
    a = math.radians(q["shoulder_lift"] + BEND)
    b = math.radians(q["shoulder_lift"] + 90 + q["elbow_flex"] - BEND)
    c = math.radians(q["shoulder_lift"] + 90 + q["elbow_flex"] + q["wrist_flex"])
    er, ez = LINK * math.sin(a), SHOULDER_Z + LINK * math.cos(a)
    wr, wz = er + LINK * math.sin(b), ez + LINK * math.cos(b)
    ahead, up = POINTS[point]
    tr = wr + ahead * math.sin(c) - up * math.cos(c)
    tz = wz + ahead * math.cos(c) + up * math.sin(c)
    return (er, ez), (wr, wz), (tr, tz)


def points(q, point="fingers"):
    """Shoulder, elbow, wrist and tool in the room."""
    pan = math.radians(q["shoulder_pan"])
    return [(r * math.cos(pan), -r * math.sin(pan), z) for r, z in ((0.0, SHOULDER_Z), *side(q, point))]


def tip(q, point="fingers"):
    return points(q, point)[-1]


def reach(x, y, z, down=90.0, point="fingers"):
    """Joint angles that put the tool at x, y, z with the hand `down` degrees
    below level. Returns None if the arm can't get there."""
    ahead, up = POINTS[point]
    d = math.radians(down)
    r = math.hypot(x, y) - ahead * math.cos(d) - up * math.sin(d)
    h = z - SHOULDER_Z + ahead * math.sin(d) - up * math.cos(d)
    far = math.hypot(r, h)
    if not 1 < far < 2 * LINK:
        return None
    half = math.degrees(math.acos(far / 2 / LINK))
    a = math.degrees(math.atan2(r, h)) - half
    lift = a - BEND
    elbow = a + 2 * half + BEND - lift - 90
    q = {
        "shoulder_pan": -math.degrees(math.atan2(y, x)),
        "shoulder_lift": lift,
        "elbow_flex": elbow,
        "wrist_flex": down - lift - elbow,
        "wrist_roll": 0.0,
    }
    ok = all(LIMITS[j][0] <= v <= LIMITS[j][1] for j, v in q.items())
    return q if ok else None


def weight(q, point="fingers", grams=0.0):
    """About how hard the shoulder and elbow work just to hold still, in percent
    of a servo's full strength."""
    (er, _), (wr, _), (tr, _) = side(q, point)
    hand = math.sin(math.radians(q["shoulder_lift"] + 90 + q["elbow_flex"] + q["wrist_flex"]))
    g = 9.81 / 1000

    def turn(r0):
        out = FORE_KG * (er + (wr - er) * FORE_AT / LINK - r0)
        out += HAND_KG * (wr + hand * HAND_AT - r0) + grams / 1000 * (tr - r0)
        return out

    elbow = turn(er) * g
    shoulder = (turn(0.0) + UPPER_KG * er * UPPER_AT / LINK) * g
    return {"shoulder_lift": 100 * shoulder / STALL, "elbow_flex": 100 * elbow / STALL}
