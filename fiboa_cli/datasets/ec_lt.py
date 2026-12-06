from ..conversion.fiboa_converter import FiboaBaseConverter
from .commons.ec import EuroCropsConverterMixin
from .commons.encoding import repair_cp1257


class Converter(EuroCropsConverterMixin, FiboaBaseConverter):
    area_is_in_ha = False
    hcat_mapping_csv = "https://fiboa.org/code/lt/lt_2021.csv"
    ec_year = 2021
    hcat_columns = {
        "hcat:name_en": "hcat:name_en",
        "hcat:name": "hcat:name",
        "hcat:code": "hcat:code",
    }
    sources = {"https://zenodo.org/records/6868143/files/LT_2021.zip": ["LT/LT_2021_EC.shp"]}

    id = "ec_lt"
    short_name = "Lithuania"
    title = "Field boundaries for Lithuania"
    description = """
Collection of data on agricultural land and crop areas, cultivated crops in the territory of the Republic of Lithuania.

The download service is a set of personalized spatial data of agricultural land and crop areas, cultivated crops. The service provides object geometry with descriptive (attributive) data.
    """
    # the owner in the geoportal.lt record; the Construction Sector Development Agency is its metadata contact
    provider = "Nacionalinė mokėjimo agentūra prie Žemės ūkio ministerijos <https://www.nma.lt>"
    attribution = "Nacionalinė mokėjimo agentūra prie Žemės ūkio ministerijos"

    columns = {
        "NMA_ID": "claimant_id",
        "GRUPE": ["crop:name", "crop:code"],  # the code list is keyed on the name
        "Shape_Leng": "metrics:perimeter",
        "Shape_Area": "metrics:area",
        "geometry": "geometry",
    }
    column_additions = {"determination:datetime": "2021-10-08T00:00:00Z"}
    # The groups that are crops; the rest is grassland, forest, ditches,
    # wetlands, fallow and other land cover.
    CROP_GROUPS = [
        "Daržovės",
        "Grikiai",
        "Ankštiniai javai",
        "Avižos",
        "Žieminiai javai",
        "Vasariniai javai",
        "Cukriniai runkeliai",
        "Uogynai",
        "Kukurūzai",
    ]
    column_filters = {"GRUPE": lambda col: (col.isin(Converter.CROP_GROUPS), False)}

    def migrate(self, gdf):
        # The DBF's .cpg says UTF-8, but its names are CP1257 decoded as Latin-1
        # (`Þieminiai javai`). Repaired here, before column_filters match them.
        if "GRUPE" in gdf.columns:
            gdf["GRUPE"] = gdf["GRUPE"].map(repair_cp1257)
        return super().migrate(gdf)

    missing_schemas = {"properties": {"claimant_id": {"type": "int64"}}}
