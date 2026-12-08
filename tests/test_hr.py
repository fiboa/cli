"""The year-end ARKOD archives declare an undefined CRS around Croatia TM coordinates."""

import geopandas as gpd
from shapely.geometry import Point
from vecorel_cli.vecorel.util import folder_hash_from_uri

from fiboa_cli.datasets.hr import Converter

URL = Converter.variants["2024"]
FIXTURE = f"tests/data-files/convert/hr/{folder_hash_from_uri(URL)}/arkod_31_12_2024.gpkg"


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
