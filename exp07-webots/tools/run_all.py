"""All Experiment 7 runs: repeats, Exercise 1 (speed vs safety) and Exercise 4 (time step)."""
import csv, json, math, os, re, statistics as st, subprocess, sys
from collections import defaultdict
import run_experiment as rx

ROOT = rx.ROOT
RUNS = os.path.join(ROOT, 'analysis', 'runs')


def metrics(path, world):
    half, cell = {'swarm': (0.8, 0.1), 'pioneer': (4.0, 0.5)}[world]
    tracks = defaultdict(list)
    for r in csv.DictReader(open(path)):
        tracks[r['robot']].append((float(r['t']), float(r['x']), float(r['y'])))
    n = int(round(2 * half / cell)); seen = set(); lengths = []; speeds = []; stuck = []
    for p in tracks.values():
        L = s = 0
        for (t0, x0, y0), (t1, x1, y1) in zip(p, p[1:]):
            d = math.hypot(x1 - x0, y1 - y0); L += d; s += d / max(t1 - t0, 1e-9) < 0.01
        lengths.append(L); speeds.append(L / (p[-1][0] - p[0][0])); stuck.append(100 * s / (len(p) - 1))
        seen |= {(min(n-1, int((x+half)/cell)), min(n-1, int((y+half)/cell))) for _, x, y in p}
    return dict(path=st.mean(lengths), speed=st.mean(speeds), stuck_mean=st.mean(stuck),
                stuck_worst=max(stuck), coverage=100 * len(seen) / n**2)


def run(world, seconds, params, label, timestep=None):
    done = os.path.join(RUNS, label + '.csv')
    if os.path.exists(done):                       # resume: keep runs that finished
        last = open(done).read().split()[-1]
        if float(last.split(',')[0]) >= seconds - 1:
            m = metrics(done, world)
            print(label, '(already done)', {k: round(v, 3) for k, v in m.items()}, flush=True)
            return m
    wfile, ctrl = {'swarm': ('swarm_arena.wbt', 'epuck_braitenberg'),
                   'pioneer': ('pioneer_lidar.wbt', 'pioneer_lidar_nav')}[world]
    out = os.path.join(RUNS, label + '.csv').replace('\\', '/')
    src = open(os.path.join(ROOT, 'worlds', wfile)).read()
    if timestep:
        src, k = re.subn(r'basicTimeStep 32', f'basicTimeStep {timestep}', src)
        assert k == 1
    args = ' '.join(f'"--{s}"' for s in params)
    src = src.replace(f'controller "{ctrl}"', f'controller "{ctrl}" controllerArgs [ {args} ]')
    log = f'"--seconds={seconds}" "--out={out}" "--quit=1"'
    src = re.sub(r'controller "trajectory_logger"(\s*controllerArgs \[[^\]]*\])?',
                 lambda m: f'controller "trajectory_logger" controllerArgs [ {log} ]', src)
    tmp = os.path.join(ROOT, 'worlds', '_experiment_run.wbt')
    open(tmp, 'w').write(src)
    if os.path.exists(out):
        os.remove(out)
    try:
        subprocess.run([rx.find_webots(), '--mode=fast', '--no-rendering', '--batch', '--minimize',
                        '--stdout', '--stderr', tmp], capture_output=True, timeout=600)
    finally:
        os.remove(tmp)
    m = metrics(out, world)
    print(label, {k: round(v, 3) for k, v in m.items()}, flush=True)
    return m


if __name__ == '__main__':
    res = {}
    for i in (1, 2, 3):
        res[f'swarm|default|{i}'] = run('swarm', 120, [], f'my_swarm_default_r{i}')
        for c in (0.2, 0.4, 0.6, 0.8, 1.0):
            res[f'swarm|cruise={c}|{i}'] = run('swarm', 120, [f'cruise={c}'], f'my_swarm_cruise{c}_r{i}')
        for ts in (8, 64):
            res[f'swarm|timestep={ts}|{i}'] = run('swarm', 120, [], f'my_swarm_ts{ts}_r{i}', timestep=ts)
    for name, p in (('default', []), ('bubble=0.15', ['bubble=0.15']), ('bubble=0.7', ['bubble=0.7']),
                    ('k_turn=0.7', ['k_turn=0.7'])):
        for i in (1, 2, 3):
            res[f'pioneer|{name}|{i}'] = run('pioneer', 180, p, f'my_pioneer_{name.replace("=", "")}_r{i}')
    json.dump(res, open(os.path.join(RUNS, 'my_results.json'), 'w'), indent=1)
    print('ALL DONE')
