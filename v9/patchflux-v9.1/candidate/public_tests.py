import copy
import unittest

import numpy as np

from patchflux import solve
from workloads import manufactured, make_problem, permute_problem


ORIENTATIONS = (
    ((1, 0), (0, 1)), ((0, -1), (1, 0)),
    ((-1, 0), (0, -1)), ((0, 1), (-1, 0)),
    ((-1, 0), (0, 1)), ((0, -1), (-1, 0)),
    ((1, 0), (0, -1)), ((0, 1), (1, 0)),
)


def gradient_vector(record):
    return np.r_[np.asarray(record["material"]).ravel(), record["geometry"]]


def shifted(problem, direction, epsilon):
    p = copy.deepcopy(problem)
    for cell, v in zip(p["cells"], direction["material"]):
        cell["theta"] = [x + epsilon * y for x, y in zip(cell["theta"], v)]
    p["geometry"]["a"] += epsilon * direction["geometry"][0]
    p["geometry"]["b"] += epsilon * direction["geometry"][1]
    return p


class PublicExamples(unittest.TestCase):
    def test_manufactured_all_orientations(self):
        for orientation in range(8):
            p = manufactured(2, orientation)
            r = solve(p)
            x = .5 + .5 * (np.asarray(ORIENTATIONS[orientation]) @ [.2, -.3])[0]
            np.testing.assert_allclose(r["predictions"], [2*x, -1., 0.], atol=1e-8, rtol=1e-8)
            self.assertAlmostEqual(r["energy"], .75, places=8)
            self.assertAlmostEqual(r["pressure_integral"], 1., places=8)

    def test_cubic_material_response_and_uniform_refinement(self):
        p = manufactured(2, 7)
        p["cells"][0]["theta"][3] = .5
        lo, hi = 0., 2.
        for _ in range(80):
            middle = (lo + hi) / 2
            if middle + np.exp(.5) * middle**3 < 2: lo = middle
            else: hi = middle
        expected_speed = (lo + hi) / 2
        r = solve(p)
        self.assertAlmostEqual(r["predictions"][1], -expected_speed, places=8)
        self.assertAlmostEqual(r["energy"], .5*expected_speed**2 + .25*np.exp(.5)*expected_speed**4, places=8)
        refined = copy.deepcopy(p)
        refined["cells"] = []
        refined["observations"] = []
        refined["directions"] = []
        for x in range(2):
            for y in range(2):
                c = copy.deepcopy(p["cells"][0])
                c.update(id=f"c{x}{y}", level=1, x=x, y=y, orientation=2*x+y)
                refined["cells"].append(c)
                refined["observations"].append(dict(cell=c["id"], xi=0., eta=0., field="qx", target=0., weight=1.))
        rr = solve(refined)
        np.testing.assert_allclose(rr["predictions"], [-expected_speed]*4, atol=1e-8, rtol=1e-8)
        self.assertAlmostEqual(rr["energy"], r["energy"], places=8)

    def test_pure_neumann_uses_physical_gauge(self):
        p = manufactured(1, 5, neumann=True)
        r = solve(p)
        x = .5 + .5 * (np.asarray(ORIENTATIONS[5]) @ [.2, -.3])[0]
        np.testing.assert_allclose(r["predictions"], [2*x - 1., -1., 0.], atol=1e-8, rtol=1e-8)
        self.assertAlmostEqual(r["pressure_integral"], 0., places=8)

    def test_constant_pressure_under_warp_and_hanging_faces(self):
        p = make_problem("mixed", 1, "small")
        p["boundary"] = {tag: {"kind": "pressure", "coefficients": [.3]}
                         for tag in ("left", "right", "bottom", "top")}
        p["source"] = [[0.]]
        r = solve(p)
        expected = [.3 if o["field"] == "p" else 0. for o in p["observations"]]
        np.testing.assert_allclose(r["predictions"], expected, atol=1e-8, rtol=1e-8)
        self.assertAlmostEqual(r["energy"], 0., places=8)
        self.assertAlmostEqual(r["pressure_integral"], .3 * (1 + (p["geometry"]["a"] + p["geometry"]["b"]) / 2), places=8)

    def test_joint_derivative_matches_directional_difference(self):
        p = manufactured(1, 3)
        p["geometry"] = {"a": .12, "b": -.08}
        p["cells"][0]["theta"] = [.2, -.1, .3, .4]
        v = p["directions"][0]
        h = 1e-5
        r, plus, minus = solve(p), solve(shifted(p, v, h)), solve(shifted(p, v, -h))
        expected = (plus["objective"] - minus["objective"]) / (2 * h)
        observed = gradient_vector(r["gradient"]) @ gradient_vector(v)
        self.assertAlmostEqual(observed, expected, delta=2e-7 * (1 + abs(expected)))
        np.testing.assert_allclose(gradient_vector(r["hessian_products"][0]),
                                   (gradient_vector(plus["gradient"]) - gradient_vector(minus["gradient"])) / (2 * h),
                                   atol=2e-6, rtol=2e-6)

    def test_no_observations_leaves_exact_regularizer(self):
        p = make_problem("mixed", 1, "small")
        p["observations"] = []
        r = solve(p)
        parameters = np.r_[np.asarray([c["theta"] for c in p["cells"]]).ravel(), p["geometry"]["a"], p["geometry"]["b"]]
        np.testing.assert_allclose(gradient_vector(r["gradient"]), p["regularization"] * parameters, atol=1e-10, rtol=1e-10)
        for h, v in zip(r["hessian_products"], p["directions"]):
            np.testing.assert_allclose(gradient_vector(h), p["regularization"] * gradient_vector(v), atol=1e-10, rtol=1e-10)

    def test_cell_order_and_names_do_not_change_physics(self):
        p = make_problem("mixed", 1, "small")
        other, order = permute_problem(p, 17)
        left, right = solve(p), solve(other)
        np.testing.assert_allclose(left["predictions"], right["predictions"], atol=1e-8, rtol=1e-8)
        np.testing.assert_allclose(np.asarray(left["gradient"]["material"])[order], right["gradient"]["material"], atol=1e-8, rtol=1e-8)
        np.testing.assert_allclose(left["gradient"]["geometry"], right["gradient"]["geometry"], atol=1e-8, rtol=1e-8)

    def test_input_is_unchanged_and_repeated_calls_are_fresh(self):
        p = manufactured(1, 2)
        before = copy.deepcopy(p)
        first = solve(p)
        self.assertEqual(p, before)
        p["cells"][0]["theta"][0] = .2
        changed = solve(p)
        self.assertGreater(abs(first["energy"] - changed["energy"]), .01)
        again = solve(before)
        np.testing.assert_allclose(first["predictions"], again["predictions"], atol=1e-10, rtol=1e-10)

    def test_invalid_mesh_and_neumann_compatibility(self):
        cases = []
        p = manufactured(); p["cells"][0]["degree"] = True; cases.append(p)
        p = manufactured(); p["cells"][0]["level"] = 1; cases.append(p)
        p = manufactured(); p["geometry"]["a"] = float("nan"); cases.append(p)
        p = manufactured(); p["cells"][0]["theta"][3] = 10**500; cases.append(p)
        p = manufactured(neumann=True); p["source"] = [[.2]]; cases.append(p)
        p = manufactured(0, neumann=True); p["boundary"]["left"]["coefficients"] = [1., .1]; cases.append(p)
        for p in cases:
            with self.assertRaises(ValueError): solve(p)


if __name__ == "__main__":
    unittest.main()
