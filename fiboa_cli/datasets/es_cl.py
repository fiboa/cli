import os
import re

import requests

from .es_base import ESBaseConverter

regex = re.compile(r"\d+_(RECFE|BURGOS).*\.shp$")


class ESCLConverter(ESBaseConverter):
    id = "es_cl"
    short_name = "Spain Castilla y León"
    title = "Spain Castile and León Crop fields"
    description = """
Official SIGPAC land plans for the years 2019 to 2026.

Source: SIGPAC (FEGA) database. The Land Consolidation Replacement Farms are included,
not updated in the SIGPAC published in the Viewer.
Data manager: Ministry of Agriculture, Fisheries and Food.
Data provided by: Department of Agriculture, Livestock and Rural Development. Regional Government of Castile and Leon.
Free use of the data is permitted, but commercial exploitation is prohibited.
    """
    provider = "Junta de Castilla y León <https://datos.jcyl.es/web/jcyl/set/es/sector-publico/sigpac/1284212629849>"
    license = "CC-NC: Free use of the data is permitted, but commercial exploitation is prohibited <http://ftp.itacyl.es/cartografia/LICENCIA-IGCYL-NC-2012.pdf>"

    columns = {
        # DN_OID is 0 in every row of every province; C_REFREC is SIGPAC's own
        # 23-character recinto reference (province, municipality, agregado, zona,
        # polígono, parcela, recinto), which identifies the field and follows it
        # across editions.
        "C_REFREC": "id",
        "geometry": "geometry",
        "USO_SIGPAC": "crop:code",
        "crop:name": "crop:name",
        "crop:name_en": "crop:name_en",
    }
    use_code_attribute = "USO_SIGPAC"
    variants = {str(year): str(year) for year in range(2026, 2019 - 1, -1)}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # a few recintos carry no reference
        self.column_filters["C_REFREC"] = lambda col: col.notna()

    def download_files(self, uris, cache_folder=None):
        # every campaign names its archives by province alone
        if cache_folder:
            cache_folder = os.path.join(cache_folder, self.variant)
        paths = super().download_files(uris, cache_folder)
        new = []
        for path, uri in paths:
            directory = os.path.dirname(path)
            # the 2025 archives nest the shapefiles in a province folder
            ps = [
                os.path.join(root, z)
                for root, _, files in os.walk(directory)
                for z in files
                if regex.search(z)
            ]
            assert len(ps), f"Missing matching shapefile in {directory}"
            for p in ps:
                new.append((p, uri))
        return new

    def get_urls(self):
        base = f"https://ftp.itacyl.es/cartografia/05_SIGPAC/{self.variant}_ETRS89/Parcelario_SIGPAC_CyL_Provincias/"
        response = requests.get(base)
        assert response.status_code == 200, f"Error getting urls {response}\n{response.content}"
        uris = {
            f"{base}{g}": ["replaceme.zip"] for g in re.findall(r'href="(\w+.zip)"', response.text)
        }
        return uris
