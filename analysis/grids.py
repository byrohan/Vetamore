"""Bounded scratch space for reading individual INFOMAR survey rasters."""

import contextlib
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

import rasterio
from fetch import CACHE
from pyproj import CRS


def archive(survey, kind="BY"):
    archives = list(CACHE.glob(f"{kind}_{survey}_*.zip"))
    if len(archives) != 1:
        raise ValueError(
            f"Expected one {kind} archive for {survey}, got {len(archives)}"
        )
    return archives[0]


@contextlib.contextmanager
def open_member(source, name):
    # Plain TIFFs inside deflated ZIPs are slow to seek. Extract just one to
    # a temporary file. Do not use the ZIP member name as a local path.
    with ZipFile(source) as z, tempfile.TemporaryDirectory(dir=CACHE) as td:
        if (
            z.getinfo(name).file_size
            + sum(p.stat().st_size for p in CACHE.rglob("*") if p.is_file())
            > 17e9
        ):
            raise RuntimeError(
                "Clear previously processed survey downloads to keep under 20 GB"
            )
        path = Path(td) / "grid.tif"
        with path.open("wb") as out:
            if z.getinfo(name).compress_type == 9:
                # Deflate64 requires Info-ZIP's unzip with USE_DEFLATE64.
                if name.startswith("-") or any(c in name for c in "*?["):
                    raise ValueError(name)
                subprocess.run(
                    ["unzip", "-p", str(source.absolute()), name],
                    stdout=out,
                    check=True,
                )
            else:
                with z.open(name) as f:
                    shutil.copyfileobj(f, out, 2**20)
        if path.stat().st_size != z.getinfo(name).file_size:
            raise ValueError("TIFF size mismatch")
        with rasterio.open(path) as r:
            yield r


def members(source):
    with ZipFile(source) as z:
        return sorted(p for p in z.namelist() if p.lower().endswith((".tiff", ".tif")))


def projection(r):
    """Return the horizontal UTM CRS, omitting the optional vertical datum."""
    crs = CRS.from_wkt(r.crs.to_wkt())
    main = crs.sub_crs_list[0] if crs.is_compound else crs
    code = main.to_epsg()
    if code not in (32628, 32629, 32630):
        raise ValueError(f"Unsupported horizontal CRS: {main.name}")
    return code
