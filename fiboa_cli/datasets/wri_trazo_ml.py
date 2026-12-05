from functools import lru_cache

import numpy as np
import pandas as pd
import pyproj
import shapely

from ..conversion.fiboa_converter import EQUAL_AREA_CRS
from .commons.ml_splits import MlSplitsMixin
from .wri_trazo import Converter as TrazoConverter

# Of the two active learning samples (low model confidence on farmland, and anywhere), whose
# chips overlap in places and are drawn in about as much detail there, the first gives way to
# the second (swap them to flip)
GIVES_WAY = "matogrosso_brazil_lowconfidences"
OTHER_SAMPLE = "matogrosso_brazil_confidences"
# Where regions annotated the same chips, the fields of the region with the higher rank give way
# (the others have rank 1); no field of a test region gives way to a train region
RANK = {"testchiquitania": 0, "testmatogrosso": 0, "testsoy": 0, GIVES_WAY: 2}
# The CRS of each region's chips (WRI's label masks), where it isn't EPSG:4326: a copy clipped by
# a chip box has edges that run along its axes
CHIP_CRS = {
    "araucaria": "EPSG:32722",
    "caatinga": "EPSG:32724",
    "humidchaco": "EPSG:32721",
    "lowmonte": "EPSG:32720",
    "pampas": "EPSG:32721",
    "peruvianamazon": "EPSG:32718",
    "testchiquitania": "+proj=aea +lat_0=-17.5 +lon_0=-64 +lat_1=-10 +lat_2=-25 +ellps=GRS80",
    "testmatogrosso": "EPSG:5880",
    "testsoy": "+proj=aea +lat_0=0 +lon_0=-60 +lat_1=-5 +lat_2=-42 +ellps=GRS80",
    "tocantins": "EPSG:32722",
}
# Shares of a field's area: "mostly" and "almost all" inside another field, and two fields that
# each lie this much inside the other are one field drawn twice
MOSTLY, ALMOST_ALL, TWICE = 0.5, 0.95, 0.9
# A field inside another runs along it when this share of its outline lies within
# TOUCH_DISTANCE m of the other's outline (holes aside)
TOUCHING, TOUCH_DISTANCE = 0.25, 10
# Of the rest of its outline, this share of a clipped copy runs along the axes of the chip CRS
# (within AXIS_ANGLE degrees)
CLIPPED, AXIS_ANGLE = 0.5, 2


def _overlaps(geoms):
    """Every pair of overlapping geometries in both directions, with the overlap's area"""
    left, right = shapely.STRtree(geoms).query(geoms, predicate="intersects")
    pair = left < right
    left, right = left[pair], right[pair]
    area = shapely.area(shapely.intersection(geoms[left], geoms[right]))
    pair = area > 0
    left, right, area = left[pair], right[pair], area[pair]
    return (
        np.concatenate([left, right]),
        np.concatenate([right, left]),
        np.concatenate([area, area]),
    )


def _outline(geom):
    """The exterior rings of a (multi)polygon, without its holes"""
    rings = [shapely.get_exterior_ring(p) for p in shapely.get_parts(geom) if not p.is_empty]
    return shapely.multilinestrings(rings) if rings else shapely.MultiLineString()


def _runs_along(inner, outer):
    """The inner field's outline split into the part along the outer's outline and the rest"""
    outline = _outline(inner)
    near = shapely.buffer(_outline(outer), TOUCH_DISTANCE)
    return shapely.intersection(outline, near), shapely.difference(outline, near)


def _touches(inner, outer, share):
    along, rest = _runs_along(inner, outer)
    return shapely.length(along) >= share * (shapely.length(along) + shapely.length(rest))


@lru_cache
def _to_chip_crs(region):
    return pyproj.Transformer.from_crs(
        EQUAL_AREA_CRS, CHIP_CRS.get(region, "EPSG:4326"), always_xy=True
    )


def _is_clipped(inner, outer, region):
    """Whether the inner field runs along the outer's outline and the rest of its outline runs
    along the axes of the chip CRS, as a copy clipped by a chip box does"""
    if not _touches(inner, outer, TOUCHING):
        return False
    rest = shapely.line_merge(_runs_along(inner, outer)[1])
    rest = [line for line in shapely.get_parts(rest) if line.length > 2 * TOUCH_DISTANCE]
    if not rest:
        return True
    transformer = _to_chip_crs(region)
    total = aligned = 0.0
    for line in rest:
        xy = np.column_stack(transformer.transform(*shapely.get_coordinates(line).T))
        dx, dy = np.diff(xy, axis=0).T
        angle = np.degrees(np.arctan2(dy, dx)) % 90
        # the metres of each segment, from the equal-area line
        metres = np.hypot(*np.diff(shapely.get_coordinates(line), axis=0).T)
        total += metres.sum()
        aligned += metres[np.minimum(angle, 90 - angle) <= AXIS_ANGLE].sum()
    return aligned >= CLIPPED * total


