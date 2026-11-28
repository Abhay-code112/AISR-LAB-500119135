"""Experiment 7 figures, made from the CSV files in ../runs."""
import csv, json, os, re, statistics as st
from collections import defaultdict
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS, FIGS = os.path.join(HERE, '..', 'runs'), os.path.join(HERE, '..', 'figs')
res = json.load(open(os.path.join(RUNS, 'my_results.json')))

def paths(name):
    p = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(RUNS, name + '.csv'))):
        p[r['robot']].append((float(r['x']), float(r['y'])))
    return {k: np.array(v) for k, v in sorted(p.items())}

def trajectory(name, half, cell, title, out):
    data = paths(name)
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 5))
    for robot, p in data.items():
        line, = a.plot(p[:, 0], p[:, 1], lw=1, label=robot)
        a.plot(*p[0], 'o', ms=5, color=line.get_color())
    a.set(xlim=(-half, half), ylim=(-half, half), aspect='equal', title=title + ' (dot = start)',
          xlabel='x position (m)', ylabel='y position (m)')
    a.legend(fontsize=8, loc='upper right')
    q = np.vstack(list(data.values())); n = int(round(2 * half / cell))
    h, _, _ = np.histogram2d(q[:, 0], q[:, 1], bins=n, range=[[-half, half]] * 2)
    b.imshow(h.T > 0, origin='lower', extent=(-half, half, -half, half), cmap='Greens')
    b.set(title=f'Cells visited: {(h > 0).mean():.0%} of {cell*100:.0f} cm grid',
          xlabel='x position (m)', ylabel='y position (m)')
    fig.tight_layout(); fig.savefig(os.path.join(FIGS, out), dpi=150); plt.close(fig)

trajectory('my_swarm_default_r1', 0.8, 0.1, 'e-puck swarm, default', 'swarm_trajectories.png')
trajectory('my_pioneer_default_r1', 4.0, 0.5, 'Pioneer 3-DX, default', 'pioneer_default.png')
trajectory('my_pioneer_bubble0.15_r1', 4.0, 0.5, 'Pioneer, bubble = 0.15 m', 'pioneer_bubble015.png')

speeds = [0.2, 0.4, 0.6, 0.8, 1.0]
def stat(c, key):
    v = [res[f'swarm|cruise={c}|{i}'][key] for i in (1, 2, 3)]
    return st.mean(v), st.pstdev(v)
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4))
for ax, key, label, col in ((a, 'coverage', 'coverage (%)', 'seagreen'), (b, 'stuck_worst', 'worst-robot stuck time (%)', 'firebrick')):
    m, s = zip(*(stat(c, key) for c in speeds))
    ax.errorbar(speeds, m, yerr=s, marker='o', capsize=4, color=col, label='mean of 3 runs')
    ax.set(xlabel='cruise (fraction of max speed)', ylabel=label); ax.grid(alpha=0.3); ax.legend()
fig.suptitle('Exercise 1: speed against safety, 120 s runs')
fig.tight_layout(); fig.savefig(os.path.join(FIGS, 'exercise1_speed_safety.png'), dpi=150)
for k in ['default', 'cruise=0.2', 'cruise=0.4', 'cruise=0.6', 'cruise=0.8', 'cruise=1.0', 'timestep=8', 'timestep=64']:
    print(k, {m: round(v, 3) for m, v in res[f'swarm|{k}|1'].items()})
