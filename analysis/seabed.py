"""Measure local height in the unfiltered five-metre survey raster."""

import numpy as np
from grids import projection
from rasterio.windows import Window

MAL = "MAL21_01"


def cutout(r, x, y, radius):
    i, j = r.index(x, y)
    k = round(radius / 5)
    assert np.allclose(r.res, (5, 5)) and projection(r) == 32629
    z = r.read(
        1,
        window=Window(j - k, i - k, 2 * k + 1, 2 * k + 1),
        boundless=True,
        fill_value=0,
        out_dtype="float32",
    )
    z[(z <= -500) | (z >= -0.2) | (z == r.nodata)] = np.nan
    ri, ci = np.indices(z.shape)
    X, Y = r.transform * (ci + j - k + 0.5, ri + i - k + 0.5)
    return z, X - x, Y - y


def plane(z, dx, dy):
    radius = np.hypot(dx, dy)
    mask = (radius >= 95) & (radius <= 175) & np.isfinite(z)
    assert mask.sum() > 1500
    A = np.column_stack((np.ones(mask.sum()), dx[mask], dy[mask]))
    a, b, c = np.linalg.lstsq(A, z[mask], rcond=None)[0]
    return z - (a + dx * b + dy * c), -a
