"""A chore is one text file: what the arm does, what you do, and its limits."""

import tomllib
from dataclasses import dataclass
from pathlib import Path

from .arm import POINTS

HERE = Path(__file__).parent / "chores"
KINDS = {
    "food": "green tools only",
    "chemical": "red tools only, and never for food",
    "dry": "red tools only, and never for food",
}


@dataclass
class Chore:
    name: str
    title: str
    task: str  # the sentence that the model learns
    kind: str
    tool: str
    why: str
    you: list
    arm: list
    vary: list
    before: list
    after: list
    done: str
    box: list  # x, y and z that the working point may reach, in mm
    point: str = "fingers"  # which working point the box is for
    carry: float = 100.0  # grams of tool and load in the hand, at most
    keep_out: list | None = None  # a second box, which the working point must stay out of
    below: bool = False  # may work below the surface that the arm stands on
    speed: float = 40.0  # degrees a second
    push: float = 25.0  # stop if a joint pushes this much, in percent of full strength
    minutes: float = 10.0
    episodes: int = 50
    episode_s: int = 30
    reset_s: int = 15
    phone: bool = False  # needs a phone to stop it from another room
    source: str = ""  # what to pass to load() to get this again

    def __post_init__(self):
        wrong = []
        if self.kind not in KINDS:
            wrong.append(f"kind must be one of {', '.join(KINDS)}")
        if len(self.box) != 3 or any(len(b) != 2 or b[0] >= b[1] for b in self.box):
            wrong.append("box needs [low, high] for x, y and z")
        elif self.box[2][0] < -15 and not self.below:
            wrong.append("box goes below the counter. If that's right, add below = true")
        if self.keep_out and (len(self.keep_out) != 3 or any(len(b) != 2 or b[0] >= b[1] for b in self.keep_out)):
            wrong.append("keep_out needs [low, high] for x, y and z")
        if self.point not in POINTS:
            wrong.append(f"point must be one of {', '.join(POINTS)}")
        if not 0 <= self.carry <= 250:
            wrong.append("carry must be 250 grams or less")
        if not 5 <= self.speed <= 45:
            wrong.append("speed must be 5 to 45 degrees a second")
        if not 5 <= self.push <= 40:
            wrong.append("push must be 5 to 40 percent")
        if not 0 < self.minutes <= 30:
            wrong.append("minutes must be 30 or less")
        if self.kind == "chemical" and not self.phone:
            wrong.append("a chemical chore needs phone = true, so that you can leave the room")
        if wrong:
            raise ValueError(f"{self.name}: " + "; ".join(wrong))


def load(name):
    """Read a chore by its name, or by the path of your own file."""
    path = Path(name)
    if path.suffix != ".toml":
        path = HERE / f"{name}.toml"
    if not path.exists():
        raise ValueError(f"There is no chore called {name}. Try: {', '.join(names())}")
    try:
        return Chore(name=path.stem, source=str(name), **tomllib.loads(path.read_text(encoding="utf-8")))
    except (TypeError, tomllib.TOMLDecodeError) as e:
        raise ValueError(f"{path.name}: {e}") from None


def names():
    return sorted(p.stem for p in HERE.glob("*.toml"))
