import re

import pandas as pd
from vecorel_cli.conversion.admin import AdminConverterMixin

from ..conversion.fiboa_converter import FiboaBaseConverter
from .commons.hcat import AddHCATMixin

BASE = "https://data.slovensko.sk/download?id={}&blocksize=0"
# "Hranice užívania <year> shp" on data.slovensko.sk; 2016 and 2017 are 7-Zip archives.
ITEMS = {
    2026: "5a88fa63-04d7-4496-93ce-796f553a6478",
    2025: "56f934e9-3c6b-48c6-9115-cac418b4bb41",
    2024: "16daebac-f974-4002-81ee-053e10d1e2a3",
    2023: "f90f29e6-e222-432e-a4ef-c97cc1c5fb61",
    2022: "68f005a1-49d3-47ac-9717-a533c3a0508e",
    2021: "97d82440-b904-4671-8a24-2dc5b13a61f5",
    2020: "adc9765b-6ce4-43b2-9d31-263a740dd779",
    2019: "b0b42cfc-7605-4fb9-82db-fee913d09230",
    2018: "a6773bee-ec27-4626-b5fb-8bbfc7765cee",
}


# The crop table's name for a parcel with no declared crop
NO_CROP = "None"


class Converter(AdminConverterMixin, AddHCATMixin, FiboaBaseConverter):
    variants = {str(year): {BASE.format(item): ["**/*.shp"]} for year, item in ITEMS.items()}
    id = "sk"
    short_name = "Slovakia"
    title = "Slovakia Agricultural Land Identification System"
    description = """
Systém identifikácie poľnohospodárskych pozemkov (LPIS)

LPIS is an agricultural land identification system. It represents the vector boundaries of agricultural land
and carries information about the unique code, acreage, culture/land use, etc., which is used as a reference
for farmers' applications, for administrative and cross-checks, on-site checks and also checks using remote
sensing methods.

Dataset Hranice užívania contains the use declared by applicants for direct support.
    """
    provider = "Pôdohospodárska platobná agentúra <https://www.apa.sk>"
    license = "CC0-1.0"  # "Open Data"
    hcat_mapping_csv = "https://fiboa.org/code/sk/sk.csv"
    # KODKD is the LPIS block code, shared by several fields and sometimes empty;
    # the row index is the field id and the code is kept as block_id.
    columns = {
        "geometry": "geometry",
        "KODKD": "block_id",
        # the source has no crop code; the code list is keyed on the crop name
        "PLODINA": ["crop:name", "crop:code"],
        "KULTURA_NA": "crop_group",
        "LOKALITA_N": "municipality",
        "VYMERA": "metrics:area",
    }
    # 2018 names the block and area columns differently; up to 2021 and in 2025 the crop is PLODINA_NA.
    OLD_SCHEMA = {"KDIEL": "KODKD", "VYMERA_KD": "VYMERA", "PLODINA_NA": "PLODINA"}
    column_migrations = {
        # The register writes a no-break space in the grassland names, the crop table does not.
        # Parcels with no declared crop take the table's "None" (not_known_and_other), as the
        # crop extension requires a code.
        "PLODINA": lambda col: col.map(normalize).replace("", pd.NA).fillna(NO_CROP),
    }
    missing_schemas = {
        "properties": {
            "block_id": {"type": "string"},
            "crop_group": {"type": "string"},
            "municipality": {"type": "string"},
        }
    }

    def migrate(self, gdf):
        return super().migrate(gdf.rename(columns=self.OLD_SCHEMA))

    def get_hcat_mapping(self):
        mapping = super().get_hcat_mapping()
        for row in mapping:
            row["original_name"] = normalize(row["original_name"])
        return mapping


def normalize(value: object) -> object:
    if not isinstance(value, str):
        return value
    return re.sub(r"\s+", " ", value.replace("\xa0", " ")).strip()
