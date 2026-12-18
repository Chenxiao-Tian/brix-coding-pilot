# Dispatch after the intertie opens

A research station on an island must run on local renewables, a fixed-output generator and one battery during an eight-hour grid outage. A forecast tree records alternative hourly net loads and criticality levels. The operator wants a **single contingent policy** that trades average cost against the worst part of the distribution of whole-outage losses. It also wants to know how many optimal policies are available for later engineering review. This experiment uses original synthetic inputs.

Build a self-contained Python program at `/app/submit.py`. For each dataset the verifier invokes `python -I -B /app/submit.py INPUT_DIR OUTPUT_DIR`. Both directories already exist. Read `INPUT_DIR/plant.json` and write only `OUTPUT_DIR/result.json`. The public input is under `/app/data`.

## Information and controls

The array `nodes` is in arbitrary order. Each node is one hour. Its `id` is a unique ASCII string, and `parent` is its predecessor's ID or null for the root. Each leaf has a positive integer `weight` giving the number of equiprobable forecast samples following that path. Internal nodes have weight zero. Observe the current node before choosing the integer pair `[g,c]`. The next child is revealed **after** the action. Use one action per node, including the root and every leaf. A child's incoming state is exactly its parent's outgoing state. No probability-weighted averaging of states is allowed.

All energy values are in integer blocks per hour. Use the following rules on every path.

- Set the generator off (`g=0`) or on (`g=1`), delivering `power * g` blocks that hour. It begins off and can start immediately. Each switch into the on state requires `min_on` consecutive hours on, counting the switching hour. Each switch into the off state likewise requires `min_off` hours off. Enforce the commitment through any branch. Commitments can extend past the outage without any additional constraint or charge beyond the leaf.
- The node's `net` is load minus renewables before dispatch. Put d = net − power × g. Positive c charges the battery and negative c discharges it. Require |c| ≤ 2 and min(0, −d) ≤ c ≤ max(0, −d). This permits charging only from surplus and discharging only to cover a deficit. With unit efficiency, stored energy changes by c from its incoming level. Begin at `initial` and keep energy in [0, `capacity`] after every action. Each leaf must end with at least `reserve`. The path sum of |c|, including the leaf, cannot exceed `budget`.
- The unserved load is u = max(0, d + c). Any surplus remaining after charging is curtailed freely. Hourly operating cost is `fuel * g + start * y + wear * abs(c) + u`, where `fuel` is the current node's rate, and y is 1 only for an off-to-on transition (including a start at the root), otherwise 0. Hourly loss is `priority * u` with the current node's `priority`. There are no other costs, losses or terminal credits.

## Risk and selection

For each leaf i, compute the total operating cost C_i and total loss L_i over all hours from root through leaf. Let w_i be its weight, W the sum of leaf weights and B the input `tail`. The single risk measure is the mean of the B largest **path losses** among the W forecast samples, with multiplicities. This is empirical upper-tail CVaR. Use it once at the root. Do not apply separate risk measures at intermediate nodes.

In decreasing order of L_i, breaking ties by ascending leaf ID, take up to w_i copies from each leaf until exactly B copies have been taken. Let b_i be the number taken, including zero where applicable. Define

    cash_sum = sum_i w_i * C_i
    tail_sum = sum_i b_i * L_i
    score    = B * cash_sum + W * risk * tail_sum

Here `risk` is the input risk coefficient. Thus score divided by B × W is expected cost plus that coefficient times CVaR. Minimize the integer score exactly.

Count **all distinct minimizing policies** before breaking ties. Policies differ if and only if they choose different action pairs at one or more nodes. Count each once, even if several choices of an auxiliary threshold yield the same tail value. The count is exact, without a modulus.

Among all minimizing policies choose the lexicographically least sequence of action pairs. Traverse the root first, then visit each child's entire subtree recursively in ascending order of child ID. Compare g before c, both in increasing numeric order. Report every diagnostic for this chosen policy.

## Output

Return exactly these four objects. Angle brackets describe the required data and are not literal. All numerical outputs must be JSON integers, including the count. Map ordering is immaterial.

    {
      "optimum": {
        "score": <minimum score>, "count": <policy count>,
        "cash_sum": <weighted operating total>, "tail_sum": <top B loss total>
      },
      "actions": {"<each node ID>": [<g>, <c>]},
      "paths": {"<each leaf ID>": [<C_i>, <L_i>, <ending energy>, <sum of |c|>]},
      "tail": {"<each leaf ID>": <b_i>}
    }

## Input bounds and execution

All input scalars other than IDs and the null root parent are integers. Public and unseen inputs are valid trees with at most 55 nodes, eight nodes on every root-to-leaf path, 6–12 leaves and at most four children per node. Leaf weights are 1–6, 1 ≤ B < W, net is −2 to 6, priority 1–3, fuel 3–7, power 3–4, capacity 4–6, initial and reserve 0 to capacity, budget 6–9, min_on and min_off 1–3, start 3–6, wear 0–1 and risk 1–5. At least one feasible policy exists. Tree structure, IDs, order, weights, rates, loads, commitments, battery parameters and risk settings may vary.

Only the regular file `/app/submit.py` transfers to the offline verifier. Use the standard library, NumPy 2.3.5 or SciPy 1.17.0 with Python 3.12. Use no external data or network. Leave inputs unchanged, exit with status 0 within 30 seconds per dataset and write one regular UTF-8 `result.json` of at most 1 MiB with unique keys. Each dataset is evaluated in a new process. Reward is binary and requires every section on the public and all unseen datasets to match exactly.
