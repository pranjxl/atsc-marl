"""Record a side-by-side GIF from the real SUMO GUI: two controllers, same traffic, same seed.

    python scripts/record_gui_gif.py                                     # 4x4 grid, actuated vs RL
    python scripts/record_gui_gif.py --config configs/real_cologne8.yaml --scenario real \
        --a native --b rl=checkpoints/phase6/p6_cologne8.pt+shield --start 1200 --out docs/cologne.gif

On Linux without a screen:  xvfb-run -s "-screen 0 1600x1000x24" python scripts/record_gui_gif.py
Needs ffmpeg on PATH. Screenshots are taken once per simulated second inside the window.
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from atsc.config import apply_overrides, load_config  # noqa: E402
from atsc.controllers.baselines import make_controller  # noqa: E402
from atsc.env.sumo_env import SumoEnv  # noqa: E402
from atsc.evaluation import label_of, scenario_cfg, split_shield  # noqa: E402


def record(cfg, spec, scenario, seed, start, seconds, outdir: Path, size, zoom_box=None, exaggerate=2.0):
    name, shield = split_shield(spec)
    settings = outdir / "view.xml"   # enlarge vehicles so they read at GIF size
    settings.write_text(f'<viewsettings><scheme name="standard"><vehicles vehicle_exaggeration="{exaggerate}" '
                        f'vehicle_minSize="2"/></scheme></viewsettings>', encoding="utf-8")
    c = apply_overrides(cfg.copy(), ["env.gui=true", "env.gui_delay_ms=0", f"env.gui_settings={settings.as_posix()}"])
    if shield:
        c = apply_overrides(c, ["signal.shield.enabled=true"])
        if isinstance(shield, list):
            c = apply_overrides(c, [f"signal.shield.rules=[{','.join(shield)}]"])
    env = SumoEnv(c)
    ctrl = make_controller(name, c, scenario=scenario, seed=seed)
    obs, _ = env.reset(seed=seed)
    ctrl.reset(env)
    gui = env.conn.gui
    view = gui.DEFAULT_VIEW if hasattr(gui, "DEFAULT_VIEW") else "View #0"
    box = zoom_box or env.conn.simulation.getNetBoundary()
    (x0, y0), (x1, y1) = box if len(box) == 2 else ((box[0], box[1]), (box[2], box[3]))
    # tracks the box's aspect: a GUI view keeps its own, so fill the frame by matching it
    gui.setBoundary(view, x0, y0, x1, y1)
    begin = env.begin
    n = [0]

    def tick(e, t):
        rel = t - begin
        if start <= rel < start + seconds:
            gui.screenshot(view, str(outdir / f"f{n[0]:05d}.png"), size[0], size[1])
            n[0] += 1
        if rel >= start + seconds + 1:
            e.agents = []   # stop early: nothing left to film

    env.on_tick = tick
    while env.agents and env.sim_time - begin < start + seconds + 2:
        obs, *_ = env.step(ctrl.act(env, obs))
    env.close()
    return n[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/safety4x4.yaml")
    ap.add_argument("--scenario", default="peak")
    ap.add_argument("--a", default="actuated+shield")
    ap.add_argument("--b", default="rl=checkpoints/phase5/s_shield_lag.pt+shield")
    ap.add_argument("--seed", type=int, default=1000)
    ap.add_argument("--start", type=int, default=1500, help="seconds after the episode begins")
    ap.add_argument("--seconds", type=int, default=150)
    ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--size", type=int, nargs=2, default=[640, 520])
    ap.add_argument("--out", default="docs/replay_grid4x4.gif")
    ap.add_argument("--box", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"),
                    default=[140, 140, 610, 610], help="area to film (default: the 4 central junctions of the grid)")
    ap.add_argument("--exaggerate", type=float, default=2.0, help="draw vehicles this many times larger")
    ap.add_argument("--label-a", default=None)
    ap.add_argument("--label-b", default=None)
    args = ap.parse_args()
    cfg = scenario_cfg(load_config(ROOT / args.config), args.scenario)
    tmp = Path(tempfile.mkdtemp())
    clips = []
    for key, spec in (("a", args.a), ("b", args.b)):
        d = tmp / key
        d.mkdir()
        k = record(cfg, spec, args.scenario, args.seed, args.start, args.seconds, d, args.size,
                   zoom_box=args.box, exaggerate=args.exaggerate)
        print(f"{label_of(spec)}: {k} frames")
        clips.append(d)
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    la = (args.label_a or label_of(args.a)).replace(":", " ").replace("'", "")
    lb = (args.label_b or label_of(args.b)).replace(":", " ").replace("'", "")
    font = next((f for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                             "C:/Windows/Fonts/arialbd.ttf", "/System/Library/Fonts/Helvetica.ttc"]
                 if Path(f).exists()), None)
    label = (lambda s: f",drawtext=fontfile='{font}':text='{s}':x=12:y=12:fontsize=22:fontcolor=white:"
             f"box=1:boxcolor=black@0.6:boxborderw=8") if font else (lambda s: "")
    filt = (f"[0:v]scale={args.size[0]}:-2{label(la)}[a];[1:v]scale={args.size[0]}:-2{label(lb)}[b];"
            f"[a][b]hstack=inputs=2,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error",
                    "-framerate", str(args.fps), "-i", str(clips[0] / "f%05d.png"),
                    "-framerate", str(args.fps), "-i", str(clips[1] / "f%05d.png"),
                    "-filter_complex", filt, "-loop", "0", str(out)], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"-> {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
