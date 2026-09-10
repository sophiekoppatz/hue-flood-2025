"""Render research maps and observation charts from completed flood analysis outputs."""
from common import ROOT, gdal, ogr, osr, srs
from pathlib import Path
import json
import textwrap
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
import matplotlib.patheffects as pe
from scipy.ndimage import uniform_filter


OUT = ROOT / 'outputs'
MAPS = OUT / 'maps'
WORK = ROOT / 'data/processed'
BG = '#f7f8f5'
INK = '#20332f'
MUTED = '#60706a'
DETECTED = '#dd613d'
WATER = '#9ebfcb'
NEVER = '#d9dfd9'
EVALUATED = '#f0f1e9'
OCT = '#ca931c'
NOV = '#675399'
BOTH = '#b4395a'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11,
                     'text.color': INK, 'axes.labelcolor': MUTED,
                     'xtick.color': MUTED, 'ytick.color': MUTED,
                     'axes.edgecolor': '#cbd3cb', 'figure.facecolor': BG,
                     'axes.facecolor': BG, 'savefig.facecolor': BG,
                     'axes.titleweight': 'bold', 'axes.titlesize': 14})


def raster(path, bounds=None, max_width=3000):
    """Read only the map window; nearest resampling preserves class labels."""
    with gdal.Open(str(path)) as ds:
        gt = ds.GetGeoTransform()
        if bounds is None:
            c0, r0, c1, r1 = 0, 0, ds.RasterXSize, ds.RasterYSize
        else:
            x0, y0, x1, y1 = bounds
            c0 = max(0, int(np.floor((x0-gt[0])/gt[1])))
            c1 = min(ds.RasterXSize, int(np.ceil((x1-gt[0])/gt[1])))
            r0 = max(0, int(np.floor((gt[3]-y1)/(-gt[5]))))
            r1 = min(ds.RasterYSize, int(np.ceil((gt[3]-y0)/(-gt[5]))))
        width, height = c1-c0, r1-r0
        if width <= 0 or height <= 0:
            raise ValueError('Empty map window')
        reduction = max(1, width/max_width)
        arr = ds.ReadAsArray(c0, r0, width, height,
                            buf_xsize=max(1, round(width/reduction)),
                            buf_ysize=max(1, round(height/reduction)),
                            resample_alg=gdal.GRIORA_NearestNeighbour)
        extent = [gt[0]+c0*gt[1], gt[0]+c1*gt[1],
                  gt[3]+r1*gt[5], gt[3]+r0*gt[5]]
        return arr, extent


def read_boundaries():
    features = json.loads((WORK/'communes_wgs84.geojson').read_text(encoding='utf-8'))['features']
    transform = osr.CoordinateTransformation(srs(4326), srs(32648))
    values = []
    for feature in features:
        geom = ogr.CreateGeometryFromJson(json.dumps(feature['geometry']))
        geom.Transform(transform)
        point = geom.PointOnSurface()
        values.append({'name': feature['properties']['commune_name'],
                       'id': feature['properties']['commune_id'],
                       'geometry': geom, 'point': (point.GetX(), point.GetY())})
    return values


def ring_coordinates(geometry):
    kind = geometry.GetGeometryName()
    if kind in ('POLYGON', 'MULTIPOLYGON', 'GEOMETRYCOLLECTION'):
        for i in range(geometry.GetGeometryCount()):
            yield from ring_coordinates(geometry.GetGeometryRef(i))
    elif kind in ('LINEARRING', 'LINESTRING'):
        yield np.asarray(geometry.GetPoints())[:, :2]


def boundaries(ax, features, names=()):
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    for feature in features:
        for points in ring_coordinates(feature['geometry']):
            ax.plot(points[:, 0], points[:, 1], color='#4c6157', lw=.40, alpha=.55, zorder=5)
        x, y = feature['point']
        if feature['name'] in names and x0 < x < x1 and y0 < y < y1:
            ax.text(x, y, feature['name'], ha='center', va='center', fontsize=8.5,
                    color=INK, zorder=8,
                    path_effects=[pe.withStroke(linewidth=2.7, foreground=BG, alpha=.94)])


