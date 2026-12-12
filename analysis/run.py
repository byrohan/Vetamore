"""Rebuild all four plates and the location-free research tables from public sources."""

from hashlib import file_digest
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np
import pandas as pd
from fetch import CACHE, prepare
from grids import archive
from inventories import gsi, to_utm, ukho, xy
from navigation import GEOD, association, describe, forecasts, intersection
from scipy.spatial import cKDTree
from seabed import MAL

import figures

RESULTS = Path("results")


def compare(g, u, decl, site):
    """Rank by distance to each estimate, without using dimensions for this step."""
    estimates = {
        "Bearing intersection": to_utm.transform(*intersection(decl)),
        "Reciprocal bearings": to_utm.transform(*intersection(decl, True)),
        "Endpoint midpoint": forecasts(decl).mean(axis=0),
    }
    tree = cKDTree(xy(g))
    historic = cKDTree(xy(u))
    out = []
    for name, point in estimates.items():
        distances, indices = tree.query(point, 2)
        first = g.iloc[indices[0]]
        same = first.gsi_ref == site.gsi_ref
        out.append(
            {
                "estimate": name,
                "inventory_size": len(g),
                "same_site": bool(same),
                "closest_km": distances[0] / 1000,
                "next_km": distances[1] / 1000,
                "closest_ukho_record_km": historic.query(point)[0] / 1000,
            }
        )
    return pd.DataFrame(out)


def source_manifest():
    paths = [
        CACHE / "legs.json",
        CACHE / "gsi.zip",
        CACHE / "wrecks.raw",
        archive(MAL),
        CACHE / "igrf14coeffs.txt",
        CACHE / "contact-preview.jpg",
    ]
    lines = []
    for p in paths:
        with p.open("rb") as f:
            digest = file_digest(f, "sha256").hexdigest()
        lines.append(f"{digest}  {p.name}")
    (RESULTS / "sources.sha256").write_text("\n".join(lines) + "\n")


def main():
    if not __debug__:
        raise RuntimeError(
            "Run with assertions enabled to verify the published numbers."
        )
    RESULTS.mkdir(exist_ok=True)
    figures.OUT.mkdir(exist_ok=True)
    prepare()
    g, u = gsi(), ukho()
    site, _, fixes = association("VEDAMORE", g, u)
    cases, decl = describe(g, u)
    cases.to_csv(RESULTS / "bearings.csv", index=False, float_format="%.5f")
    comparison = compare(g, u, decl, site)
    print(comparison.round(3).to_string(index=False))
    assert len(g) == 608 and comparison.same_site.all(), "Survey inventory changed"
    np.testing.assert_allclose(comparison.closest_km, [2.811, 3.045, 3.430], atol=0.001)
    np.testing.assert_allclose(comparison.next_km, [10.753, 10.523, 10.141], atol=0.001)
    comparison.to_csv(RESULTS / "nearest.csv", index=False, float_format="%.5f")
    archive_distances = [
        GEOD.inv(site.longitude, site.latitude, p.lon, p.lat)[2] / 1000
        for p in fixes.itertuples()
    ]
    pd.DataFrame(
        {
            "record_year": [1953, 1969, 1983, 1985],
            "geodesic_distance_km": archive_distances,
        }
    ).to_csv(RESULTS / "salvage.csv", index=False, float_format="%.5f")
    figures.images()
    figures.bearings()
    figures.distances(comparison)
    figures.salvage()
    source_manifest()
    print("All four figures and three data tables verified.")


if __name__ == "__main__":
    main()
