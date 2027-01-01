"""Import employer adverts into public JSON shards; preserve every original field."""
import collections
import hashlib
import json
import pathlib
import sys

root = pathlib.Path(__file__).resolve().parents[1] / 'public/data/jobs'
source = json.loads(pathlib.Path(sys.argv[1]).read_text())
jobs = source['jobs']
assert len(jobs) == source['exported_count'] == 1684
assert len({job['id'] for job in jobs}) == 1684
manifest_path = root / 'manifest.json'
manifest = json.loads(manifest_path.read_text())
assert not any(s['id'] == 'whatsapp' for s in manifest['sources']), 'Already imported'
baseline = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'details').glob('*.json')}
lists = {p.stem: json.loads(p.read_text()) for p in (root/'lists').glob('*.json')}
existing_ids = {row[0] for rows in lists.values() for row in rows}
assert not existing_ids.intersection(job['id'] for job in jobs)
categories = {c['name']: c for c in manifest['categories']}
locations = collections.Counter({v['name']: v['count'] for v in manifest['locations']})
employers = collections.Counter({v['name']: v['count'] for v in json.loads((root/'employers.json').read_text())})
buckets = collections.defaultdict(dict)
changed_years = set()
for job in jobs:
    date = (job['published_at_utc'] or '')[:10]
    year = date[:4] or 'undated'
    changed_years.add(year)
    cat_ids = []
    for name in job['categories']:
        category = categories[name]
        category['count'] += 1
        cat_ids.append(category['id'])
    location = job['duty_station'] or ''
    if location:
        locations[location] += 1
    if job['organization']:
        employers[job['organization']] += 1
    lists.setdefault(year, []).append([job['id'], job['title'], job['organization'] or '', location, date, cat_ids, job['closing_date'], 'whatsapp'])
    detail = {**job, 'source': 'whatsapp', 'source_id': str(job['id']), 'closing_date_check_result': 'advertised' if job['closing_date'] else 'no_deadline_found'}
    buckets[job['id']//500][str(job['id'])] = detail

def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(',', ':')))

for year in changed_years:
    write(root/'lists'/f'{year}.json', sorted(lists[year], key=lambda row: (row[4], row[0]), reverse=True))
for bucket, records in buckets.items():
    path = root/'details'/f'{bucket}.json'
    assert not path.exists(), 'Must never overwrite existing detail buckets'
    write(path, records)
    for record in json.loads(path.read_text()).values():
        original = next(j for j in jobs if j['id'] == record['id'])
        assert all(record[k] == v for k, v in original.items())
manifest['total'] += len(jobs)
manifest['sources'].append({'id': 'whatsapp', 'name': 'WhatsApp', 'count': len(jobs)})
manifest['years'] = [{'year': year, 'count': len(lists[year])} for year in sorted((y for y in lists if y != 'undated'), reverse=True)]
manifest['years'].append({'year': 'undated', 'count': len(lists['undated'])})
manifest['locations'] = [{'name': name, 'count': count} for name, count in sorted(locations.items())]
dates = [row[4] for rows in lists.values() for row in rows if row[4]]
manifest['firstDate'], manifest['lastDate'] = min(dates), max(dates)
write(manifest_path, manifest)
write(root/'employers.json', [{'name': name, 'count': count} for name, count in sorted(employers.items(), key=lambda item: (-item[1], item[0]))])
assert all(hashlib.sha256(p.read_bytes()).hexdigest() == sha for p, sha in baseline.items())
all_ids = [row[0] for rows in lists.values() for row in rows]
assert len(all_ids) == len(set(all_ids)) == 102110
print('Imported 1,684 WhatsApp adverts; 102,110 total. All existing detail shards unchanged.')