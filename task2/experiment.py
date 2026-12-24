import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from grasp import grasp_success, model, run_trial

# 1. Verify evaluator tests before running experiment
assert grasp_success(0.025, [0.08, 0.09, 0.085])
assert not grasp_success(0.025, [0.09, 0.04, 0.025])
assert not grasp_success(0.025, [])

# 2. Run 20 reproducible trials
rng = np.random.default_rng(42)
rows = []
traces = {}

for i in range(20):
    if i < 10:  # near centre
        x, y = rng.uniform(-0.01, 0.01, 2)
        condition = "near_centre"
    else:       # intentionally off-centre
        x = rng.choice([-1, 1]) * rng.uniform(0.06, 0.09)
        y = rng.uniform(-0.01, 0.01)
        condition = "off_centre"

    row, trace = run_trial(float(x), float(y), return_trace=True)
    ordered_row = {
        "trial": i + 1,
        "condition": condition,
        **row,
    }
    rows.append(ordered_row)
    traces[i + 1] = trace

df = pd.DataFrame(rows)
df.to_csv("../results/grasp_trials.csv", index=False)

overall_rate = 100.0 * df["success"].mean()
near_rate = 100.0 * df[df["condition"] == "near_centre"]["success"].mean()
off_rate = 100.0 * df[df["condition"] == "off_centre"]["success"].mean()

print(f"Overall Success Rate (%): {overall_rate:.1f}")
print(f"Near-Centre Success Rate (%): {near_rate:.1f}")
print(f"Off-Centre Success Rate (%): {off_rate:.1f}")

# 3. Plot 1: Height vs. Time for one success and one failure
success_trials = df[df["success"]]["trial"].tolist()
failure_trials = df[~df["success"]]["trial"].tolist()

s_id = success_trials[0] if success_trials else 1
f_id = failure_trials[0] if failure_trials else 11

dt = model.opt.timestep
t_s = np.arange(len(traces[s_id])) * dt
t_f = np.arange(len(traces[f_id])) * dt

# Save raw height traces to CSV as requested
trace_df = pd.DataFrame({
    "time_s": t_s,
    f"trial_{s_id}_success_z": traces[s_id],
    f"trial_{f_id}_failure_z": traces[f_id],
})
trace_df.to_csv("../results/height_samples.csv", index=False)

plt.figure(figsize=(8, 4.5))
plt.plot(t_s, traces[s_id], label=f"Success (Trial {s_id})", linewidth=2, color="#1f77b4")
plt.plot(t_f, traces[f_id], label=f"Failure (Trial {f_id})", linewidth=2, linestyle="--", color="#d62728")
plt.axhline(0.025 + 0.05, color="#2ca02c", linestyle=":", linewidth=1.8, label="Lift Threshold (0.075 m)")
plt.axvspan(2.7, 3.1, color="gray", alpha=0.15, label="0.4s Hold Window")
plt.title("Cube Vertical Trajectory: Successful vs. Failed Grasp")
plt.xlabel("Time (s)")
plt.ylabel("Cube Centre Height z (m)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("../results/height_vs_time.png", dpi=200)
plt.close()

# 4. Plot 2: Success rate (%) for near-centre vs. off-centre trials
plt.figure(figsize=(6, 4.5))
categories = ["Near-Centre\n(|x|, |y| <= 0.01 m)", "Off-Centre\n(0.06 <= |x| <= 0.09 m)"]
rates = [near_rate, off_rate]
bars = plt.bar(categories, rates, color=["#2b5c8f", "#c0392b"], width=0.5)
plt.ylim(0, 110)
plt.ylabel("Success Rate (%)")
plt.title("Grasp Success Rate by Initial Cube Placement")
for bar, rate in zip(bars, rates):
    plt.text(bar.get_x() + bar.get_width() / 2, rate + 2.5, f"{rate:.1f}%", ha="center", fontweight="bold")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig("../results/success_rate_comparison.png", dpi=200)
plt.close()
print("Saved CSVs and plots to ../results/")
