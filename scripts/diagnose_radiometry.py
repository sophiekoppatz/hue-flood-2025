"""Compare pre-event platform/orbit radiometry on matching land-cover pixels.

These descriptive differences do not identify their physical or sensor cause,
and do not imply that a global offset correction should be applied.
"""
from common import ROOT, gdal
import json
import numpy as np


def sample(path):
    dataset = gdal.Open(str(path))
    array = dataset.ReadAsArray()[::4, ::4].copy()
    dataset = None
    return array


def main():
    work = ROOT / 'data/processed'
    ids = sample(work / 'commune_id_20m.tif')
    cover = sample(work / 'ancillary/worldcover_2021_20m.tif')
    slope = sample(work / 'ancillary/slope_degrees_20m.tif')
    groups = ['sentinel-1a_r18', 'sentinel-1c_r18', 'sentinel-1a_r55']
    arrays = {}
    common = (ids > 0) & (slope >= 0) & (slope <= 5)
    for group in groups:
        arrays[group] = {pol: sample(work / 'baselines' / f'{group}_{pol}.tif') for pol in ('vv', 'vh', 'count')}
        common &= arrays[group]['count'] >= 2
    result = {'sampling': 'Every fourth grid row and column (80 m spacing); same valid low-slope study pixels for all groups',
              'group_populations': [], 'paired_differences': [],
              'interpretation': 'Descriptive baseline comparison; dates differ within the same pre-event window. No global calibration-error attribution or offset correction is justified by these results.'}
    populations = [('historical_water', common & (cover == 80)), ('cropland', common & (cover == 40)),
                   ('built', common & (cover == 50)), ('forest', common & (cover == 10)),
                   ('all_nonwater', common & (cover > 0) & (cover != 80))]
    for name, mask in populations:
        for group in groups:
            row = {'population': name, 'platform_orbit': group, 'sample_pixels': int(mask.sum())}
            for pol in ('vv', 'vh'):
                row[pol + '_db_q05_q50_q95'] = np.quantile(arrays[group][pol][mask], [.05, .5, .95]).tolist()
            result['group_populations'].append(row)
        for comparison in ('sentinel-1c_r18', 'sentinel-1a_r55'):
            row = {'population': name, 'difference': comparison + ' minus sentinel-1a_r18'}
            for pol in ('vv', 'vh'):
                row[pol + '_db_q05_q50_q95'] = np.quantile(
                    (arrays[comparison][pol] - arrays['sentinel-1a_r18'][pol])[mask], [.05, .5, .95]).tolist()
            result['paired_differences'].append(row)
    (ROOT / 'outputs/platform_orbit_radiometry_diagnostic.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result['paired_differences'], indent=2))


if __name__ == '__main__':
    main()
