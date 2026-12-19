# Proof loading a cable-supported span

A laboratory deck is held by an elastic frame, tension-only ties and one-sided stops. A proof test first seats the deck, then shifts loads between stations and reverses direction several times. Tie elongation from yielding can change the order in which the stops engage. Recover the full sequence of mechanical regimes, quantify work and permanent stretch, and locate an untimed displacement survey within the test. The engineer also needs to know how a common error in the tie hardening calibration would affect these results. The experiment is synthetic.

Write one Python program at `/app/submit.py`. The verifier runs `python -I -B /app/submit.py INPUT_DIR OUTPUT_DIR`. Both directories exist. Read `INPUT_DIR/span.json` and write only `OUTPUT_DIR/result.json`. The public dataset is under `/app/data`.

## Quasistatic model

Use mm for displacement, kN for force and minutes for time. The vector u has one vertical displacement per station, positive down. The symmetric positive definite n by n matrix K in `base` describes the bare frame in kN/mm. At time zero the system is unloaded with u = 0 and no permanent elongation. Each successive entry of `path` supplies an absolute end `time` and an n-vector `load`. Interpolate applied force F linearly from the previous knot, starting from zero. Call each ramp a leg, numbered from 0. Stop at the last knot. Ignore inertia and damping.

Each entry i of `members` gives a dimensionless `row` b_i, an initial `gap` g_i and a spring constant `k` k_i in kN/mm. Its scalar travel past the original gap is x_i = b_i u − g_i. Row signs already encode whether downward motion opens or closes the device. Some devices respond to relative motion. With [z]₊ = max(0,z), solve at **every** time

    K u + sum_i b_iᵀ q_i = F
    q_i = k_i [x_i − p_i]₊ .

Here q_i is the nonnegative magnitude of the member force. The permanent extension p_i follows these rules.

- A stop lacks `yield` and `hardening`. Its p_i is always zero.
- A tie has initial `yield` force Y_i in kN and `hardening` modulus H_i in kN/mm. Write h_i = α H_i with a common dimensionless calibration α, nominally 1. Use the irreversible law

      p_i(t) = max over 0 ≤ s ≤ t of [k_i x_i(s) − Y_i]₊ / (k_i + h_i).

This maximum includes the current state and the whole preceding history. During plastic flow q_i = Y_i + h_i p_i. On unloading the permanent extension persists even if the tie goes slack. Load knots need not capture all extrema of x_i.

## Requested quantities

At α = 1 partition each leg into maximal positive-duration intervals with a constant vector of modes on the open interior. Use integer 0 for zero force, 1 for positive force at constant p_i and 2 for increasing p_i. Record the leg, absolute interval end time and modes in chronological order. Always end a record at a load knot. Combine simultaneous changes into one boundary and ignore isolated endpoint equalities. Do not add zero-length records. A change of member stiffness can redirect motion in other members.

Report u, tie extensions p and member forces q at the end of the test. Also report exposure for each member, the integral of q_i over the entire test in kN·min. Compute signed external work ∫ Fᵀ du separately for **each leg**. Report final stored energy and total heat as

    stored = (uᵀ K u + sum_members q_i²/k_i + sum_ties h_i p_i²) / 2
    heat   = sum_ties Y_i p_i .

All energies are in joules. For the untimed target vector v in `survey`, find the absolute time minimizing the sum of squared station discrepancies (u_j − v_j)² over the entire continuous test, endpoints included. Report this time and the minimized sum in mm².

Also give derivatives at α = 1 of final p, exposures, work per leg, minimizing time and minimized error. Differentiate per unit change of α, holding the printed inputs fixed. Account for motion of transitions and reoptimize the survey time. The equilibrium history and minimizing time are unique. The ordered modes and the location type of the survey optimum (within an interval, at a switch or at a load knot) are stable in a neighborhood of 1. Analytical and numerical methods are acceptable.

## Result

Use exactly these fields, replacing placeholders with values. Include one record per interval. Follow input order for stations, members and legs. Every `set` vector includes only ties, in their relative input order. Object key order is immaterial.

    {
      "trace": [{"leg": <index>, "until": <minute>, "mode": [<code>, ...]}, ...],
      "response": {"u": [<displacements>], "set": [<permanent extensions>],
                   "force": [<q values>], "exposure": [<force integrals>]},
      "energy": {"work": [<leg values>], "stored": <stored>, "heat": <heat>},
      "survey": {"time": <minute>, "error": <minimum sum>},
      "slope": {"set": [<derivatives>], "exposure": [<derivatives>],
                "work": [<derivatives>], "time": <derivative>, "error": <derivative>}
    }

Leg indices and mode codes must be exact JSON integers. All other results must be finite JSON numbers with absolute error ≤ 1e−6 + 1e−6 × |reference|. Do not round intermediate results.

## Bounds and execution

There are 4–7 stations, 4–6 ties, 2–4 stops and 8–16 legs. Times strictly increase and end by minute 300. Loads have magnitude at most 100 per component. Row entries are between −1 and 1. Gaps are 0–5, k is 10–55, Y is 5–25 and H is 1–10. All inputs and member order may vary.

Only the regular file `/app/submit.py` transfers to the offline verifier. Use Python 3.12 with the standard library, NumPy 2.3.5 or SciPy 1.17.0. Use no other data or network. Leave inputs unchanged, exit with status 0 within 30 seconds per dataset and write one regular UTF-8 `result.json` of at most 1 MiB with unique keys. Each dataset is evaluated in a fresh process. Binary reward requires every section to pass on the public and all unseen datasets.
