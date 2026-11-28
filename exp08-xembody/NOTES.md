# Experiment 8 notes
Course project AISR-Cross-Embodiment-PyBullet. Windows 11, conda environment (conda-forge):
Python 3.11.18, PyBullet 3.25, NumPy 2.4.6, scikit-learn 1.9.1, Matplotlib 3.11.2.

    conda env create -f environment.yml
    python experiments/00_check_setup.py
    python experiments/01_explore_embodiments.py
    python experiments/02_joint_space_transfer.py --episodes 10
    python experiments/03_task_space_transfer.py --episodes 20
    python experiments/04_learn_once_deploy_many.py
    python experiments/05_multi_embodiment.py
    python exercises/exercises.py      # copy exercises.py into the project's exercises/ folder first

The course code was not changed. The result files shipped inside the zip were moved aside before running;
everything in results/ and figs/ comes from the new runs. GUI demos (06, 07) were not run.