def map_furniture(ax, scale_km):
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    dx, dy = x1-x0, y1-y0
    x = x0+.055*dx; y = y0+.07*dy
    length = scale_km*1000
    ax.plot([x, x+length], [y, y], color=INK, lw=3.5, solid_capstyle='butt', zorder=20)
    ax.plot([x, x+length/2], [y, y], color=BG, lw=2, solid_capstyle='butt', zorder=21)
    for xx in (x, x+length):
        ax.plot([xx, xx], [y-.008*dy, y+.008*dy], color=INK, lw=.8, zorder=21)
    ax.text(x+length/2, y+.024*dy, f'{scale_km:g} km', ha='center', fontsize=9,
            bbox={'fc': BG, 'ec': 'none', 'alpha': .85, 'pad': 1}, zorder=22)
    ax.annotate('N', xy=(.945,.93), xytext=(.945,.835), xycoords='axes fraction',
                ha='center', fontsize=10, fontweight='bold',
                arrowprops={'arrowstyle': '-|>', 'color': INK, 'lw': 1.3}, zorder=25)
    ax.set_xticks([]); ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)


def header(fig, kicker, title, subtitle):
    fig.text(.045, .947, kicker, fontsize=10, color=MUTED, fontweight='bold')
    fig.text(.045, .902, title, fontsize=25, fontweight='bold')
    fig.text(.045, .864, subtitle, fontsize=11, color=MUTED)


def footer(fig, extra=''):
    fig.text(.045, .040, 'Sources: Copernicus Sentinel-1 / Microsoft Planetary Computer; ESA WorldCover 2021; supplied 2025 commune boundaries.',
             fontsize=8, color=MUTED)
    fig.text(.045, .022, '20 m analysis grid · ~60 m smoothing support · UTM zone 48N · Provisional open-surface inundation; not total flooding.' + ('  '+extra if extra else ''),
             fontsize=8, color=MUTED)


def figure_save(fig, name):
    MAPS.mkdir(parents=True, exist_ok=True)
    fig.savefig(MAPS/name, dpi=180)
    plt.close(fig)
    print('Rendered '+name, flush=True)


def wrapped(fig, text, x, y, width=36, fontsize=10, color=MUTED, lineheight=.023):
    lines = textwrap.wrap(text, width=width)
    fig.text(x, y, '\n'.join(lines), va='top', fontsize=fontsize, color=color, linespacing=1.4)
    return y - lineheight*len(lines)


def compose_map(bounds=None, temporal=False):
    union, extent = raster(OUT/'rasters/observed_inundation_union.tif', bounds)
    wc, _ = raster(WORK/'ancillary/worldcover_2021_20m.tif', bounds)
    display = np.zeros_like(union)
    display[union == 3] = 1
    display[union == 1] = 2
    display[(union > 0) & (wc == 80)] = 3
    if temporal:
        october, _ = raster(OUT/'rasters/2025-10_detected_union.tif', bounds)
        november, _ = raster(OUT/'rasters/2025-11_detected_union.tif', bounds)
        display[(october == 1) & (november != 1)] = 4
        display[(october != 1) & (november == 1)] = 5
        display[(october == 1) & (november == 1)] = 6
        colors = [BG, NEVER, EVALUATED, WATER, OCT, NOV, BOTH]
    else:
        display[union == 2] = 4
        colors = [BG, NEVER, EVALUATED, WATER, DETECTED]
    return display, extent, ListedColormap(colors)


def focus_bounds(grid):
    # Find a 50x35 km view containing the densest observed inundation footprint.
    values, extent = raster(OUT/'rasters/observed_inundation_union.tif', max_width=1200)
    pixel_x = (extent[1]-extent[0])/values.shape[1]
    pixel_y = (extent[3]-extent[2])/values.shape[0]
    window = (max(1, round(35000/pixel_y)), max(1, round(50000/pixel_x)))
    density = uniform_filter((values == 2).astype('float32'), size=window, mode='constant')
    row, col = np.unravel_index(np.argmax(density), density.shape)
    if density[row, col] == 0:
        row, col = values.shape[0]//2, values.shape[1]//2
    x = extent[0] + (col+.5)*pixel_x
    y = extent[3] - (row+.5)*pixel_y
    left, bottom, right, top = grid['bounds']
    x = min(max(x, left+25000), right-25000)
    y = min(max(y, bottom+17500), top-17500)
    return [x-25000, y-17500, x+25000, y+17500]


