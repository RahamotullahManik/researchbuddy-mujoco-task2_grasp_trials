import mujoco
import numpy as np

model = mujoco.MjModel.from_xml_path("gripper.xml")
data = mujoco.MjData(model)

CUBE_ID = model.geom("cube_geom").id
LEFT_ID = model.geom("left_pad").id
RIGHT_ID = model.geom("right_pad").id


def reset_cube(x, y):
    mujoco.mj_resetData(model, data)
    j = model.joint("cube_free").qposadr[0]
    data.qpos[j : j + 3] = [x, y, 0.025]
    mujoco.mj_forward(model, data)


def get_pad_contacts():
    left_contact = False
    right_contact = False
    for i in range(data.ncon):
        c = data.contact[i]
        pair = {c.geom1, c.geom2}
        if pair == {CUBE_ID, LEFT_ID}:
            left_contact = True
        elif pair == {CUBE_ID, RIGHT_ID}:
            right_contact = True
    return left_contact, right_contact


def grasp_success(initial_z, hold_heights):
    if not hold_heights:
        return False
    return bool(min(hold_heights) >= initial_z + 0.05)


def phase(z, closure, seconds):
    start = data.ctrl.copy()
    target = np.array([z, closure, closure])
    steps = round(seconds / model.opt.timestep)
    heights = []
    for k in range(steps):
        a = min(1.0, (k + 1) / max(1, steps * 0.6))
        data.ctrl[:] = start + a * (target - start)
        mujoco.mj_step(model, data)
        heights.append(float(data.body("cube").xpos[2]))
    return heights


def run_trial(x, y, return_trace=False):
    reset_cube(x, y)
    h_settle = phase(0.0, 0.0, 0.4)        # settle, fingers open
    initial_z = float(data.body("cube").xpos[2])
    h_descend = phase(-0.08, 0.0, 0.8)     # descend
    h_close = phase(-0.08, 0.03, 0.6)      # close
    close_left, close_right = get_pad_contacts()
    h_lift = phase(0.10, 0.03, 0.9)        # lift
    hold_heights = phase(0.10, 0.03, 0.4)  # hold

    left_contact, right_contact = get_pad_contacts()
    final_z = float(data.body("cube").xpos[2])
    min_hold_z = float(min(hold_heights)) if hold_heights else final_z
    success = grasp_success(initial_z, hold_heights)

    row = {
        "x": x,
        "y": y,
        "initial_z": round(initial_z, 5),
        "final_z": round(final_z, 5),
        "min_hold_z": round(min_hold_z, 5),
        "close_left_contact": close_left,
        "close_right_contact": close_right,
        "left_contact": left_contact,
        "right_contact": right_contact,
        "success": success,
    }

    if return_trace:
        full_trace = h_settle + h_descend + h_close + h_lift + hold_heights
        return row, full_trace
    return row


if __name__ == "__main__":
    # Unit tests required by Step 3
    assert grasp_success(0.025, [0.08, 0.09, 0.085])
    assert not grasp_success(0.025, [0.09, 0.04, 0.025])
    assert not grasp_success(0.025, [])
    print("Evaluator unit tests passed.")

    # Quick centred debug check
    res = run_trial(0.0, 0.0)
    print("Centred trial result:", res)
