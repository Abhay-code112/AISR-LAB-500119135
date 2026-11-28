# Experiment 7 notes

Webots R2025a, Python 3.12.4, Windows 11, Intel Core i7-13620H.
Clone https://github.com/reshamrajs/webots-robotics-sim and copy the files in `tools/` into its `tools/` folder.

Commands (run from the cloned project):

    python tools/run_all.py          # every run used in the report; skips runs that already exist
    python tools/run_experiment.py swarm --seconds 120 --set cruise=0.8

`make_figs.py` reads `../runs` and writes `../figs`, so run it from this folder: `python tools/make_figs.py`.

Changes to course files: `tools/run_experiment.py` only (output path uses forward slashes, needed on Windows).
No robot controller was changed, so there is no controllers folder.
Time-step runs change `basicTimeStep` in a temporary copy of the swarm world (done inside `run_all.py`).
Repeats of a setting were identical in headless fast mode on this laptop.
`figs/webots_screenshot.png` is a capture of the Webots window running the swarm world in real time.
