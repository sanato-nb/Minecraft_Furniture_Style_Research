"""Cross-check the numbered texture task ledger against its named evidence."""
import csv
from pathlib import Path

ROOT = Path('research/vanilla_textures')
TASK = str(ROOT/'1-1_150_texture_numbered_task_ledger.csv')
SCOPE = str(ROOT/'integrations/v40_INT-1-1-11steps_150/TEXTURE_150_SCOPE_LEDGER.csv')
PIXELS = str(ROOT/'v4_150/01_누적150종_픽셀측정.csv')


def rows(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        yield from enumerate(csv.DictReader(stream), 2)


def asset(value):
    return value.removeprefix('1.21.11/')


def index(path, key):
    matches = {}
    for ordinal, row in rows(path):
        identity = key(row)
        if identity in matches:
            raise ValueError((path, identity, 'ambiguous index'))
        matches[identity] = (ordinal, row)
    return matches


def comparisons():
    scopes = index(SCOPE, lambda row: (row['item_id'], row['texture_id']))
    measurements = index(PIXELS, lambda row: (row['texture_id'], asset(row['source_path'])))
    texture_fields = {'work_id':'stage_id', 'item_id':'item_id', 'material_family':'material_family',
                      'texture_id':'texture_id', 'source_path':'user_supplied_asset_path',
                      'v4_source_sha256':'v4_historical_sha256'}
    for ordinal, row in rows(TASK):
        scoped = scopes.get((row['item_id'], row['texture_id']))
        if scoped:
            loc, rhs = scoped
            for field, target in texture_fields.items():
                a, b = row[field], rhs[target]
                if not a or not b:
                    continue
                equal = asset(a) == asset(b) if field == 'source_path' else a == b
                mark = ('E' if a == b else 'V') if equal else 'D'
                yield ordinal, field, mark, SCOPE, loc, target, 'V40_NAMED_ORIGINAL_TASK_LEDGER'
        measured = measurements.get((row['texture_id'], asset(row['source_path'])))
        if measured:
            loc, rhs = measured
            matches = rhs['sha256'] == row['v4_source_sha256']
            yield ordinal, 'v4_source_measurement_recorded', ('V' if (row['v4_source_measurement_recorded'] == 'true') == matches else 'D'), PIXELS, loc, 'sha256', 'V4_MEASUREMENT_ROW_EXISTS_WITH_RECORDED_SHA256'


if __name__ == '__main__':
    import sys
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['source_csv_row','source_field','new','target','target_csv_row','target_field','basis'])
    writer.writerows(comparisons())
