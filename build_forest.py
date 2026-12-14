import csv, sys, shutil
from pathlib import Path
import numpy as np
import rasterio
from matplotlib import pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

project, work = map(Path, sys.argv[1:])
for year in (2004,2024):
    if work.resolve() != project.resolve():
        shutil.copyfile(work/f"nlcd{year}.tif",project/f"nlcd{year}.tif")
with rasterio.open(project/"nlcd2004.tif") as a, rasterio.open(project/"nlcd2024.tif") as b:
    assert (a.shape,a.crs,a.transform)==(b.shape,b.crs,b.transform)
    old,new=a.read(1),b.read(1)
    valid=(a.read_masks(1)>0)&(b.read_masks(1)>0)
    profile=a.profile
forest=(41,42,43)
f0,f1=np.isin(old,forest),np.isin(new,forest)
change=np.select([~valid,f0&f1,f0&~f1,~f0&f1],[255,1,2,3],default=0).astype("uint8")
colors=["#e9e8d9","#315f46","#bb4a2c","#66a9bd"]
labels=["Stable nonforest","Stable forest","Forest to nonforest","Nonforest to forest"]
profile.update(nodata=255,compress="lzw",photometric="palette")
with rasterio.open(project/"forest_change.tif","w",**profile) as dst:
    dst.write(change,1)
    dst.write_colormap(1,{i:tuple(bytes.fromhex(c[1:]))+(255,) for i,c in enumerate(colors)})
classes,counts=np.unique(np.stack((old[valid],new[valid]),axis=1),axis=0,return_counts=True)
with (project/"transitions.csv").open("w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["class_2004","class_2024","pixels","hectares"])
    w.writerows([x,y,n,round(n*.09,2)] for (x,y),n in zip(classes,counts))
assert counts.sum()==valid.sum()
fig,axes=plt.subplots(1,3,figsize=(14,5),layout="constrained")
for ax,arr,title,cmap in zip(axes,[f0,f1,change],["2004 forest cover","2024 forest cover","Forest transitions"],[colors[:2],colors[:2],colors]):
    ax.imshow(np.ma.masked_where(~valid,arr),cmap=ListedColormap(cmap),vmin=0,vmax=len(cmap)-1,interpolation="nearest")
    ax.set_title(title,loc="left")
    ax.axis("off")
axes[0].plot([40,207],[947,947],color="#272a28",linewidth=2.5)
axes[0].text(40,931,"5 km",color="#272a28",fontsize=9)
fig.suptitle("Forest land-cover change near Blacksburg, Virginia",x=.01,ha="left",fontsize=18)
fig.legend(handles=[Patch(color=c,label=l) for c,l in zip(colors,labels)],loc="outside lower center",ncol=4,frameon=False)
fig.savefig(project/"forest_change.png",dpi=170)
loss=(change==2).sum()*.09
gain=(change==3).sum()*.09
(project/"README.md").write_text(f"""# Forest land-cover change near Blacksburg

Open forest_change.png for the map. Load the two original cutouts and forest_change.tif in QGIS. The transition table lists all NLCD class pairs, pixel counts and areas.

The study area is a 30 by 30 km pilot centered around Blacksburg in EPSG:5070. USGS Annual NLCD land cover from 2004 and 2024 was retrieved from the MRLC land-cover WCS on a shared 30 m grid. Forest comprises deciduous, evergreen and mixed forest (41, 42 and 43). Woody wetlands are treated as nonforest in this definition.

The mapped forest-to-nonforest area was {loss:,.2f} hectares and the reverse transition covered {gain:,.2f} hectares, a net change of {gain-loss:+,.2f} hectares. Endpoint class changes can reflect real change or classification differences. The project does not measure ecological condition or identify causes.

Change codes are 0 stable nonforest, 1 stable forest, 2 forest to nonforest, 3 nonforest to forest and 255 missing.

Source: https://www.mrlc.gov/data-services-page
WCS: https://www.mrlc.gov/geoserver/mrlc_Land-Cover-Native_conus_year_data/wcs
Bounds: 1348215,1673505,1378215,1703505
""",encoding="utf-8")
print(loss,gain)


