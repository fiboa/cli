from vecorel_cli.conversion.admin import AdminConverterMixin

from ..conversion.fiboa_converter import FiboaBaseConverter
from .commons.hcat import AddHCATMixin

base = "https://www.apprrr.hr/wp-content/uploads/nipp"


class Converter(AdminConverterMixin, AddHCATMixin, FiboaBaseConverter):
    # The year-end archives; the weekly land_parcels.gpkg needs agreements with APPRRR
    variants = {str(y): f"{base}/arkod_31_12_{y}.gpkg" for y in range(2025, 2010, -1)}
    id = "hr"
    short_name = "Croatia"
    title = "Croatian Field Boundaries"
    description = """
Field boundary data for Croatia, provided as part of national agricultural datasets.

This dataset contains spatial data related to agricultural land use in Croatia, including ARKOD parcel information,
environmentally sensitive areas, High Nature Value Grasslands, protective buffer strips around watercourses, and vineyard
classifications. The data is crucial for managing agricultural activities, ensuring compliance with environmental regulations,
and supporting sustainable land use practices.
    """

    provider = "Agencija za plaćanja u poljoprivredi, ribarstvu i ruralnom razvoju <https://www.apprrr.hr/prostorni-podaci-servisi/>"

    attribution = (
        "copyright © 2024. Agencija za plaćanja u poljoprivredi, ribarstvu i ruralnom razvoju"
    )

    # The NIPP records of the 2011-2025 archives (e.g. http://registri.nipp.hr/izvori/393 for 2011):
    # "Nema uvjeta za pristup i korištenje"
    license = "No conditions apply <http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply>"
    column_migrations = {"land_use_id": lambda col: col.astype(int)}

    columns = {
        "id": "id",
        "land_use_id": "crop:code",
        "area": "metrics:area",
        "geometry": "geometry",
        "home_name": "home_name",
        "perim": "metrics:perimeter",
        "slope": "slope",
        "z_avg": "height",
        "eligibility_coef": "eligibility_coef",
        "mines_status": "mines_status",
        "mines_year_removed": "mines_year_removed",
        "water_protect_zone": "water_protect_zone",
        "natura2000": "natura2000",
        "natura2000_ok": "natura2000_ok",
        "natura2000_pop": "natura2000_pop",
        "natura2000_povs": "natura2000_povs",
        "anc": "anc",
        "anc_area": "anc_area",
        "rp": "rp",
        "sanitary_protection_zone": "sanitary_protection_zone",
        "tvpv": "tvpv",
        "ot_nat": "ot_nat",
        "ot_nat_area": "ot_nat_area",
        "irrigation": "irrigation",
        "irrigation_source": "irrigation_source",
        "irrigation_type": "irrigation_type",
        "jpaid": "jpaid",
    }

    hcat_mapping_csv = "hr_2020.csv"

    missing_schemas = {
        # The editions carry different subsets
        "properties": {
            "land_use_id": {"type": "integer"},
            "home_name": {"type": "string"},
            "slope": {"type": "double"},
            "height": {"type": "double"},
            "eligibility_coef": {"type": "double"},
            "mines_status": {"type": "string", "enum": ["N", "M", "R"]},
            "mines_year_removed": {"type": "int32"},
            "water_protect_zone": {"type": "string"},
            "natura2000": {"type": "double"},
            "natura2000_ok": {"type": "string"},
            "natura2000_pop": {"type": "double"},
            "natura2000_povs": {"type": "double"},
            "anc": {"type": "int32"},
            "anc_area": {"type": "double"},
            "rp": {"type": "int32"},
            "sanitary_protection_zone": {"type": "string"},
            "tvpv": {"type": "int32"},
            "ot_nat": {"type": "int32"},
            "ot_nat_area": {"type": "double"},
            "irrigation": {"type": "int32"},
            "irrigation_source": {"type": "int32"},
            "irrigation_type": {"type": "int32"},
            "jpaid": {"type": "string"},
        },
    }

    area_is_in_ha = False

    ARCHIVE_CRS = "EPSG:3765"
    # GDAL's names for the GeoPackage srs_id 0 and -1, which the archives set
    UNDEFINED_CRS = ("Undefined geographic SRS", "Undefined Cartesian SRS")

    def migrate(self, gdf):
        if gdf.crs is None or gdf.crs.name in self.UNDEFINED_CRS:
            # Those metres would reach the STAC extent as degrees. A CRS that
            # is declared is trusted, EPSG or not.
            gdf = gdf.set_crs(self.ARCHIVE_CRS, allow_override=True)

        # The dated archives carry ARKOD's own parcel id, unique per edition;
        # only the weekly land_parcels.gpkg (given with -i) has none.
        if "id" not in gdf.columns:
            gdf["id"] = gdf.index

        # A few valid polygons have a perim of 0 (parcel 2906262 in 2012-2017, two
        # more in 2012), which metrics:perimeter does not allow: measure them instead.
        if "perim" in gdf.columns:
            zero = gdf["perim"] <= 0
            if zero.any():
                measured = gdf.geometry[zero].to_crs(self.ARCHIVE_CRS).length
                gdf.loc[zero, "perim"] = measured
        return super().migrate(gdf)
