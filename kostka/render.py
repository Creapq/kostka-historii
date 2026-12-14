"""Lokalnie wszystko naraz: plan (lektor) -> Blender -> napisy i montaż."""
import argparse
from pathlib import Path

from . import plan as plan_mod, compose


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("story"); ap.add_argument("--out", default=None)
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    out = a.out or str(Path("out") / Path(a.story).parent.name)
    p = plan_mod.make_plan(a.story, out)
    from . import blender_render
    blender_render.render_plan(str(p), (0, 1), a.preview)
    compose.compose(str(p))
