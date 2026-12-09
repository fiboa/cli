"""metrics:perimeter is measured from the geometry where the mapped source column is empty
or 0, in m, whatever CRS the source is in."""

import math

import geopandas as gpd
import pandas as pd
import pytest
from pyproj import Geod
from shapely.geometry import Polygon, box

from fiboa_cli.conversion.fiboa_converter import FiboaBaseConverter

# two fields of about 1.6 ha near 10°E, 50°N, in lon/lat
FIELDS = [box(10.0, 50.0, 10.002, 50.001), box(10.01, 50.0, 10.012, 50.001)]
GEODESIC = [Geod(ellps="WGS84").geometry_length(f.boundary) for f in FIELDS]


def _convert(tmp_parquet_file, crs="EPSG:4326", data=None, geometries=None, **attrs):
    columns = {"geometry": "geometry", "id": "id", **attrs.pop("columns", {})}
    converter = type(
        "Converter",
        (FiboaBaseConverter,),
        {
            "id": "perimeter",
            "short_name": "Perimeter",
            "title": "Perimeter",
            "description": "Perimeter",
            "license": "CC0-1.0",
            "columns": columns,
            **attrs,
        },
    )()
    if geometries is not None:  # given in `crs`
        gdf = gpd.GeoDataFrame({"id": ["a", "b"], **(data or {})}, geometry=geometries, crs=crs)
    else:
        gdf = gpd.GeoDataFrame({"id": ["a", "b"], **(data or {})}, geometry=FIELDS, crs=4326)
        gdf = gdf.to_crs(crs) if crs else gdf.set_crs(None, allow_override=True)
    src = tmp_parquet_file.parent / "source.parquet"
    gdf.to_parquet(src)
    converter.convert(tmp_parquet_file, input_files={str(src): "source.parquet"})
    return gpd.read_parquet(tmp_parquet_file).sort_values("id")


def _missing(**attrs):
    return {
        "data": {"umfang": [0.0, math.nan]},
        "columns": {"umfang": "metrics:perimeter"},
        **attrs,
    }


@pytest.mark.parametrize(
    "crs,rel",
    [
        ("EPSG:4326", 1e-6),  # degrees: geodesic; published as float32
        ("EPSG:3857", 1e-6),  # metres, but 1.56 times the length at 50°N: geodesic
        ("EPSG:6933", 1e-6),  # equal-area, lengths off by up to 22%: geodesic
        ("EPSG:25832", 1e-3),  # UTM 32N, 1° off its central meridian: measured in place
    ],
)
def test_an_empty_or_zero_perimeter_is_measured(tmp_parquet_file, crs, rel):
    result = _convert(tmp_parquet_file, crs, **_missing())

    assert result["metrics:perimeter"].tolist() == pytest.approx(GEODESIC, rel=rel)


@pytest.mark.parametrize(
    "crs,expected",
    [
        ("EPSG:4326", False),  # degrees
        ("EPSG:3857", False),  # metres, not conformal at that scale
        ("EPSG:6933", False),  # equal-area, distorts lengths
        ("EPSG:2263", False),  # US survey feet
        ("EPSG:3035", True),  # LAEA Europe, near its centre
        ("EPSG:25832", True),
    ],
)
def test_which_crs_measures_length_in_place(crs, expected):
    geometry = gpd.GeoSeries(FIELDS, crs="EPSG:4326").to_crs(crs)

    assert FiboaBaseConverter._crs_measures_length(geometry) is expected


def test_a_distortion_off_the_meridians_and_parallels_counts():
    # at 30°E, 40°N, EPSG:3035 scales meridians and parallels within 0.11%,
    # but lengths in other directions by up to 1.26%
    field = box(30.0, 40.0, 30.002, 40.001)
    geometry = gpd.GeoSeries([field], crs="EPSG:4326").to_crs("EPSG:3035")

    assert FiboaBaseConverter._crs_measures_length(geometry) is False


def test_a_published_perimeter_is_kept(tmp_parquet_file):
    result = _convert(
        tmp_parquet_file,
        "EPSG:25832",
        data={"umfang": [0.0, 123.4]},
        columns={"umfang": "metrics:perimeter"},
    )

    assert result["metrics:perimeter"].iloc[0] == pytest.approx(GEODESIC[0], rel=1e-3)
    assert result["metrics:perimeter"].iloc[1] == 123.4


@pytest.mark.parametrize("crs", ["EPSG:25832", "EPSG:4326"])  # planar, geodesic
def test_holes_count_towards_the_perimeter(tmp_parquet_file, crs):
    x, y = 500_000, 5_540_000
    with_hole = Polygon(
        [(x, y), (x + 100, y), (x + 100, y + 100), (x, y + 100)],
        [[(x + 40, y + 40), (x + 60, y + 40), (x + 60, y + 60), (x + 40, y + 60)]],
    )
    geometries = gpd.GeoSeries([with_hole, box(x + 200, y, x + 300, y + 100)], crs="EPSG:25832")

    result = _convert(
        tmp_parquet_file,
        crs,
        geometries=geometries.to_crs(crs).tolist(),
        **_missing(),
    )

    assert result["metrics:perimeter"].tolist() == pytest.approx([480, 400], rel=1e-3)


def test_without_a_perimeter_column_none_is_added(tmp_parquet_file):
    result = _convert(tmp_parquet_file, "EPSG:25832")

    assert "metrics:perimeter" not in result.columns


def test_a_mapped_column_the_source_lacks_is_not_added(tmp_parquet_file):
    result = _convert(tmp_parquet_file, "EPSG:25832", columns={"umfang": "metrics:perimeter"})

    assert "metrics:perimeter" not in result.columns


def test_opting_out_keeps_the_source_values(tmp_parquet_file):
    result = _convert(tmp_parquet_file, "EPSG:25832", **_missing(perimeter_calculate_missing=False))

    assert result["metrics:perimeter"].iloc[0] == 0
    assert pd.isna(result["metrics:perimeter"].iloc[1])


def test_without_a_crs_the_perimeter_is_not_measured(tmp_parquet_file):
    result = _convert(tmp_parquet_file, crs=None, **_missing())

    assert result["metrics:perimeter"].iloc[0] == 0