def overview(summary, features, focus):
    fig = plt.figure(figsize=(16,10.2))
    header(fig, 'PROVISIONAL SCREENING  /  HUẾ, VIETNAM  /  OCTOBER–NOVEMBER 2025',
           'Inundation detections across 40 communes',
           'Sentinel-1 radar · Cumulative footprint of detections across the available acquisitions')
    ax = fig.add_axes([.035,.16,.67,.68])
    display, extent, cmap = compose_map()
    ax.imshow(display, extent=extent, cmap=cmap, vmin=0, vmax=cmap.N-1, interpolation='nearest')
    ax.set_xlim(extent[:2]); ax.set_ylim(extent[2:])
    boundaries(ax, features, ('A Lưới 3','Phong Điền','Quảng Điền','Thuận Hóa','Phú Lộc','Nam Đông'))
    fx0, fy0, fx1, fy1 = focus
    ax.add_patch(Rectangle((fx0,fy0),fx1-fx0,fy1-fy0,fill=False,edgecolor='#344d48',lw=1,linestyle=(0,(4,3)),zorder=12))
    ax.text(fx0+1200,fy1-2100,'Detail map extent',fontsize=8.5,color=INK,zorder=13,
            bbox={'fc':BG,'ec':'none','alpha':.90,'pad':2})
    map_furniture(ax,20)
    x=.735; y=.80
    union = summary['union_areas_km2']['central']
    fig.text(x,y,f'{union:,.1f} km²',fontsize=31,fontweight='bold',color=DETECTED)
    y = wrapped(fig,'Detected on at least one date',x,y-.033,width=32,fontsize=11,lineheight=.025)-.049
    peak = summary['largest_observed_acquisition']
    fig.text(x,y,f"{peak['central_km2']:,.1f} km²",fontsize=23,fontweight='bold')
    peak_date = pd.to_datetime(peak['datetime_vietnam']).strftime('%d %b %Y, %H:%M')
    y = wrapped(fig,'Largest single observation\n'+peak_date+' ICT (UTC+7)',x,y-.026,width=33,lineheight=.023)-.055
    fig.text(x,y,f"{summary['event_acquisitions']} observations",fontsize=18,fontweight='bold')
    y = wrapped(fig,f"{summary['raster_aoi_km2']:,.1f} km² study area · {summary['ever_evaluated_km2']:,.1f} km² evaluated at least once",x,y-.026,width=34,lineheight=.022)-.035
    fig.text(x,y,'Interpret with care',fontsize=12,fontweight='bold')
    y-=.030
    for text in ('Official CEMS maps delineate substantially more flooded area; these screening totals are incomplete.',
                 'The exact flood peak may fall between satellite visits.',
                 'Rice cultivation can resemble flooding. Urban and vegetated flooding can be missed.'):
        y=wrapped(fig,text,x,y,width=34,fontsize=9.5,lineheight=.021)-.018
    handles=[Patch(fc=DETECTED,label='Detected inundation'),Patch(fc=WATER,label='2021 permanent water'),
             Patch(fc=EVALUATED,ec='#bcc5b9',label='Evaluated; no detection'),Patch(fc=NEVER,label='Never eligible for screening')]
    fig.legend(handles=handles,loc='lower left',bbox_to_anchor=(.047,.092),ncol=2,frameon=False,
               fontsize=10,columnspacing=2.7,handlelength=1.6)
    footer(fig)
    figure_save(fig,'01_hue_inundation_overview.png')


