import time
import mujoco
import mujoco.viewer
import numpy as np

model = mujoco.MjModel.from_xml_path("gripper.xml")
data = mujoco.MjData(model)

def reset_cube(x, y):
    mujoco.mj_resetData(model, data)
    j = model.joint("cube_free").qposadr[0]
    data.qpos[j : j + 3] = [x, y, 0.025]
    mujoco.mj_forward(model, data)

def run_visual_phase(viewer, z, closure, seconds):
    start = data.ctrl.copy()
    target = np.array([z, closure, closure])
    steps = round(seconds / model.opt.timestep)
    for k in range(steps):
        if not viewer.is_running():
            return
        step_start = time.time()
        a = min(1.0, (k + 1) / max(1, steps * 0.6))
        data.ctrl[:] = start + a * (target - start)
        mujoco.mj_step(model, data)
        viewer.sync()
        # Keep playback at real-time speed
        elapsed = time.time() - step_start
        if elapsed < model.opt.timestep:
            time.sleep(model.opt.timestep - elapsed)

def play_demo(viewer, label, x, y):
    print(f"Running {label} at (x={x}, y={y})...")
    reset_cube(x, y)
    run_visual_phase(viewer, 0.0, 0.0, 0.6)     # settle
    run_visual_phase(viewer, -0.08, 0.0, 0.8)   # descend
    run_visual_phase(viewer, -0.08, 0.03, 0.6)  # close
    run_visual_phase(viewer, 0.10, 0.03, 0.9)   # lift
    run_visual_phase(viewer, 0.10, 0.03, 1.0)   # hold

with mujoco.viewer.launch_passive(model, data) as viewer:
    while viewer.is_running():
        play_demo(viewer, "SUCCESSFUL GRASP (Near-Centre)", 0.0, 0.0)
        time.sleep(1.0)
        play_demo(viewer, "FAILED GRASP (Off-Centre)", 0.075, 0.0)
        time.sleep(1.0)