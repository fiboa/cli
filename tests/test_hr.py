"""The year-end ARKOD archives declare an undefined CRS around Croatia TM coordinates."""

import geopandas as gpd
import pytest
from shapely.geometry import Point, box

from fiboa_cli.datasets.hr import Converter

FIXTURE = "tests/data-files/convert/hr/arkod_31_12_2024.gpkg"


def test_variants_are_the_year_end_archives_2011_to_2025():
    variants = Converter().variants
    assert list(variants) == [str(year) for year in range(2025, 2010, -1)]
    assert variants["2025"].endswith("/arkod_31_12_2025.gpkg")


def test_undefined_archive_crs_is_croatia_tm():
    gdf = gpd.read_file(FIXTURE)
    assert gdf.crs.name == "Undefined geographic SRS"
    assert Converter().migrate(gdf).crs.to_epsg() == 3765


def test_declared_crs_is_kept():
    gdf = gpd.GeoDataFrame({"id": [1]}, geometry=[Point(16, 45)], crs="EPSG:4326")
    assert Converter().migrate(gdf).crs.to_epsg() == 4326


def _parcels(crs):
    # a 10 m x 20 m parcel with a perim of 0, as 2906262 has in 2012-2017, and one whose
    # perim (99) differs from its geometry's (12.5), to show that it is kept
    return gpd.GeoDataFrame(
        {"id": [1, 2], "perim": [0.0, 99.0]},
        geometry=[box(500000, 5000000, 500010, 5000020), box(500100, 5000000, 500103, 5000003.25)],
        crs=crs,
    )


def test_zero_perimeter_is_measured_from_the_geometry():
    gdf = Converter().migrate(_parcels("EPSG:3765"))
    assert gdf["perim"].tolist() == pytest.approx([60.0, 99.0])


def test_zero_perimeter_in_an_undefined_archive_crs_is_measured_in_croatia_tm():
    assert Converter().migrate(_parcels(None))["perim"].tolist() == pytest.approx([60.0, 99.0])


def test_zero_perimeter_in_degrees_is_measured_in_metres():
    gdf = _parcels("EPSG:3765").to_crs("EPSG:4326")
    perim = Converter().migrate(gdf)["perim"]
    assert perim[0] == pytest.approx(60.0, rel=1e-6)
    assert perim[1] == 99.0