def detail(summary, features, bounds):
    fig=plt.figure(figsize=(16,10.0))
    header(fig,'PROVISIONAL SCREENING  /  MONTHLY FLOODPLAIN DETAIL','Where detections recur across the two months',
           'Each monthly footprint is the union of observed detections; overlap does not establish continuous inundation')
    ax=fig.add_axes([.044,.17,.68,.67])
    display,extent,cmap=compose_map(bounds,temporal=True)
    ax.imshow(display,extent=extent,cmap=cmap,vmin=0,vmax=cmap.N-1,interpolation='nearest')
    ax.set_xlim(extent[:2]);ax.set_ylim(extent[2:])
    # Labels use the supplied commune names and projected interior points.
    candidate_names=('Quảng Điền','Đan Điền','Phong Phú','Phong Dinh','Phong Quảng',
                     'Phú Vang','Phú Vinh','Vinh Lộc','Hưng Lộc','Phú Lộc','Thuận Hóa',
                     'Hương Trà','Hương Thủy','Phú Hồ','Thanh Thủy','Phú Bài')
    boundaries(ax,features,candidate_names)
    map_furniture(ax,10)
    x=.755;y=.795
    fig.text(x,y,'Whole-study-area totals',fontsize=12,fontweight='bold')
    y-=.072
    for key,label,color in [('2025-10','October',OCT),('2025-11','November',NOV)]:
        fig.text(x,y,label,fontsize=11,fontweight='bold',color=color)
        fig.text(x,y-.044,f"{summary['monthly_union_km2'][key]:,.1f} km²",fontsize=24,fontweight='bold',color=color)
        y-=.122
    y=wrapped(fig,'Monthly totals cover all 40 communes, including areas outside this detail view.',x,y,width=29,fontsize=9.5,lineheight=.023)-.047
    fig.text(x,y,'Reference exclusions',fontsize=12,fontweight='bold');y-=.034
    y=wrapped(fig,f"{summary['historical_water_km2']:,.1f} km² of 2021 permanent water and {summary['steep_terrain_km2']:,.1f} km² of slopes above 5° are excluded from flood screening. These exclusions can overlap.",x,y,width=29,fontsize=9.5,lineheight=.023)-.025
    wrapped(fig,'Historical water and terrain screening limit what can be assessed; grey areas must not be interpreted as flood-free.',x,y,width=29,fontsize=9.5,lineheight=.023)
    handles=[Patch(fc=OCT,label='Detected in October only'),Patch(fc=NOV,label='Detected in November only'),
             Patch(fc=BOTH,label='Detected in both months'),Patch(fc=WATER,label='2021 permanent water'),
             Patch(fc=EVALUATED,ec='#bcc5b9',label='Evaluated; no detection'),
             Patch(fc=NEVER,label='Never eligible for screening')]
    fig.legend(handles=handles,loc='lower left',bbox_to_anchor=(.048,.065),ncol=2,frameon=False,
               fontsize=9.5,columnspacing=2.8,handlelength=1.6)
    footer(fig)
    figure_save(fig,'02_hue_monthly_floodplain_detail.png')


