# Forest land-cover change near Blacksburg

![Forest cover near Blacksburg in 2004 and 2024, with a map of forest gains and losses](./forest_change.png)

Open forest_change.png for the map. Load the two original cutouts and forest_change.tif in QGIS. The transition table lists all NLCD class pairs, pixel counts and areas.

The study area is a 30 by 30 km pilot centered around Blacksburg in EPSG:5070. USGS Annual NLCD land cover from 2004 and 2024 was retrieved from the MRLC land-cover WCS on a shared 30 m grid. Forest comprises deciduous, evergreen and mixed forest (41, 42 and 43). Woody wetlands are treated as nonforest in this definition.

The mapped forest-to-nonforest area was 1,072.80 hectares and the reverse transition covered 236.70 hectares, a net change of -836.10 hectares. Endpoint class changes can reflect real change or classification differences. The project does not measure ecological condition or identify causes.

Change codes are 0 stable nonforest, 1 stable forest, 2 forest to nonforest, 3 nonforest to forest and 255 missing.

Source: https://www.mrlc.gov/data-services-page
WCS: https://www.mrlc.gov/geoserver/mrlc_Land-Cover-Native_conus_year_data/wcs
Bounds: 1348215,1673505,1378215,1703505

## How to run

Open `forest_change.png` for the before-and-after maps. In QGIS, load
`nlcd2004.tif`, `nlcd2024.tif`, and `forest_change.tif`. Open `transitions.csv`
to compare the area associated with each land-cover transition.

To regenerate the outputs from the included GeoTIFFs, run these commands from
the forest project folder:

```powershell
py -m pip install numpy matplotlib rasterio
py .\build_forest.py . .
```