def find_overlaps(gdf):
    """Why each field goes so that a piece of land is annotated once ("region", "twice",
    "parent", "copy" or "inside", or "" to keep it), by row position.

    The source annotates some land twice: a region that annotated chips of another region again,
    a field drawn twice, parent outlines next to the fields drawn inside them, copies of a field
    clipped by a chip box and smaller fields drawn inside another one. Real holes stay.
    """
    geoms = shapely.make_valid(gdf.geometry.to_crs(EQUAL_AREA_CRS).values)
    area = shapely.area(geoms)
    region = gdf["region"].to_numpy()
    rank = np.array([RANK.get(r, 1) for r in region])
    # the row number in the region's file decides between copies, whatever the input order
    row = gdf["id"].str.rsplit("-", n=1).str[1].astype(int).to_numpy()
    left, right, overlap = _overlaps(geoms)
    order = np.lexsort((row[right], region[right], row[left], region[left]))
    left, right, overlap = left[order], right[order], overlap[order]
    left_in = overlap / area[left]  # the share of left that lies inside right
    right_in = overlap / area[right]
    same = region[left] == region[right]
    reason = np.full(len(gdf), "", dtype=object)

    def kept(fields):
        return reason[fields] == ""

    def share_under(field, others):
        others = others[kept(others)]
        if len(others) == 0:
            return 0.0
        under = shapely.intersection(geoms[field], shapely.union_all(geoms[others]))
        return shapely.area(under) / area[field]

    # a field goes if half of it lies under fields of regions with a lower rank
    yields = ~same & (rank[left] > rank[right])
    fields = np.unique(left[yields])
    for field in fields[np.argsort(rank[fields], kind="stable")]:
        if share_under(field, right[yields & (left == field)]) >= MOSTLY:
            reason[field] = "region"

    # of a field drawn twice, the later row goes
    for i in np.flatnonzero(
        same & (left_in >= TWICE) & (right_in >= TWICE) & (row[left] > row[right])
    ):
        if kept(left[i]) and kept(right[i]):
            reason[left[i]] = "twice"

    # a parent outline goes if two or more smaller fields mostly inside it cover most of it
    children = same & (area[right] < area[left]) & (right_in >= MOSTLY)
    parents = np.unique(left[children])
    for field in parents[np.lexsort((row[parents], region[parents], -area[parents]))]:
        pieces = right[children & (left == field)]
        pieces = pieces[kept(pieces)]
        if kept(field) and len(pieces) >= 2 and share_under(field, pieces) >= MOSTLY:
            reason[field] = "parent"

    # a field almost all inside another goes: as a copy if it covers most of it or is clipped by
    # a chip box, otherwise as a smaller field drawn inside; of two fields that each lie mostly
    # inside the other, the later row goes
    for i in np.flatnonzero(same & (left_in >= MOSTLY)):
        a, b = left[i], right[i]
        if not (kept(a) and kept(b)):
            continue
        if left_in[i] >= ALMOST_ALL and right_in[i] < ALMOST_ALL:
            copy = right_in[i] >= MOSTLY or _is_clipped(geoms[a], geoms[b], region[a])
            reason[a] = "copy" if copy else "inside"
        elif right_in[i] >= MOSTLY and right_in[i] < ALMOST_ALL:
            reason[a if row[a] > row[b] else b] = "copy"
    return reason


class Converter(MlSplitsMixin, TrazoConverter):
    description = (
        f"""
The machine learning variant of `wri_trazo`: it adds a `split` and keeps land that the source
annotates twice once, so that a model sees each piece of land labelled once. Some Mato Grosso
regions annotated the same chips: train fields that lie mostly under `testmatogrosso` fields and
`{GIVES_WAY}` fields that lie mostly under `{OTHER_SAMPLE}` fields are dropped. Within a region,
of a field drawn twice the later one is dropped. A parent outline is dropped where two or more
smaller fields drawn inside it cover most of it. Otherwise, a field almost entirely inside another
one is dropped: a copy of it, a copy clipped by a chip box (cut along the axes of the chip grid),
or a smaller field drawn inside it. Holes stay, and the ids of kept fields are those of
`wri_trazo`.
"""
        + TrazoConverter.description
    )

    def migrate(self, gdf):
        # the three randomly sampled test regions are the test split
        gdf["split"] = gdf["region"].str.startswith("test").map({True: "test", False: "train"})
        reason = find_overlaps(gdf)
        dropped = reason != ""
        if dropped.any():
            counts = pd.Series(reason[dropped]).value_counts().sort_index().to_dict()
            self.info(f"Dropping fields that annotate land again: {counts}")
            gdf = gdf[~dropped]
        return super().migrate(gdf)