def charts(summary, timeseries, communes):
    timeseries=timeseries.copy()
    timeseries['local']=pd.to_datetime(timeseries['datetime_vietnam'])
    timeseries=timeseries.sort_values('local')
    fig=plt.figure(figsize=(16,10.3))
    header(fig,'PROVISIONAL SCREENING  /  OBSERVATIONS AND THRESHOLD SENSITIVITY','How detected area changes across satellite visits',
           'Dates are Vietnam local time (ICT, UTC+7). Bars show strict–permissive threshold ranges, not confidence intervals.')
    ax=fig.add_axes([.075,.475,.87,.33])
    orbit_colors={18:'#167b7b',55:'#cf8628'}
    for orbit,group in timeseries.groupby('relative_orbit'):
        color=orbit_colors.get(int(orbit), '#5f6f9d')
        group=group.sort_values('local')
        ax.plot(group['local'],group['central_km2'],color=color,lw=1,alpha=.60,zorder=2)
        for platform,points in group.groupby('platform'):
            marker='s' if str(platform).lower().endswith('1c') else 'o'
            lower=np.maximum(0,points['central_km2']-points['strict_km2'])
            upper=np.maximum(0,points['permissive_km2']-points['central_km2'])
            ax.errorbar(points['local'],points['central_km2'],yerr=[lower,upper],fmt=marker,
                        color=color,ecolor=color,ms=6,lw=1.4,capsize=3,zorder=3)
    ax.set_ylim(0,max(1,timeseries['permissive_km2'].max())*1.19)
    ax.set_ylabel('Detected area (km²)')
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO,interval=1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%d %b'))
    ax.grid(axis='y',color='#dce2db',lw=.7)
    ax.spines[['top','right']].set_visible(False)
    handles=[Line2D([0],[0],color=orbit_colors[18],marker='o',lw=1,label='Orbit 18 · descending'),
             Line2D([0],[0],color=orbit_colors[55],marker='o',lw=1,label='Orbit 55 · ascending'),
             Line2D([0],[0],color=MUTED,marker='o',lw=0,label='Sentinel-1A'),
             Line2D([0],[0],color=MUTED,marker='s',lw=0,label='Sentinel-1C')]
    ax.legend(handles=handles,loc='upper left',ncol=2,frameon=False,fontsize=9.5)
    ax.text(1,-.19,'Lines connect observations; unobserved intervals are not measured.',transform=ax.transAxes,
            ha='right',fontsize=9,color=MUTED)
    top=communes.nlargest(8,'union_central_km2').iloc[::-1]
    bx=fig.add_axes([.165,.115,.415,.245])
    bx.barh(top['commune_name'],top['union_central_km2'],height=.60,color=DETECTED,alpha=.9)
    lower=np.maximum(0,top['union_central_km2']-top['union_strict_km2'])
    upper=np.maximum(0,top['union_permissive_km2']-top['union_central_km2'])
    bx.errorbar(top['union_central_km2'],np.arange(len(top)),xerr=[lower,upper],fmt='none',
                ecolor=INK,lw=.9,capsize=2)
    bx.set_xlabel('Cumulative detected footprint (km²)',fontsize=10)
    bx.set_title('Largest commune footprints',loc='left',pad=13,fontsize=13)
    bx.spines[['top','right','left']].set_visible(False)
    bx.tick_params(axis='y',length=0,labelsize=10)
    bx.grid(axis='x',color='#dce2db',lw=.6);bx.set_axisbelow(True)
    x=.67;y=.362
    fig.text(x,y,'What these comparisons mean',fontsize=13,fontweight='bold');y-=.040
    notes=[f"{summary['baseline_acquisitions']} pre-event acquisitions establish platform- and orbit-specific baselines.",
           'Strict and permissive settings change darkness and backscatter-drop thresholds by 1 dB.',
           'Commune footprints combine all dates. Commune maxima can occur on different dates.',
           'Platform differences are large. This curve must not be read as a hydrologic recession record.']
    for note in notes:
        y=wrapped(fig,note,x,y,width=48,fontsize=9.5,lineheight=.018)-.014
    footer(fig)
    figure_save(fig,'03_hue_observations_and_communes.png')


