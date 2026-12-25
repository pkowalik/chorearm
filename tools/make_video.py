"""Make the demo video from the practice arm.

    pip install ./software cairocffi     (ffmpeg must be installed too)
    python tools/make_video.py docs/simulation.mp4
"""

import dataclasses
import math
import random
import subprocess
import sys

import cairocffi as cairo
import cv2
import numpy as np

from lerobot_robot_chorearm import arm, practice
from lerobot_robot_chorearm.chore import load
from lerobot_robot_chorearm.plan import run

W, H, FPS = 1280, 720, 30
INK, GRAY, PAPER = (0.11, 0.17, 0.17), (0.35, 0.42, 0.42), (0.95, 0.94, 0.91)
WHITE, TEAL, ORANGE, RED = (0.99, 0.98, 0.96), (0.12, 0.50, 0.52), (0.95, 0.47, 0.13), (0.77, 0.16, 0.14)
TURN, TILT, ZOOM, AT = math.radians(35), math.radians(33), 1.22, (330, 540)


def flat(p):
    """Where a point in the room lands on the picture."""
    x, y, z = p
    a = x * math.cos(TURN) - y * math.sin(TURN)
    b = x * math.sin(TURN) + y * math.cos(TURN)
    return AT[0] + a * ZOOM, AT[1] - (b * math.sin(TILT) + z * math.cos(TILT)) * ZOOM


def main(out):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)

    def text(x, y, s, size, color=INK, bold=False):
        c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(size)
        c.set_source_rgb(*color)
        c.move_to(x, y)
        c.show_text(s)

    def shape(points, color, alpha=1.0, edge=None):
        for i, p in enumerate(points):
            (c.line_to if i else c.move_to)(*flat(p))
        c.close_path()
        c.set_source_rgba(*color, alpha)
        c.fill_preserve() if edge else c.fill()
        if edge:
            c.set_source_rgb(*edge)
            c.set_line_width(2)
            c.stroke()

    def ring(x, y, z, r, color):
        shape([(x + r * math.cos(a / 20 * math.pi), y + r * math.sin(a / 20 * math.pi), z) for a in range(40)], color)

    def limb(a, b, wide, color):
        c.move_to(*flat(a))
        c.line_to(*flat(b))
        c.set_line_width(wide * ZOOM)
        c.set_source_rgb(*color)
        c.stroke()

    def dot(p, r, color):
        c.arc(*flat(p), r * ZOOM, 0, 2 * math.pi)
        c.set_source_rgb(*color)
        c.fill()

    def picture(img, x, y, label):
        img = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
        img = np.ascontiguousarray(img)
        s = cairo.ImageSurface.create_for_data(img.data.cast("B"), cairo.FORMAT_RGB24, img.shape[1], img.shape[0], img.shape[1] * 4)
        c.set_source_surface(s, x, y)
        c.paint()
        text(x, y - 10, label, 17, GRAY)

    def room(world):
        x0, x1, y0, y1 = -90, 370, -330, 330
        shape([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], (0.80, 0.83, 0.81))
        shape([(150, -70, 1), (300, -70, 1), (300, 250, 1), (150, 250, 1)], (0.94, 0.88, 0.77), edge=(0.85, 0.77, 0.62))

    def chute(world):
        x, y, z = practice.CHUTE
        for i in range(0, int(z) + 1, 2):
            ring(x, y, i, 34 - i * 0.06, (0.80, 0.86, 0.88) if i % 4 else (0.77, 0.84, 0.86))
        ring(x, y, z, 29, (0.28, 0.32, 0.34))

    def piece(world):
        x, y, z = world.piece
        t = math.radians(world.turn)
        limb((x - 14 * math.sin(t), y - 14 * math.cos(t), z), (x + 14 * math.sin(t), y + 14 * math.cos(t), z), 17, ORANGE)

    def body(world):
        s, e, w, tip = arm.points(world.q)
        for i in range(0, int(s[2]) - 16, 2):
            ring(0, 0, i, 52 - i * 0.15, (0.93, 0.92, 0.89))
        dot(s, 25, TEAL)
        limb(s, e, 40, (0.86, 0.85, 0.82))
        limb(s, e, 35, WHITE)
        dot(e, 22, TEAL)
        limb(e, w, 34, (0.86, 0.85, 0.82))
        limb(e, w, 29, WHITE)
        dot(w, 18, TEAL)
        palm = [w[i] + (tip[i] - w[i]) * 0.55 for i in range(3)]
        limb(w, palm, 30, WHITE)
        pan = math.radians(-world.q["shoulder_pan"])
        gap = 9 + world.q["gripper"] * 0.2
        for side in (-1, 1):
            d = (-math.sin(pan) * gap * side, math.cos(pan) * gap * side)
            limb((palm[0] + d[0], palm[1] + d[1], palm[2]), (tip[0] + d[0], tip[1] + d[1], tip[2] + 4), 8, ORANGE)

    def fence(box, color):
        (x0, x1), (y0, y1), (z0, z1) = box
        c.set_line_width(2)
        c.set_dash([7, 6])
        c.set_source_rgb(*color)
        for z in (z0, z1):
            for i, p in enumerate([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z)]):
                (c.line_to if i else c.move_to)(*flat(p))
            c.stroke()
        for x in (x0, x1):
            for y in (y0, y1):
                c.move_to(*flat((x, y, z0)))
                c.line_to(*flat((x, y, z1)))
                c.stroke()
        c.set_dash([])

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    film = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    def frame(title, line, world=None, guard=None, want=None, box=None, note=""):
        c.set_source_rgb(*PAPER)
        c.paint()
        text(48, 70, title, 38, bold=True)
        text(48, 106, line, 21, GRAY)
        if world:
            room(world)
            if box:
                fence(box, TEAL)
            on_left = world.piece[1] > -80
            chute(world) if on_left else None
            if not world.held:
                piece(world)
            body(world)
            if world.held:
                piece(world)
            if want is not None:
                p = arm.tip(want)
                c.set_line_width(3)
                c.set_source_rgba(*RED, 0.8)
                c.move_to(*flat(arm.tip(world.q)))
                c.line_to(*flat(p))
                c.stroke()
                dot(p, 6, RED)
            picture(world._top(), 910, 150, "Top camera")
            picture(world._wrist(), 910, 440, "Wrist camera")
            text(48, 690, note, 20, GRAY)
        raw = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)
        film.stdin.write(cv2.cvtColor(raw, cv2.COLOR_BGRA2RGB).tobytes())

    chore = load("practice")
    for _ in range(75):
        frame("ChoreArm", "A robot arm that you print, and teach your chores. This is its practice arm, in simulation.")

    run(chore, 24, 3, lambda w, g, want: frame(
        "1. You teach it", "Do the chore about 50 times with a small leader arm. It records the cameras and joints.",
        w, g, note=f"Pieces fed: {w.fed}"))

    small = dataclasses.replace(chore, box=[[80, 300], [-210, 230], [4, 190]])
    rng = random.Random(8)
    aim = dict(practice.HOME)

    def wild(t, want, world):
        if int(t * 30) % 14 == 0:
            aim.update({j: rng.uniform(*arm.LIMITS[j]) for j in arm.JOINTS})
        return dict(aim)

    run(small, 13, 6, lambda w, g, want: frame(
        "2. A guard checks every move", "Here a broken model asks for random moves, in red. The arm stays slow, and inside its box.",
        w, g, want=want, box=small.box, note="It can't tell people, pets or blades apart. You keep those away."), wild)

    film.stdin.close()
    film.wait()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "simulation.mp4")
