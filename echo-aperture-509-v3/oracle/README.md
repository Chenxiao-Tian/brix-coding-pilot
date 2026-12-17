[完整 Oracle 包 · 数据、参考程序、答案、复核脚本](https://raw.githubusercontent.com/Chenxiao-Tian/brix-coding-pilot/main/echo-aperture-509-v3/oracle/EchoAperture509_v3_Oracle.zip)

[算法与推导](SOLUTION.md) · [标定唯一性证明及适用范围](UNIQUENESS.md) · [求解入口](reference/solve.py) · [相位板反演](reference/platefit.py) · [独立复核记录](QA.md)

SHA-256 `22a6e2b00ba23f318cd82c7849a59cf95b9def2745472716c3a06f41488e7871`

# Echo Aperture 509 v3 · Oracle and review materials

The downloadable package contains the answer. For an independent attempt distribute **only** the separate Blind ZIP in a fresh offline directory. The [public specification](public/README.md) defines the task and [public verifier](public/check.py) defines the numerical checks.

## Reproduce the score

**Unzip the full Oracle package before running the commands.** The browsable sources here omit large arrays and the stored witness. The recorded run used Linux, Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. The public verifier only needs NumPy. Set up the Python environment before disconnecting it from the network. Do not enable Python's assertion-stripping optimization flags for QA.

```bash
sha256sum -c SHA256SUMS
python3 -B public/check.py reference/answer.json
python3 -B replay.py
python3 -B qa/independent.py reference/answer.json --compare
```

The first command checks the package inventory. The second evaluates the stored witness. The third uses a clean temporary directory with only solver sources and four public inputs. The last checks the same submission with a separate convolution and linear programming implementation, then computes comparison tapers. To write a new answer explicitly, run the following from this directory.

```bash
python3 -B reference/solve.py public candidate.json
python3 -B public/check.py candidate.json
```

The verifier prints a JSON score and returns exit code 0 for acceptance, 1 for a rejected submission. Both measurement banks and the taper certificate must pass. Any consistent calibration is allowed. The reference estimator is specialized to a structural family of synthetic plates. Its repeated-mode and feedback hypotheses are given in [SOLUTION.md](SOLUTION.md). No candidate has to use that estimator or reproduce the generated wiring.

## Expected result on the frozen instance

| Quantity | Reference |
|---|---:|
| Array frames reproduced exactly | 6,700 / 6,700 |
| Plate frames reproduced exactly | 18,000 / 18,000 |
| Mismatched lag entries | 0 / 2,266,500 |
| Grid peak | 0.3053265208350882 |
| Continuous-band upper bound | 0.3053267000223225 |
| Lower bound from 11 supporting projections | 0.3053264986844516 |
| Certified gap | 0.0000002013378708754 |
| Maximum permitted gap | 0.000002 |
| Score | 1 |

The [recorded clean replay](qa/clean.json) took 57.12 seconds to solve and 8.12 seconds to check, 65.46 seconds overall including setup and comparison, with affinity to two CPUs and a 2 GiB per-process virtual memory limit. Timings vary by system. The parsed answer equaled the saved JSON. A different key order is immaterial. Hardware and numerical-library differences may change a valid dual support.

## Additional checks

| Command | Purpose |
|---|---|
| `python3 -B qa/rank_proof.py` | Recompute the finite rank and anchor tests used for [bare-array identifiability](UNIQUENESS.md). |
| `python3 -B qa/mutations.py --details` | Compare acceptance and failure modes on 111 candidates with two implementations. |
| `python3 -B qa/rebuild.py` | Use the two recorded seeds to regenerate the bench inputs outside the solver. Compare all arrays and witness equivalence up to symmetries. |
| `python3 -B qa/additional.py` | Generate five additional instances and recover them with the same reference source. |
| `python3 -B qa/variants.py` | Change the mode count, scale parameters, number of scan pairs and nonlinear orders on three further tests. |

See [QA.md](QA.md) for outcomes and scope. Generation, regression tests and repeated grading are excluded from model-attempt counts.

## Reproduction boundary

The benchmark is an exact digital model. It does not represent field measurements or demonstrate performance on real hardware. Its continuous bound uses an analytic interpolation inequality with explicit binary64 allowances. No directed-rounding proof is claimed. The reference program is a constructive method for this instance family. It is not guaranteed to fit arbitrary phase plates or every possible random draw.
