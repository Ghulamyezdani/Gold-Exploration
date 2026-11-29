"""Regular model grid over the licence (workflow step 3).

Cells are stored row-major from the top-left (north-west) corner, exactly like a raster, so any
per-cell vector can be reshaped to (ny, nx) and written as a GeoTIFF.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from rasterio.transform import from_origin


@dataclass
class Grid:
    xmin: float
    ymin: float
    xmax: float
    ymax: float
    cell: float
    crs: str

    @property
    def nx(self) -> int:
        return int(round((self.xmax - self.xmin) / self.cell))

    @property
    def ny(self) -> int:
        return int(round((self.ymax - self.ymin) / self.cell))

    @property
    def shape(self) -> tuple[int, int]:
        return self.ny, self.nx

    @property
    def transform(self):
        return from_origin(self.xmin, self.ymax, self.cell, self.cell)

    def centres(self) -> tuple[np.ndarray, np.ndarray]:
        xs = self.xmin + self.cell / 2 + np.arange(self.nx) * self.cell
        ys = self.ymax - self.cell / 2 - np.arange(self.ny) * self.cell
        X, Y = np.meshgrid(xs, ys)
        return X.ravel(), Y.ravel()

    def cell_index(self, x, y) -> np.ndarray:
        """Flat cell index for coordinates (-1 if outside)."""
        c = np.floor((np.asarray(x) - self.xmin) / self.cell).astype(int)
        r = np.floor((self.ymax - np.asarray(y)) / self.cell).astype(int)
        ok = (c >= 0) & (c < self.nx) & (r >= 0) & (r < self.ny)
        return np.where(ok, r * self.nx + c, -1)

    def blocks(self, block_size: float) -> np.ndarray:
        """Spatial block id for each cell (for spatial cross-validation)."""
        X, Y = self.centres()
        bx = np.floor((X - self.xmin) / block_size).astype(int)
        by = np.floor((Y - self.ymin) / block_size).astype(int)
        return by * 1000 + bx

    @classmethod
    def from_config(cls, cfg: dict) -> "Grid":
        xmin, ymin, xmax, ymax = cfg["bounds"]
        return cls(xmin, ymin, xmax, ymax, cfg["cell_size"], cfg["crs"])
