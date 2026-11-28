"""Exercises E2 (fewer demonstrations) and E5 (move the kuka_mini base closer).

    python exercises/exercises.py          # run from the project folder
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))

import _common  # noqa: E402,F401
import matplotlib.pyplot as plt  # noqa: E402

import xembody.world as world_mod  # noqa: E402
from xembody import DEFAULT_ROBOTS, BCPolicy, World, collect_demos, expert_action  # noqa: E402
from xembody.rollout import evaluate, summarise, write_csv  # noqa: E402

# reuse the task grid and reach test from Experiment 1
spec = importlib.util.spec_from_file_location("part1", os.path.join(ROOT, "experiments", "01_explore_embodiments.py"))
part1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(part1)

# ---------------- E5: move the robot base towards the task ----------------
OriginalRobot = world_mod.Robot


def moved_robot(offset):
    class MovedRobot(OriginalRobot):
        def __init__(self, name, client, base_pos=(0, 0, 0)):
            super().__init__(name, client, base_pos=np.array(base_pos) + [offset, 0, 0])
            self.base_pos = np.array(base_pos, dtype=float)   # positions stay in the task frame
            self.reset()
    return MovedRobot


print("E5: kuka_mini base moved along x (Part 3 expert, 20 layouts)")
e5 = []
for off in (0.0, 0.05, 0.10, 0.15):
    world_mod.Robot = moved_robot(off)
    s = summarise(evaluate("kuka_mini", lambda o, q: expert_action(o), [3000 + i for i in range(20)]))
    w = World("kuka_mini")
    cover = np.mean([part1.ik_reachable(w.stations[0].robot, t) for t in part1.task_grid()])
    w.close()
    e5.append(dict(base_x_m=off, task_coverage=float(cover), **s))
    print(f"  base x = {off:.2f} m | coverage {cover:.0%} | success {s['success_rate']:.0%} "
          f"| median error {s['median_error_cm']:.2f} cm")
world_mod.Robot = OriginalRobot
write_csv(os.path.join(HERE, "E5_base_position.csv"), e5,
          ["base_x_m", "task_coverage", "success_rate", "median_error_cm", "mean_steps", "n"])

# ---------------- E2: fewer demonstrations ----------------
print("E2: number of KUKA demonstrations (20 test layouts per robot)")
e2 = []
for demos in (10, 20, 40, 60):
    data = collect_demos(["kuka_iiwa"], demos, log=lambda *_: None)
    for mode in ("agnostic", "proprio"):
        pol = BCPolicy(mode).fit(*data[mode])
        for robot in DEFAULT_ROBOTS:
            s = summarise(evaluate(robot, pol.act, [4000 + i for i in range(20)]))
            e2.append(dict(demos=demos, obs=mode, robot=robot, **s))
            print(f"  demos {demos:2d} | {mode:8s} | {robot:13s} success {s['success_rate']:.0%}", flush=True)
write_csv(os.path.join(HERE, "E2_fewer_demos.csv"), e2,
          ["demos", "obs", "robot", "success_rate", "median_error_cm", "mean_steps", "n"])

# ---------------- one figure for both exercises ----------------
fig, axes = plt.subplots(1, 3, figsize=(13, 4))
for ax, mode in zip(axes, ("agnostic", "proprio")):
    for robot in DEFAULT_ROBOTS:
        rows = [r for r in e2 if r["obs"] == mode and r["robot"] == robot]
        ax.plot([r["demos"] for r in rows], [100 * r["success_rate"] for r in rows], "o-",
                label=robot, color=_common.ROBOT_COLORS[robot])
    ax.set(title=f"E2: BC-{mode}", xlabel="KUKA demonstrations (count)", ylabel="success rate (%)", ylim=(-5, 108))
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
x = [r["base_x_m"] for r in e5]
axes[2].plot(x, [100 * r["task_coverage"] for r in e5], "s--", label="task coverage", color="gray")
axes[2].plot(x, [100 * r["success_rate"] for r in e5], "o-", label="expert success", color="#b04fa0")
axes[2].set(title="E5: moving the kuka_mini base", xlabel="base position along x (m)", ylabel="percent (%)", ylim=(-5, 108))
axes[2].grid(alpha=0.3)
axes[2].legend(fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "exercises.png"), dpi=140)
print("saved exercises/exercises.png and CSV files")