def cems_reference(summary, features):
    """Map official observedEventA products separately from local screening."""
    path=OUT/'cems_reference_by_date.gpkg'
    if not path.exists():
        print('CEMS consolidated reference not yet available; reference figure deferred.',flush=True)
        return
    source=ogr.Open(str(path))
    observed=source.GetLayerByName('observed_extent')
    footprint=source.GetLayerByName('analysed_footprint')
    if observed is None or footprint is None:
        raise ValueError('CEMS reference lacks required observed extent/coverage layers.')
    observed.ResetReading()
    dates=sorted({f.GetField('acquisition_date_utc') for f in observed})
    if len(dates)!=3:
        raise ValueError('Expected three separately dated CEMS observed flood products.')
    grid=summary['grid'];left,bottom,right,top=grid['bounds']
    width=1800;height=round(width*(top-bottom)/(right-left))
    dx=(right-left)/width;dy=(top-bottom)/height
    extent=[left,right,bottom,top]
    fig=plt.figure(figsize=(16,9.1))
    header(fig,'OFFICIAL REFERENCE MAPS  /  COPERNICUS EMERGENCY MANAGEMENT SERVICE',
           'Flooded areas mapped by CEMS',
           'Observed flooded area products from activation EMSR848 · Clipped to the supplied commune boundary')
    for index,date in enumerate(dates):
        # Consolidated vectors are already georeferenced; rasterize into the display grid.
        display=gdal.GetDriverByName('MEM').Create('',width,height,1,gdal.GDT_Byte)
        display.SetGeoTransform([left,dx,0,top,0,-dy]);display.SetProjection(srs(32648).ExportToWkt())
        date_filter="acquisition_date_utc = '"+str(date).replace("'","''")+"'"
        footprint.SetAttributeFilter(date_filter);footprint.ResetReading()
        coverage_area=sum(float(f.GetField('area_km2')) for f in footprint)
        footprint.ResetReading()
        gdal.RasterizeLayer(display,[1],footprint,burn_values=[1])
        observed.SetAttributeFilter(date_filter);observed.ResetReading()
        rows=[{'area':float(f.GetField('area_km2')),
               'local':f.GetField('observation_date_vietnam'),
               'product':f.GetField('source_product')} for f in observed]
        if not rows:
            raise ValueError('No CEMS observed polygons for '+str(date))
        area=sum(row['area'] for row in rows)
        local=rows[0]['local'];product=rows[0]['product']
        observed.ResetReading()
        gdal.RasterizeLayer(display,[1],observed,burn_values=[2])
        values=display.ReadAsArray();display=None
        x=.04+index*.325
        ax=fig.add_axes([x,.28,.303,.48])
        cmap=ListedColormap(['#ffffff','#e7eee8','#057c9e'])
        ax.imshow(values,extent=extent,cmap=cmap,vmin=0,vmax=2,interpolation='nearest')
        ax.set_xlim(extent[:2]);ax.set_ylim(extent[2:])
        boundaries(ax,features)
        map_furniture(ax,20)
        local_label=pd.to_datetime(local).strftime('%d %B %Y')
        fig.text(x+.013,.785,local_label+' · Vietnam',fontsize=14,fontweight='bold')
        fig.text(x+.013,.252,f'{area:,.1f} km²',fontsize=25,fontweight='bold',color='#057c9e')
        percentage=coverage_area/summary['raster_aoi_km2']*100
        fig.text(x+.013,.217,f'Analysed: {coverage_area:,.1f} km² · {percentage:.1f}% of study',fontsize=10,color=MUTED)
        fig.text(x+.013,.192,product.replace('EMSR848_',''),fontsize=8.5,color=MUTED)
    handles=[Patch(fc='#057c9e',label='CEMS observed flooded area'),Patch(fc='#e7eee8',label='CEMS analysed footprint'),
             Patch(fc='#ffffff',ec='#c3cbc3',label='Outside reference coverage')]
    fig.legend(handles=handles,loc='lower left',bbox_to_anchor=(.048,.125),ncol=3,
               frameon=False,fontsize=10,columnspacing=2.8)
    fig.text(.05,.101,'The reference maps delineate substantially more flooding than the local threshold screening. Compare dates and coverage before comparing areas.',
             fontsize=10,color=INK)
    fig.text(.05,.074,'These products support interpretation, but are not field truth; they use Sentinel-1 observations also used by the local analysis.',fontsize=9,color=MUTED)
    fig.text(.05,.044,'Source: CEMS Rapid Mapping, EMSR848 observedEventA ("Flooded area", semi-automatic extraction); supplied 2025 commune boundaries.',
             fontsize=8,color=MUTED)
    fig.text(.05,.025,'Observed extent only: modelled flood area, maximum extent and depth layers are not shown. All map panels use the same extent and UTM48N projection.',
             fontsize=8,color=MUTED)
    figure_save(fig,'04_cems_official_observed_flood_reference.png')


def main():
    required=[OUT/'analysis_summary.json',OUT/'flood_timeseries.csv',OUT/'commune_flood_summary.csv',
              OUT/'rasters/observed_inundation_union.tif',OUT/'rasters/2025-10_detected_union.tif',
              OUT/'rasters/2025-11_detected_union.tif']
    missing=[str(p.relative_to(ROOT)) for p in required if not p.exists()]
    if missing:
        raise SystemExit('Analysis is not complete; missing: '+', '.join(missing))
    summary=json.loads(required[0].read_text(encoding='utf-8'))
    timeseries=pd.read_csv(required[1],encoding='utf-8-sig')
    communes=pd.read_csv(required[2],encoding='utf-8-sig')
    if len(communes)!=40 or len(timeseries)!=summary['event_acquisitions']:
        raise ValueError('Output tables do not match analysis summary.')
    if not np.isclose(communes['union_central_km2'].sum(),summary['union_areas_km2']['central'],atol=.001):
        raise ValueError('Commune union areas do not reconcile with whole-area summary.')
    features=read_boundaries()
    bounds=focus_bounds(summary['grid'])
    overview(summary,features,bounds)
    detail(summary,features,bounds)
    charts(summary,timeseries,communes)
    cems_reference(summary,features)


if __name__=='__main__':
    main()
