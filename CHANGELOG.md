# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/en/1.0.0/)
and this project adheres to [Semantic Versioning](http://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed
- Converters measure `metrics:perimeter` from the geometry for the rows where the source's perimeter is empty or 0 (`perimeter_calculate_missing = True`), in the source CRS or, where it distorts lengths, geodesically. Sources without a perimeter get none. Set `perimeter_calculate_missing = False` to opt out.

### Fixed
- BG: Read the ministry's renamed `Arable_Land_<year>` layers (the `Agricultural_Land_<year>` layers are gone) and publish `crop:code_list`, which the crop extension requires. 2023-2025 give the published rows; the service's 2021 and 2022 layers now hold about 16% fewer.
- DE-FUSION (and DE-FUSION-ML): Publish `crop:code_list`, which the crop extension requires, with the nine classes of the competition's documentation.
- DE-HE: The 2023 edition (and any without a land cover class) declares no crop extension, as it has no crop columns.
- HR: Parcels whose `perim` is 0 (one in 2012-2017, two more in 2012) get their perimeter measured from the geometry, so 2012-2017 pass validation.
- SK: Publish the crop name as `crop:code`, as the source has no code and the code list is keyed on the name. Parcels with no declared crop (2.5% of 2018, 0.2% of 2026) take the code list's `None` (HCAT `not_known_and_other`) instead of being left without a code.

## [v0.31.0] - 2026-12-08

### Added
- New editions: AT 2026, AT-BLOCK 2015-2020 and 2022-2026 (one variant per year; the default is 2026 instead of 2021), DE-NDS 2026, EE 2025, ES-AN 2026, ES-CL 2026, ES-VC 2025, FR 2025 and IE 2025.
- GLOCAB: Added the University of Maryland's hand-digitised GloCAB field boundaries (Brazil, Canada, Russia, Ukraine, USA), in one file with each region's mapping month (2016-2020) as the determination date, the `no_area` flag and the region's predominant crop.
- KE-ECAAS, ZM-ECAAS: Added the crop-cut farm polygons of Pula's Bird's-Eye project (ECAAS) for Kenya and Zambia, with the source's crop names, HCAT, planting and harvest dates, season, crop condition, intercropping, harvested weight and yield.
- NL: The 2005-2008 editions, which RVO no longer publishes, convert from a copy of their shapefiles (`--variant <year> -i "<zip>|<shapefile>"`), with fallow (`Braakland`) and the crops that have no category kept.
- WRI-TRAZO: Added the Trazo field boundaries hand-drawn by WRI and Arizona State University in 25 South American sampling regions (2020-2024), from WRI's original GeoPackages, with the region, its year as the determination date, the basemap the annotators used and a test/train split by region in `wri_trazo_ml`; polygons a source file holds twice are kept once. `wri_trazo_ml` also keeps land that the source annotates twice once, for ML use (overlapping regions, fields drawn twice, copies, subdivided parents and fields drawn inside another).

### Changed
- Updated vecorel-cli to 0.4.5:
  - A converter can list tables to join (e.g. a CSV) in `side_files` and read them with `read_side_file()`.
  - A converter can list the parts of a shapefile (`.shx`, `.dbf`, `.prj`, ...) in `sources` one by one.
  - Converters no longer fail on GeoJSON features without a top-level `id`.
  - Converted and merged files have a fixed column order (the order of the column mapping) and fixed collection metadata, instead of a random order that changed between runs.
  - `fiboa merge` no longer fails on schemas with different enums or limits: it joins them so that the data of every merged dataset stays valid, and only keeps a property required if every dataset requires it.
  - A converter can set `crs` to reproject sources in different CRS to one.
  - Writing no longer fails for date-times with more than millisecond precision; they are stored in milliseconds.
  - Downloads are cached in a subfolder per source folder, so that converters whose sources name their files alike in every year (ES-CL, ES-PV) no longer read another year from the cache. Existing caches are not reused.
- AT: The 2022 and 2025 editions convert from the second release of their year (`2022-2`, `2025-2`).
- BE-VLG: The 2025 edition converts from the extraction of 13 May 2026 instead of the provisional one of June 2025, and 2026 from the extraction of 1 October 2026, without its eleven parcels that declare no crop.
- ES-CL: Recintos without a SIGPAC reference (eleven in 2026) are left out.
- IE: `crop:code` is numbered from the HCAT table on fiboa.org, which has the crop names of 2025; the codes of the earlier names are unchanged.
- AI4SF: `determination:method` is `manual`: the fields were digitised by hand, not detected by a model.
- AI4SF-ML: The split table (`tiles_asia.gpkg`) is downloaded with the other sources; files given with `-i` need to include it.
- DE-MV: Adds `crop:name` and `crop:name_en` from the land use code list; `crop:code` takes the list's spelling (`Wa` instead of `WA`).
- EC-LV, EC-SI, ES, FR, IT-1, PT and SE: `crop:name` holds the source's original crop name next to each crop code where the source has codes only; `hcat:name_en` keeps the English translation.
- FR: The 2024 edition converts from RPG 4.0, which replaced the RPG 3.0 release IGN no longer publishes.
- HR: Adds 2025, and 2024 converts from the year-end archive like the other editions, instead of the weekly snapshot, which needs agreements with APPRRR; the license is "No conditions apply".
- IN-10K: The determination date is October 2020, the month of the imagery the fields were drawn on, not the release date; the shapefile is read without the record's archive, which also holds the model weights.
- IN-10K: The converters are called by their collection ids, `fiboa convert in_10k` and `fiboa convert in_10k_ml`, instead of `india_10k` and `india_10k_ml`.
- LACUNA: Reads the fields with the project's filtered label catalog: one labelling per site, each field dated by its basemap month, with the assignment class, the labeller and their quality scores.
- LACUNA: **Breaking:** `name` is now `site`, `land_type` is now `label_category`, `assignment_id` is an integer, and `image_date` is replaced by `determination:datetime` (the basemap month).
- RW-RWANDA: Reads the openly published polygons from Source Cooperative instead of requiring a manual download.
- ZA-FUSION: The crop codes are mapped to HCAT and carry a `crop:code_list`, so the output validates.

### Fixed
- The license test compares SPDX identifiers case-insensitively, so ids such as `GPL-2.0-or-later` pass.
- EuroCrops, EuroCrops V2 and Europe-LAND converters use the national provider alone, so that its link is valid, and credit the project in the attribution and description. EC-LT's provider is the National Paying Agency, the data's owner.
- BE-WAL: License is CC-BY-4.0, and SPW, which publishes the data, is the provider and attribution.
- DE-BB: Attribution is geobroker's source note.
- LV: License is CC0-1.0, per data.gov.lv.
- ES-CAT: Records whose geometry is more than twice their declared area are dropped; they hold copies of neighbouring parcels.
- HR: The archives' undefined GeoPackage CRS is read as Croatia TM (EPSG:3765), instead of being written out as an undefined geographic CRS around the projected coordinates.
- LT: Crop names are spelled correctly (`Žieminiai javai` instead of `Þieminiai javai`), and pulses (`Ankštiniai javai`) and wetlands (`Šlapynės`) map to HCAT3 instead of spring cereals and spinach.
- NL: Crop codes RVO gave a new crop (657, 1926, 1927, 1932-1935) get an `o` suffix in the editions before the new meaning (`1934o`); `crop:code` is always a string.
- PT: Crop codes that 2021 writes without leading zeros (`22`) and 2023's padded crop names and codes get their crop name and HCAT class.
- PT: 2018's crop names that lost their accented letters to `?` (`AGRI?O`) take the crop list's spelling (`AGRIÃO`).

## [v0.30.0] - 2026-10-30

### Added
- `fiboa create-stac-collection` describes the fiboa properties in `table:columns`.
- Added `FiboaDuckDBBaseConverter` for SQL-based conversion of large Parquet sources.
- Added support for supplementary HCAT/crop mappings via `hcat_mapping_supplements`.
- Added `get_hcat_mapping()` and `hcat_lookup()` to `AddHCATMixin` to load the HCAT mapping once and look up codes or names in it.
- Added support for Esri JSON output and server-side filters in REST converters.
- Added `WFSConverterMixin` for paged downloads from WFS layers.
- Added ML variants of converters (`ai4sf_ml`, `de_fusion_ml`, `india_10k_ml`, `rw_rwanda_ml`, `za_fusion_ml`) that publish each field's train/val/test split.
- Added `EuroCropsV2Mixin` and the converters `ec_at`, `ec_be_wal`, `ec_de_bb`, `ec_de_nrw` and `ec_es` for the editions of a national dataset that only the JRC's EuroCrops V2 still offers. They take the national converter's crop table and admin codes, so their output fits the national collection.
- AT: Added support for 2018 by extracting archives before reading.
- CA-PRAIRIES: Added the field boundaries the University of Saskatchewan derived for Alberta, Saskatchewan and Manitoba from Sentinel-2 imagery of 2021-2024.
- CH:
  - Added converters for every canton with standalone data (`ch_<canton>`) on a shared `CHBaseConverter`, each with the canton's own licence and attribution; Basel-Stadt is represented by the Basel-Landschaft data.
  - `ch_zh` (2017–2025), `ch_ge` (2017–2026) and `ch_sz` (2022–2025) read the cantons' own archives; the cantons that require registration or approval convert an exported file with `-i`.
  - The federal usage code (`lnf_code`) is published as `crop:code`, and HCAT is mapped by it (`code/ch/lnf_code.csv`).
- DE-BW: Added Baden-Württemberg reference parcels converter.
- DE-BY: Added Bavaria field boundaries converter.
- DE-BY-BLOCK: Added Bavaria field-block converter.
- DE-FUSION: Added Brandenburg converter based on the ESA Fusion Competition dataset.
- DE-HE: Added Hesse reference parcels converter.
- DE-SL-BLOCK: Added Saarland field-block converter.
- DE-ST: Added Saxony-Anhalt field-block converter.
- DE-THUENEN: Added the Thünen Institute's crop type maps of Germany, 2017-2021, with field boundaries inferred from Sentinel-1, Sentinel-2 and Landsat imagery.
- EC-FR: Added the French editions 2015, 2016 and 2018 from EuroCrops V2 (CC-BY-4.0).
- ES: Added Spain-wide converter based on FEGA 2025+.
- IE-LPIS: Added DAFM's Anonymous LPIS parcels for 2017-2022 and 2025.
- IT-1: Added Tuscany converter based on EuroCrops v2.
- IT-BZ: Added South Tyrol converter.
- LT-KZS: Added Lithuania KŽS reference parcels converter.
- PL:
  - Added `pl` with campaigns 2025 and 2026 from ARiMR's declared-crop dataset.
  - Added `pl_block` with Poland LPIS maximum eligible area parcels from ARiMR.
- RW-RWANDA: Added Rwanda converter based on the NASA Harvest field-boundary competition dataset.
- ZA-FUSION: Added South Africa converter based on the ESA Fusion Competition dataset.

### Changed
- Updated `aiohttp` to support Zenodo responses that include both returned `Content-Type` headers.
- Improved geometry axis handling so generated bounding boxes keep x/y order consistent in output.
- Updated vecorel-cli to 0.4.2:
  - **Breaking:** `fiboa merge` keeps all properties by default (`--include`/`--exclude` restrict them), fails if the merged file would be invalid (`--no-strict` warns instead), and refuses datasets with different specification or extension versions.
  - A converter can set `request_headers` for its downloads, e.g. a browser User-Agent.
  - A converter can convert each source on its own and merge the parts (`PerFileConverterMixin`), for sources that do not fit into memory together.
  - The DuckDB converter downloads archives and other sources it cannot read in place also without a cache, and no longer turns `key=value` folders in a path into columns.
  - GeoParquet files under 250,000 rows get at least ten row groups, so a reader can skip by area.
  - `create-stac-collection` takes the bbox from the geometries, in EPSG:4326.
  - HTTP downloads no longer fail after 5 minutes.
  - `--compression none` no longer fails in DuckDB-based conversions and merges.
- REST converters download much faster from large layers and retry when a service answers with intermittent errors.
- Converters no longer split multi-part geometries into one row per polygon: fields keep the geometry modeling of the source (Polygon or MultiPolygon), the source-published area and perimeter, and one id per source feature. Use `fiboa improve --explode-geometries` when single polygons are needed.
- Converters whose variants are years (1900-2100) now fill `determination:datetime` from the selected year unless they provide a determination date themselves.
- Converters now publish `metrics:area` by default (`area_calculate_missing = True`, #277): measured from the geometry for every row if the source has no area, and for the rows where it is empty or 0 otherwise. Set `area_calculate_missing = False` to opt out.
- Renamed the HCAT mapping attributes of `AddHCATMixin`, as they work with any HCAT mapping, not only EuroCrops: the `ec_mapping*` attributes use the `hcat_mapping*` prefix now. The helpers `load_ec_mapping()` and `ec_url()` are now `load_hcat_mapping()` and `hcat_mapping_url()` in `fiboa_cli.datasets.commons.hcat`; the copies in `fiboa_cli.datasets.commons.ec` were removed.
- BE-VLG: Extended editions to 2018-2026 and aligned determination dates with the selected campaign year.
- BR-CONAB: Reads the 29 mappings from the portal's new download URLs; ids no longer carry the file's upload timestamp, and polygons under 100 m² (digitising slivers, a fifth of Minas Gerais coffee) are left out.
- CZ: Extended year coverage, including GPZ_DP editions (2019-2022), and added 2026 nested-archive support.
- DE-SH: Extended support to editions 2023, 2025 and 2026.
- DK: Editions now cover 2008-2026. The 2008 and 2009 editions are published without the crop and HCAT extensions because the source has no crop columns.
- EC-BE-VLG: Reads the Flemish editions 2008-2017 from EuroCrops V2 instead of the 2021 EuroCrops V1 file, which the national `be_vlg` covers; buildings are left out.
- EC-EE: Reads 2015 from EuroCrops V2 instead of 2021 from EuroCrops V1, which the national `ee` covers.
- ES:
  - ES regions based on SIGPAC now publish `hcat:code` from land-use mapping.
  - ES-AR now reads municipality SIGPAC sources listed by IDEAragon.
  - ES-CB now covers editions 2010-2025.
  - ES-CL now declares its editions (2019-2025) as variants.
  - ES-GA now supports editions 2014-2026.
  - ES-IB now covers editions 2022-2026, reading the current and the historic SIGPAC services.
- FI: Editions are now available by year (2020-2025).
- FR: Editions now cover 2017-2024, mapped through one shared crop code list (https://fiboa.org/code/fr/fr.csv).
- HR: Editions now cover 2011-2024.
- IT-1: Reads the JRC's newest EuroCrops V2 release (`gpqtv202`).
- JP: Reads MAFF's own Fude Polygon downloads instead of Pacific Spatial's copy, which adds the 2025 and 2026 editions.
- LV:
  - Editions now cover 2015-2025 from yearly data.gov.lv releases.
  - `block_id` is published from the field-block identifier and `crop:name` comes from the official code list.
  - The merged code list at https://fiboa.org/code/lv/lv.csv now includes the 34 post-2021 added codes.
  - URL discovery now requires all nine regional GeoPackages to avoid partial campaign publication.
- NL: Extended BRP coverage to 2009-2026 and moved to the newer PDOK source.
- PT: Editions now cover 2017-2025.
  - 2025 follows the edition's schema and unit changes.
  - 2020-2022 merge the regional files, which come in four projections; 2020 and 2021 join the crop code from a separate table.
  - 2017-2019 publish the crop as a Portuguese name, which is resolved to a code through pt.csv and kept as `crop:name`.
  - Perimeters are measured in each feature's UTM zone.
- SE: Editions now cover 2015-2025 from the yearly WFS filter.
- SI: Extended editions back to 2019.
- SK: Editions now cover 2018-2026 from the per-campaign datasets on data.slovensko.sk.
- US-CA SCM:
  - Editions now cover 2014, 2016 and 2018-2024 (2024 provisional), from the current portal URLs.
  - The crop is `MAIN_CROP` from 2019, the main-season `CROPTYP2` in 2016 and 2018, and in 2014 a name mapped to its code through `us_ca_scm_2014.csv`.
  - The urban mask (`U`, `****`), urban landscape (`UL2`) and riparian vegetation (`NR`) are left out: they are not fields.
  - The provider is the California Department of Water Resources; `determination:datetime` is 1 July of the edition year.
- US-CSB: Editions now cover 2017-2024.

### Removed
- Removed `fiboa publish`. Datasets are published as a Portolan catalog; the README describes the steps.
- CH: Removed the national `ch` converter, whose single licence could not cover the cantons' differing terms; the canton converters replace it, and a Swiss file is `fiboa merge` of their outputs.

### Fixed
- Added HCAT spelling fixes via `hcat_mapping_supplements` for DE-BB, DE-NDS and EC-SI.
- Declared the `beautifulsoup4` dependency used by ES-PV and ES-VC.
- REST converters:
  - Downloaded data cached for one dataset, edition or service is no longer served for another. Previously cached downloads are fetched again once.
  - Error responses and interrupted downloads are no longer cached.
  - Layers that join several tables (some ES-CB and ES-IB editions) are now filtered and paged correctly, and their column names no longer carry table prefixes.
  - Service metadata and every page are now retried when the service fails (a 5xx error, a timeout or a dropped connection), instead of one failure ending the run. Requests the service rejects (4xx) are not retried.
  - Requests time out after 3 minutes, so a hung connection is retried instead of blocking the run.
  - A cached page that cannot be read is fetched again instead of ending the run.
  - The key field of a joined layer is read from the layer's metadata, which ES-IB answers where it refuses a query.
- `metrics:area` measured from the geometry is now correct in CRSs that are in metres but not equal-area, such as Web Mercator: they are reprojected to an equal-area CRS first. Source areas in hectares are converted to m² also where missing values are filled in, and empty values are filled in, not only 0. Invalid geometries are repaired before they are measured, as they are for the output, so that e.g. a self-intersecting polygon no longer gets an area of 0.
- Converters no longer publish duplicate `id`s (#282): row-numbered ids count over all source files instead of restarting per file, and ids the source repeats get a `~<n>` suffix.
- Rows missing `crop:code` are now dropped with a warning (and an error threshold), instead of failing whole conversions.
- The HCAT mapping, the German IACS crop names and `metrics:area` now use the columns returned by an overridden `get_columns()` instead of the declared `columns`.
- BR-CONAB: `metrics:area` falls back to the `Hectares` column where `area_ha` is empty.
- DE-BB:
  - Excluded NBF ineligible patches with empty crop code.
  - Fixed source encoding and FLIK handling.
  - Landscape elements (hedges, tree rows, copses, wetlands) are left out, and codes under 100, such as the eco-scheme areas, now map to HCAT; they come zero-padded in the source.
- DE-MV: The field block WFS is read in pages, so all field blocks are converted instead of the first 20,000.
- DE-NDS: Added stable collection IDs where missing.
- DE-NRW: The INSPIRE id is now read from the source, as the declared INSPIRE extension requires.
- DE-SAX:
  - Updated to current available archive campaign.
  - The title says it holds field blocks.
- DE-SL:
  - Fixed parser issues with scientific notation in area values.
  - Restored full paging coverage and area derivation for complete output.
- DE-TH: A field block without an area last year has an empty `area_last_year` instead of 0, which the schema rejects.
- DK:
  - IDs are now derived from `Journalnr` and `Marknr` together (or the row number in editions without either), because `Marknr` alone repeats across holdings.
  - Missing crop codes are kept empty instead of being filled with the undefined code 0.
- EC-LT, EC-LV, EC-SI: `crop:code` and `crop:code_list`, which the crop extension requires, are now written; EC-SI leaves out the parcels without a crop.
- EC-LT:
  - Fixed Lithuanian crop-name decoding and parcel identifier handling.
  - `determination:datetime` is now published; it was declared under a name the converter does not read.
- EC-LV: Relaxed requirements to match fields present in source data.
- EC-NL-CROP: HCAT mappings for iris, Jerusalem artichoke and parsley now match the taxonomy.
- EC-SI: Relaxed requirements to match fields present in source data.
- EE:
  - Published valid crop code, land-use class and stable parcel identifier; cache files are now campaign-specific.
  - Parcels that declare no crop are left out.
- ES:
  - ES-AN now uses the correct land-use column and campaign-based determination date.
  - ES-CAT and ES-CN now map crop codes to HCAT with the extended mapping table.
  - ES-CB now derives determination date from the campaign.
  - ES-CB now ships Cantabria's own licence instead of CC-BY-NC, with the province as provider.
  - ES-CL now reads the HTTPS source and 2025 province subfolders.
  - ES-CM now uses the campaign-specific SIGPAC service and schema.
  - ES-CN now keeps distinct island records and correct region metadata.
  - ES-EX and ES-NC now read FEGA national recinto releases (2025, 2026) because the regional portals are unavailable.
  - ES-IB now names the Balearic government as provider instead of Navarra's.
  - ES-MD now finds `RECINTO.shp` regardless of archive folder layout.
- Europe-LAND: Empty source crop codes now fall back to crop names (for example LT 2024).
- FR:
  - Crop codes introduced after the 2018 EuroCrops table (for example JAC, the most common code of 2024) now map to HCAT; 7.50% of the 2024 fields were unmapped before.
  - `id` is the RPG parcel id plus a part number where it repeats (multipart splits, reissued ids); the source value is kept as `parcel_id`.
- IE: Uses stable feature IDs and publishes computed `metrics:area` when missing from source.
- JP: Uses campaign-specific determination dates.
- LT: Updated to Europe-LAND v1.3 with 2025 coverage.
- SK: Fixed edition selection, crop-name matching and block/id handling across campaigns.

## [v0.21.0] - 2026-02-16

- Update vecorel-cli
- Make the library better usable as a Python library
- Add support for Python 3.14, remove support for Python 3.10
- Support HCAT mapping CSV files without crop_code
- Split Germany BB and NDS in block dataset and crop fields
- Fix the column additions of the determination fields in the AI4SF converter
- Add HCAT to datasets where possible
- Updated years & variants for at_crop, be_vlg, es_an, es_cl, es_pv, ie, pt, se
- Extend create_stac, include include fiboa data
- Publish command; skip hidden files, generate better texts
- Fix to vecorel: converter.license and provider should be string
- Added a Dockerfile to simplify working with fiboa
- Command `fiboa publish` to automate source coop publication process
  - Run the converter to get the parquet file
  - Validate parquet file
  - Check for README.md, if missing generates one based on data-survey (if available) and converter
  - Check for LICENSE.txt, if missing generate one based on the converter file
  - Generate pmtiles file
  - Check AWS-environment vars
  - Synchronize parquet + pmtiles + README/LICENSE to source coop repo
- Check for license validity, either SPDX string or custom with url
- Seperate concerns for HCAT utility classes:
  - AddHCATMixin assures hcat-extension validity and csv-based data-conversion if required
  - EuroCropsConverterMixin is a BaseClass for EuroCrops-provided datasets
  - EuroLandBaseConverter is a BaseClass for Euroland-provided datasets
- Avoid base property schema override
- Add Converter for Bulgaria
- Remove unintended CommonMark formatting (indentation) from descriptions in converters
- Fibo improve command:
  - Upgrades from fiboa-0.2 if required
  - Adds HCAT if specified
- Various minor bug fixes

## [v0.20.3] - 2025-09-13

- Update vecorel-cli to solve issues with resolving schemas

## [v0.20.2] - 2025-08-29

- Reimplementation tests and CI
- Update extensions namespace to fiboa.org, use vecorel schemas
- Calibrate ha and m2 calculation in converters
- Adapt `create-stac-collection` to fiboa

## [v0.20.1] - 2025-08-27

- Reimplementation some modules (e.g. converters)
- Upgrade vecorel-cli dependency

## [v0.20.0] - 2025-08-25

- Reimplementation based on vecorel-cli
- Upgrade to support fiboa >= 0.3
- Removed support for fiboa < 0.3

## [v0.11.0] - 2025-08-25

### Added

- Converter for JECAM datasets
- Converter for Romania, based on LandCover dataset
- Converter for Brasil CONAB fields collection
- Converter for India 10k dataset

### Changed

- Improve Converter template.py usability
- Check proper 2-letter country-id for admin-extension
- Replace BaseConverter.source_variants by years

### Removed

- Remove functionality for function based converters

## [v0.10.0] - 2025-03-11

### Added

- Converter for Austrian crop fields
- Converters for Spain: Aragon, Andalusia, Balearic Islands, Basque Country, Catalonia, Cantabria, Castilla y León, Castilla-La Mancha, Canary Islands, Extremadura, Galicia, Madrid, Navarra, Valencia
- Use ruff format + linting for a uniform code style

### Changed

- Refactored converters to use a class-based approach
- Start to use `https://fiboa.org/code/` prefixed codes for our own code lists
- Use only unix line-endings in source files
- Use set instead of list for Converter.extensions
- Converted datasets are hilbert-curve sorted

## [v0.9.0] - 2025-01-07

### Added

- Command `fiboa improve` with helpers to
  - change the CRS
  - change the GeoParquet version and compression
  - fill missing perimeter/area values
  - fix invalid geometries
  - rename columns
- Converter for Lithuania (EuroCrops)
- Converter for Slovenia
- Converter for Slovakia
- Converter for Switzerland
- Converter for Czech
- Converter for US Department of Agriculture Crop Sequence Boundaries
- Converter for California (US) Statewide Crop Mapping
- Converter for Latvia (from original source)
- Converter for Japan, currently based on supplied (non-fiboa) parquet files
- Many converters implement the admin extension
- `fiboa convert`: New parameter `--original-geometries` / `-og` to keep the original geometries

### Changed

- `fiboa convert`:
  - Writes custom schemas to collection metadata
  - Geometries are made valid using GeoPanda's `make_valid` method by default
  - MultiPolygons are converted to Polygons by default
- `fiboa validate` uses custom schemas for validation
- `fiboa merge` keeps custom schemas when needed
- Extended converter for Croatia; with crop_code and crop_name
- Many converters implement the admin extension

### Removed

- `fiboa convert`: Removed the explicit parameter `explode_multipolygon` from the converter

### Fixed

- Fix converter for Estland to use the id `ec_ee` instead of `ec_es`
- Assure tests don't download external sources

## [v0.8.0] - 2024-11-12

### Added

- Merge command: `fiboa merge`
- Converter for Croatia
- Converter for Germany, Mecklenburg-Western Pomerania
- Converter for Germany, Saarland
- Converter for Germany, Saxony
- Converter for Estonia (EuroCrops)
- Converter for Sweden
- Converter for Luxembourg
- Converter for Ireland
- Converter for Lacuna Labels (A region-wide, multi-year set of crop field boundary labels for Africa)
- Require changelogs for Pull Requests

### Changed

- `fiboa convert`: Default compression changed from `zstd` to `brotli`
- The default row group size of exported parquet files was changed from ~1.000.000 to 25.000

### Fixed

- Datatype conversion from pandas to pyarrow fixed

## [v0.7.0] - 2024-08-24

### Added

- Converter for Luís Eduardo Magalhães (LEM) and other municipalities in the west of Bahia state, Brazil (`br_ba_lem`)
- Converter for Denmark (`dk`)
- Additional converters for EuroCrops datasets: `ec_be_vlg`, `ec_nl_crop`
- New parameter `--geoparquet1` to generate GeoParquet 1.0 without bbox column instead of GeoParquet 1.1 with bbox column

### Changed

- CLI creates GeoParquet 1.1 with bbox column by default
- The function signature in the `convert` function of the converters has changed to a simpler more future-proof variant.
- The EuroCrops converters extend the original converters

### Fixed

- `fiboa convert`: Create output folder if it doesn't exist
- Strip whitespaces/newlines from created STAC collections
- `fiboa create-geojson`: Don't write FeatureCollections to folder if a filename is given

## [v0.6.0] - 2024-07-25

### Added

- Added a `SHORT_NAME` variable to the converter template
- Added a `FILE_MIGRATION` variable to the converter template for per-file migrations
- Added a `LAYER_FILTER` variable to the converter template for loading specific layers from a file
- Added `-i` parameter to specify input files for converters
- `fiboa converters` output can be customized with options `-p`, `-s` and `-v`.
- `fiboa convert` reads JSON file with custom logic, which allows to access nested objects through dot notation
- Converter for Slovenia via EuroCrops (`ec_lv`)
- Converter for Planet's Automated Field Boundary (`planet_afb`)
- Converter for Portugal (`pt`)
- Converter for Varda FieldID (`varda`)
- Converter for DigiFarm (`digifarm`)
- Converter for AI4SmallFarms in Cambodia and Vietnam (`ai4sf`)
- Further tests

### Changed

- The `BBOX` is optional in the converter template as it will be computed automatically from the data.
- The `PROVIDER_NAME` and `PROVIDER_URL` variables in the converter template were replaced by `PROVIDERS`
- `fiboa converters` is more readable by default
- Upgraded to geopandas 1.0.0, which migrates from fiona to pyogrio for data loading
- The EuroCrops converters (prefix: `ec_`) use the HCAT fiboa extension

### Fixed

- Fixed schema issue for the `tk10` column in `de_bb` converter
- jsonschema library doesn't warn against external references any longer

## [v0.5.0] - 2024-06-17

### Added

- Basic support for `patternProperties` in GeoParquet creation
- The converter template accepts multiple input URLs
- Added parameter to explode multipolygons to polygons (`explode_multipolygon`, default: `False`)
- Converter for Belgium, Flanders (`be_vlg`)
- Converter for Belgium, Wallonia (`be_wa`)
- Converter for Finland (`fi`)
- Converter for France (`fr`)
- Converter for The Netherlands (`nl` and `nl_crops`)
- Converter for Slovenia via EuroCrops (`ec_si`)

### Changed

- The `--cache` option for the `convert` command asks for a folder instead of a file
- The `cache_file` parameter in converters has been renamed to `cache` (requires changes in the converter templates)
- The converter template allows for more detailed source information
- The `URI` constant in the template was renamed to `SOURCES` (requires changes in the converter templates)

### Fixed

- Extensions were not correctly displayed in `describe` and `validate` command
- Fixed regular expressions for email and uuid in data validation

## [v0.4.0] - 2024-05-10

### Added

- Converter for France via EuroCrops (`ec_fr`)
- `fiboa create-geojson`: Show conversion progress
- `fiboa jsonschema` and `fiboa validate`: Support `geometryTypes` for `geometry` data type in GeoJSON
- `fiboa validate`:
  - Basic validation for objects, geometries and bounding boxes in GeoParquet files

### Fixed

- `fiboa validate-schema`: The `-m` option is applied correctly if `$schema` is present in schema
- `fiboa validate` and `fiboa validate-schema`: Don't stop validation after the first file.
- `fiboa validate`:
  - Is more robust against invalid collections and doesn't abort if not needed
  - Check NULL values correctly in case of arrays
  - Throw an error if no files were provided
- `fiboa create-geojson`:
  - Handles GeoParquet bbox correctly
  - Converts numpy arrays
  - Doesn't export empty collections
- Fix recursive import

## [v0.3.10] - 2024-05-06

### Added

- `fiboa convert`:
  - Added step that allows to set constant values (`ADD_COLUMNS`)
  - Support for reading GeoParquet files
  - Help lists all available converters
- `fiboa converters`: More detailed list of available converters/datasets

### Changed

- `fiboa convert`:
  - `determination_datetime` is not required any longer
  - Default compression changed from `brotli` to `zstd`

## [v0.3.9] - 2024-05-01

### Fixed

- JSON Schema and GeoJSON validation also errors when the data doesn't comply to the given formats

## [v0.3.8] - 2024-04-27

### Added

- Converter for Thuringia, Germany (`de_th`)

### Fixed

- Fixed GeoJSON to GeoParquet conversion of the `date` data type

## [v0.3.7] - 2024-04-25

### Fixed

- Small fixes in CLI output and docs

## [v0.3.6] - 2024-04-24

### Added

- `fiboa describe`: New parameters `--column` and `--num`

### Changed

- `fiboa create-geoparquet`: Allow collection creation based on parameters and define clear priority of collection inputs

### Fixed

- `fiboa describe`: Show all columns / don't hide data with `...`
- `fiboa validate`: Warn more clearly if no schema is defined for a column

## [v0.3.5] - 2024-04-22

### Added

- Converters: Allow to filter rows with pandas Series operations easily

### Fixed

- Support converting to array data type

## [v0.3.4] - 2024-04-19

### Added

- Validate GeoParquet metadata

### Changed

- Load schemas for GeoParquet and STAC based on given version numbers

### Fixed

- Fix missing license issue for AT converter

## [v0.3.3] - 2024-04-12

### Changed

- Update converters for Germany to use the flik extension

### Fixed

- Provide more details in data validation messages
- Fix issue with `get_pyarrow_type_for_geopandas`
- Fix missing schemas issue for AT converter

## [v0.3.2] - 2024-04-12

### Added

- `fiboa rename-extension` to quickly replace template placeholders in new extensions

## [v0.3.1] - 2024-04-11

### Added

- Support for enums and GeoParquet structs
- `fiboa convert`: Allow data of the GeoDataFrame or individual columns to be changed via custom functions

### Fixed

- `fiboa create-geoparquet`: Handle column conversion more gracefully
- `fiboa validate`: Don't fail collection test if something unexpected happened
- `fiboa create-geojson`: Option `-f` doesn't need a value any longer
- `fiboa convert`: Fixed invalid method call

## [v0.3.0] - 2024-04-10

### Added

- Command to validate the fiboa schemas (`fiboa validate-schema`)
- Command to create GeoJSON from GeoParquet (`fiboa create-geojson`)
- Converter for Austria (`at`)
- Converter for Berlin/Brandenburg, Germany (`de_bb`)
- Converter for Schleswig Holstein, Germany (`de_sh`)
- Converter for Lower Saxony, Germany (`de_nds`)

### Changed

- Renamed `fiboa create` to `fiboa create-geoparquet`
- The `--collection` parameter is not needed anylonger if the collection can be
  read directly from the GeoJSON files
  (`fiboa` property or link with relation type `collection`)

### Fixed

- Several minor improvements for the conversion process

## [v0.2.1] - 2024-04-02

### Fixed

- Fixed the field boundary generation for de-nrw, which was pointing at the wrong dataset.

## [v0.2.0] - 2024-04-02

### Added

- Converter framework (`fiboa convert`)
- Converter for North Rhine-Westphalia, Germany (`de_nrw`)

### Fixed

- Validator for GeoParquet recognizes missing fields
- `--json` option for describe command doesn't throw error

## [v0.1.1] - 2024-03-27

- Add experimental data validation support for GroParquet files

## [v0.1.0] - 2024-03-27

- Add `describe` command to inspect fiboa GeoParquet files
- Add `jsonschema` command to create JSON Schema from fiboa schema
- Add validateion for GeoJSON

## [v0.0.9] - 2024-02-28

- Support string enums

## [v0.0.8] - 2024-02-28

- Fixed reading GeoJSON FeatureCollections

## [v0.0.7] - 2024-02-23

- Allow folders to be specified as input files [#3](https://github.com/fiboa/cli/issues/3)

## [v0.0.6] - 2024-02-23

- Add `-e` option for create command to support extension schema mapping to local files

## [v0.0.5] - 2024-02-23

- Add `-e` option for validate command to support extension schema mapping to local files

## [v0.0.4] - 2024-02-23

- Adds missing dependencies

## [v0.0.3] - 2024-02-23

- Use extension schemas for conversion
- Correctly write the Parquet schema and columns - workaround for <https://github.com/geopandas/geopandas/issues/3182>

## [v0.0.2] - 2024-02-16

- Basic validation for collection
- Minimal validation for data
- Fixed creation of GeoParquet files

## [v0.0.1] - 2024-02-16

- First release

[Unreleased]: <https://github.com/fiboa/cli/compare/v0.31.0...main>
[v0.31.0]: <https://github.com/fiboa/cli/compare/v0.30.0...v0.31.0>
[v0.30.0]: <https://github.com/fiboa/cli/compare/v0.21.0...v0.30.0>
[v0.21.0]: <https://github.com/fiboa/cli/compare/v0.20.3...v0.21.0>
[v0.20.3]: <https://github.com/fiboa/cli/compare/v0.20.2...v0.20.3>
[v0.20.2]: <https://github.com/fiboa/cli/compare/v0.20.1...v0.20.2>
[v0.20.1]: <https://github.com/fiboa/cli/compare/v0.20.0...v0.20.1>
[v0.20.0]: <https://github.com/fiboa/cli/compare/v0.11.0...v0.20.0>
[v0.11.0]: <https://github.com/fiboa/cli/compare/v0.10.0...v0.11.0>
[v0.10.0]: <https://github.com/fiboa/cli/compare/v0.9.0...v0.10.0>
[v0.9.0]: <https://github.com/fiboa/cli/compare/v0.8.0...v0.9.0>
[v0.8.0]: <https://github.com/fiboa/cli/compare/v0.7.0...v0.8.0>
[v0.7.0]: <https://github.com/fiboa/cli/compare/v0.6.0...v0.7.0>
[v0.6.0]: <https://github.com/fiboa/cli/compare/v0.5.0...v0.6.0>
[v0.5.0]: <https://github.com/fiboa/cli/compare/v0.4.0...v0.5.0>
[v0.4.0]: <https://github.com/fiboa/cli/compare/v0.3.10...v0.4.0>
[v0.3.10]: <https://github.com/fiboa/cli/compare/v0.3.9...v0.3.10>
[v0.3.9]: <https://github.com/fiboa/cli/compare/v0.3.8...v0.3.9>
[v0.3.8]: <https://github.com/fiboa/cli/compare/v0.3.7...v0.3.8>
[v0.3.7]: <https://github.com/fiboa/cli/compare/v0.3.6...v0.3.7>
[v0.3.6]: <https://github.com/fiboa/cli/compare/v0.3.5...v0.3.6>
[v0.3.5]: <https://github.com/fiboa/cli/compare/v0.3.4...v0.3.5>
[v0.3.4]: <https://github.com/fiboa/cli/compare/v0.3.3...v0.3.4>
[v0.3.3]: <https://github.com/fiboa/cli/compare/v0.3.2...v0.3.3>
[v0.3.2]: <https://github.com/fiboa/cli/compare/v0.3.1...v0.3.2>
[v0.3.1]: <https://github.com/fiboa/cli/compare/v0.3.0...v0.3.1>
[v0.3.0]: <https://github.com/fiboa/cli/compare/v0.2.1...v0.3.0>
[v0.2.1]: <https://github.com/fiboa/cli/compare/v0.2.0...v0.2.1>
[v0.2.0]: <https://github.com/fiboa/cli/compare/v0.1.1...v0.2.0>
[v0.1.1]: <https://github.com/fiboa/cli/compare/v0.1.0...v0.1.1>
[v0.1.0]: <https://github.com/fiboa/cli/compare/v0.0.9...v0.1.0>
[v0.0.9]: <https://github.com/fiboa/cli/compare/v0.0.8...v0.0.9>
[v0.0.8]: <https://github.com/fiboa/cli/compare/v0.0.7...v0.0.8>
[v0.0.7]: <https://github.com/fiboa/cli/compare/v0.0.6...v0.0.7>
[v0.0.6]: <https://github.com/fiboa/cli/compare/v0.0.5...v0.0.6>
[v0.0.5]: <https://github.com/fiboa/cli/compare/v0.0.4...v0.0.5>
[v0.0.4]: <https://github.com/fiboa/cli/compare/v0.0.3...v0.0.4>
[v0.0.3]: <https://github.com/fiboa/cli/compare/v0.0.2...v0.0.3>
[v0.0.2]: <https://github.com/fiboa/cli/compare/v0.0.1...v0.0.2>
[v0.0.1]: <https://github.com/fiboa/cli/tree/v0.0.1>
