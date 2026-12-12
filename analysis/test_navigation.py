"""Offline checks for the reported geometry and the height calculation."""

import unittest

import numpy as np
from navigation import GEOD, LIGHTS, angle_error, forecasts, intersection, variation
from seabed import plane


class NavigationTests(unittest.TestCase):
    def setUp(self):
        self.offsets = [variation(x, y) for _, x, y, _ in LIGHTS]

    def test_declinations(self):
        np.testing.assert_allclose(self.offsets, [-19.31151, -19.72658], atol=0.001)

    def test_fixed_ranges(self):
        def gap(offset, units):
            a, b = forecasts(offset, units)
            return np.linalg.norm(a - b) / 1000

        t = gap([0, 0], 1852)
        m = gap(self.offsets, 1852)
        self.assertAlmostEqual(t, 18.436, places=3)
        self.assertAlmostEqual(m, 1.264, places=3)
        self.assertAlmostEqual(100 * (1 - m / t), 93.145, places=3)
        self.assertAlmostEqual(gap(self.offsets, 1609.344), 8.028, places=3)

    def test_unconstrained_ranges(self):
        point = intersection(self.offsets)
        nm = [GEOD.inv(lon, lat, *point)[2] / 1852 for _, lon, lat, _ in LIGHTS]
        np.testing.assert_allclose(nm, [20.64, 20.25], atol=0.005)
        back = intersection(self.offsets, reverse=True)
        np.testing.assert_allclose(
            angle_error(back, self.offsets, True), [0, 0], atol=1e-6
        )

    def test_height_relative_to_sloping_bed(self):
        x, y = np.meshgrid(np.arange(-200, 201, 5), np.arange(-200, 201, 5))
        bed = -100 + x * 0.01 - y * 0.02
        bed[40, 40] += 5.1
        h, depth = plane(bed, x, y)
        self.assertAlmostEqual(depth, 100)
        self.assertAlmostEqual(h.max(), 5.1)
        self.assertAlmostEqual(h.min(), 0)


if __name__ == "__main__":
    unittest.main()
