# MuJoCo Robotics Assignment — Task 2: Grasp Failure Detection

**Author:** Rahamotullah Manik  
**Course / Lab:** ResearchBuddy AI / MRSL Robotics Research Lab  

## 1. Project Structure
* **`task2/`**: Gripper XML model (`gripper.xml`), grasp controller (`grasp.py`), and 20-trial experiment script (`experiment.py`).
* **`results/`**: Trial metrics (`grasp_trials.csv`), trajectory logs (`height_samples.csv`), and comparison plots (`height_vs_time.png`, `success_rate_comparison.png`).
* **`MuJoCo _ grasp_test 2026-12-25 01-59-11.mp4`**: Screen recording demonstrating successful and failed grasp trials in the MuJoCo viewer.
* **`requirements.txt` & `README.md`**: Environment dependencies and project documentation.


## 2. Environment Setup & Execution
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Or Linux/macOS:
# source .venv/bin/activate

python -m pip install -r requirements.txt
cd task2
python grasp.py        # Runs unit tests and single centred grasp check
python experiment.py   # Runs 20 trials, generates CSVs and plots in ../results/
```

## 3. Experimental Results
Across 20 reproducible trials (`np.random.default_rng(42)`):
* **Overall Success Rate:** 50.0% (10 / 20 trials)
* **Near-Centre Placement (`|x|, |y| <= 0.01 m`):** 100.0% (10 / 10 trials)
* **Off-Centre Placement (`0.06 <= |x| <= 0.09 m`):** 0.0% (0 / 10 trials)

### Hold-Window Evaluation Criterion
A trial is marked successful (`True`) only if the cube's minimum centre height (`min_hold_z`) remains at least `0.05 m` above its initial resting height (`initial_z ≈ 0.025 m`, threshold `0.075 m`) throughout the entire final `0.4 s` hold phase. Evaluating the minimum over the full hold window prevents false positives from transient lifts where the cube slips out before the trial ends.

## 4. Failure Mode Analysis & Limitations
1. **Out-of-Span Off-Centre Placement (Missed Grasp / Collision):** At open position (`left_slide = 0`, `right_slide = 0`), the inner faces of the gripper pads are located at `x = ±0.05 m`. Cubes spawned at `|x| ∈ [0.06, 0.09] m` lie outside the gripper's `0.10 m` opening span. During descent, the descending pad either strikes the top surface of the cube (pushing it away with single-sided contact) or closes on empty air (`left_contact = False, right_contact = False`).
2. **Open-Loop Trajectory Limitations:** The controller executes fixed position targets without tactile force feedback or closed-loop visual re-centering, making it unable to recover from lateral placement errors exceeding the jaw opening width.

## 5. AI Assistance Disclosure
AI assistance was used for structuring Python boilerplate (`matplotlib` plotting and `pandas` CSV export), debugging Windows Command Prompt path syntax, and drafting documentation. All physics simulations and experimental metrics were executed and verified locally in MuJoCo 4.2.0.
