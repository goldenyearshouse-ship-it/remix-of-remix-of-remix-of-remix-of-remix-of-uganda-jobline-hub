"""Append collected BrighterMonday records; never overwrite existing detail shards."""
import collections,hashlib,json,pathlib,sys
root=pathlib.Path('public/data/jobs');export=json.loads(pathlib.Path(sys.argv[1]).read_text());jobs=export['jobs'];assert export['failed_count']==0,'Resolve failed pages before importing';assert len(jobs)==export['exported_count']==export['discovered_count']
manifest=json.loads((root/'manifest.json').read_text());assert not any(s['id']=='brightermonday' for s in manifest['sources'])
baseline={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'details').glob('*.json')}
lists={p.stem:json.loads(p.read_text()) for p in (root/'lists').glob('*.json')};existing={r[0]:r for rows in lists.values() for r in rows};assert not set(existing).intersection(j['id'] for j in jobs)
categories={c['name']:c for c in manifest['categories']};next_id=max(c['id'] for c in categories.values())+1
locations=collections.Counter({v['name']:v['count'] for v in manifest['locations']});employers=collections.Counter({v['name']:v['count'] for v in json.loads((root/'employers.json').read_text())});buckets=collections.defaultdict(dict);changed=set()
for j in jobs:
 date=(j['published_at_utc'] or '')[:10];year=date[:4] or 'undated';changed.add(year);ids=[]
 for name in j['categories']:
  if name not in categories:categories[name]={'id':next_id,'name':name,'count':0};next_id+=1
  categories[name]['count']+=1;ids.append(categories[name]['id'])
 loc=j['duty_station'] or '';org=j['organization'] or ''
 if loc:locations[loc]+=1
 if org:employers[org]+=1
 lists.setdefault(year,[]).append([j['id'],j['title'],org,loc,date,ids,j['closing_date'],'brightermonday']);buckets[j['id']//500][str(j['id'])]=j
assert all(not (root/'details'/f'{b}.json').exists() for b in buckets)
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')))
for y in changed:write(root/'lists'/f'{y}.json',sorted(lists[y],key=lambda r:(r[4],r[0]),reverse=True))
for b,v in buckets.items():write(root/'details'/f'{b}.json',v)
manifest['total']+=len(jobs);manifest['sources'].append({'id':'brightermonday','name':'BrighterMonday','count':len(jobs)});manifest['categories']=sorted(categories.values(),key=lambda c:c['id']);manifest['locations']=[{'name':n,'count':c} for n,c in sorted(locations.items())];manifest['years']=[{'year':y,'count':len(lists[y])} for y in sorted(lists,key=lambda y:(y=='undated',-int(y) if y.isdigit() else 0))];dates=[r[4] for rows in lists.values() for r in rows if r[4]];manifest['firstDate']=min(dates);manifest['lastDate']=max(dates)
write(root/'manifest.json',manifest);write(root/'employers.json',[{'name':n,'count':c} for n,c in sorted(employers.items(),key=lambda v:(-v[1],v[0]))])
assert all(hashlib.sha256(p.read_bytes()).hexdigest()==sha for p,sha in baseline.items());after={r[0]:r for rows in lists.values() for r in rows};assert len(after)==manifest['total'];assert all(after[i]==r for i,r in existing.items());print('Imported',len(jobs),'total',manifest['total'],'existing records unchanged')
