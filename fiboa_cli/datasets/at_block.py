from vecorel_cli.conversion.admin import AdminConverterMixin

from fiboa_cli.conversion.fiboa_converter import FiboaBaseConverter

BASE = "https://inspire.lfrz.gv.at/009501/ds/"
# the last edition of each year
EDITIONS = ("2026-1", "2025-2", "2024-2", "2023-2", "2022-2") + tuple(
    str(year) for year in range(2021, 2014, -1)
)


class Converter(AdminConverterMixin, FiboaBaseConverter):
    variants = {
        edition[:4]: {f"{BASE}inspire_referenzen_{edition}_polygon.gpkg.zip": ["*.gpkg"]}
        for edition in EDITIONS
    }
    id = "at_block"
    country = "AT"
    short_name = "Austria (blocks)"
    title = "Field blocks for Austria"
    description = """
**Field boundaries for Austria - INVEKOS Referenzen Österreich.**

The layer includes all reference parcels ("Referenzparzellen") defined by the paying agency Agrarmarkt Austria and recorded landscape elements (landscape element layers) within the meaning of Art. 5 of Regulation (EU) No. 640/2014 and Regulation of the competent federal ministry with horizontal rules for the area of the Common Agricultural Policy (Horizontal CAP Regulation) StF: Federal Law Gazette II No. 100/2015.

Reference parcel: is the physical block that can be clearly delimited from the outside (e.g. forest, roads, water bodies) and is formed by contiguous agricultural areas that are recognizable in nature.
    """
    provider = "Agrarmarkt Austria <https://geometadatensuche.inspire.gv.at/metadatensuche/inspire/api/records/9db8a0c3-e92a-4df4-9d55-8210e326a7ed>"
    license = "CC-BY-4.0"
    columns = {
        "geometry": "geometry",
        "RFL_ID": "id",
        "REF_ART": "ref_art",
        "BRUTTOFLAECHE_HA": "metrics:area",
        "INSPIRE_ID": "inspire:id",
        "REF_ART_BEZEICHNUNG": "ref_art_bezeichnung",
        "REFERENZ_KENNUNG": "referenz_kennung",
        "FART_ID": "fart_id",
        "GEO_DATERF": "determination:datetime",
    }
    extensions = {"https://fiboa.org/inspire-extension/v0.3.0/schema.yaml"}
    missing_schemas = {
        "properties": {
            "ref_art": {"type": "string"},
            "ref_art_bezeichnung": {"type": "string"},
            "referenz_kennung": {"type": "uint64"},
            "fart_id": {"type": "uint32"},
        }
    }
