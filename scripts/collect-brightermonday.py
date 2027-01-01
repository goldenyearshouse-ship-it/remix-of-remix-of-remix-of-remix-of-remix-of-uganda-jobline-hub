"""One-off, resumable collection of permitted public employer listings."""
import collections, concurrent.futures, datetime, json, pathlib, re, time, urllib.robotparser, xml.etree.ElementTree as ET
import requests
from bs4 import BeautifulSoup
BASE='https://www.brightermonday.co.ug'
CACHE=pathlib.Path('/mnt/documents/.lovable/brightermonday'); CACHE.mkdir(parents=True,exist_ok=True)
NS={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
def get(url):
    for attempt in range(4):
        r=requests.get(url,timeout=45)
        if r.status_code==429 or r.status_code>=500:
            time.sleep(15*(attempt+1));continue
        r.raise_for_status();return r.text
    raise RuntimeError('Source unavailable after retries')
def nodes(value):
    if isinstance(value,list):
        for v in value: yield from nodes(v)
    elif isinstance(value,dict):
        yield value
        yield from nodes(value.get('@graph',[]))
def clean(value):
    return BeautifulSoup(str(value or ''),'html.parser').get_text('\n',strip=True)
def date(value):
    if not isinstance(value,str) or not re.match(r'^\d{4}-\d{2}-\d{2}(?:$|T)',value): return None
    try: return datetime.date.fromisoformat(value[:10]).isoformat()
    except ValueError: return None
def convert(html, entry):
    soup=BeautifulSoup(html,'html.parser'); graph=[]
    for tag in soup.select('script[type="application/ld+json"]'):
        try: graph.extend(nodes(json.loads(tag.get_text())))
        except (ValueError,TypeError): pass
    postings=[n for n in graph if n.get('@type')=='JobPosting' or 'JobPosting' in (n.get('@type') or [])]
    if not postings: raise ValueError('No JobPosting on source page')
    job=postings[0]; refs={n['@id']:n for n in graph if n.get('@id')}
    def resolve(v): return {**refs.get(v.get('@id'),{}),**v} if isinstance(v,dict) else {}
    organization=resolve(job.get('hiringOrganization',{})); location=resolve(job.get('jobLocation',{}));address=resolve(location.get('address',{}))
    dates=list(dict.fromkeys(str(p['validThrough']) for p in postings if p.get('validThrough')))
    parsed={date(v) for v in dates};parsed.discard(None)
    result='structured' if len(parsed)==1 and all(date(v) for v in dates) else 'conflicting_dates' if len(parsed)>1 else 'unparsed_deadline' if dates else 'no_deadline_found'
    deadline=next(iter(parsed)) if result=='structured' else None
    description=clean(job.get('description')); title=clean(job.get('title')); assert title and description
    source_id=str(job.get('@id') or entry['url']).rsplit('/',1)[-1]
    main=soup.select_one('main');crumbs=main.select('a[href*="/jobs/"]') if main else []
    loc=address.get('addressLocality') or address.get('streetAddress')
    if not loc:
        loc=next((a.get_text(' ',strip=True) for a in crumbs if len(a.get('href','').removeprefix(BASE).strip('/').split('/'))==3 and a.get_text(' ',strip=True) not in ['Full Time','Part Time','Contract','Internship','Temporary','Volunteer']),None)
    loc=loc or address.get('addressRegion')
    category=job.get('occupationalCategory');categories=[clean(category)] if isinstance(category,str) and category else [v.replace('-',' ').title() for v in entry['categories']]
    descsoup=BeautifulSoup(str(job.get('description') or ''),'html.parser')
    links=[{'text':a.get_text(' ',strip=True),'url':a['href']} for a in descsoup.select('a[href]') if a['href'].startswith(('https://','http://'))]
    return {'source':'brightermonday','source_id':source_id,'title':title,'url':entry['url'],'organization':clean(organization.get('name')) or None,'duty_station':loc,'published_at_utc':job.get('datePosted') if date(job.get('datePosted')) else None,'modified_at_utc':entry['lastmod'] or None,'categories':categories,'description_text':description,'excerpt':description[:500],'closing_date':deadline,'closing_date_check_result':result,'datePosted':[str(p['datePosted']) for p in postings if p.get('datePosted')],'validThrough':dates,'open_status':'unknown','application_url':entry['url'],'application_method':'Apply on BrighterMonday; sign-in may be required','links':links,'employment_type':job.get('employmentType'),'industry':job.get('industry'),'qualifications':clean(job.get('qualifications')) or None,'education_requirements':job.get('educationRequirements'),'experience_requirements':job.get('experienceRequirements'),'direct_apply':job.get('directApply'),'source_job_posting':job,'source_referenced_organization':organization,'source_referenced_location':location,'sitemap_categories':entry['categories'],'closing_date_checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
def main():
    robots=urllib.robotparser.RobotFileParser();robots.parse(get(BASE+'/robots.txt').splitlines())
    index=ET.fromstring(get(BASE+'/sitemap-listings-index-en.xml'))
    entries={}
    for sitemap in index.findall('s:sitemap/s:loc',NS):
        url=sitemap.text; assert robots.can_fetch('*',url)
        tree=ET.fromstring(get(url));cat=url.split('sitemap-listings-')[1].removesuffix('-en.xml')
        for node in tree.findall('s:url',NS):
            url=node.findtext('s:loc',namespaces=NS)
            if url not in entries: entries[url]={'url':url,'lastmod':node.findtext('s:lastmod',default='',namespaces=NS),'categories':[]}
            entries[url]['categories'].append(cat)
    (CACHE/'urls.json').write_text(json.dumps(list(entries.values())));print('DISCOVERED',len(entries),flush=True)
    def collect(item):
        i,entry=item;path=CACHE/f'{i:05}.json'
        if path.exists():
            saved=json.loads(path.read_text())
            if saved.get('url')==entry['url'] and not saved.get('error'): return saved
        assert robots.can_fetch('*',entry['url'])
        try:
            record=convert(get(entry['url']),entry);record['id']=950000+i
        except Exception as e: record={**entry,'error':type(e).__name__+': '+str(e)[:200]}
        temp=path.with_suffix('.tmp');temp.write_text(json.dumps(record,ensure_ascii=False));temp.replace(path)
        time.sleep(.6)
        return record
    records=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        for record in ex.map(collect,enumerate(sorted(entries.values(),key=lambda e:e['url']))):
            records.append(record)
            if len(records)%50==0:print('CHECKED',len(records),'FAILED',sum('error' in r for r in records),flush=True)
    failures=[r for r in records if 'error' in r];jobs=[r for r in records if 'error' not in r]
    assert len({r['source_id'] for r in jobs})==len(jobs)
    out={'source':BASE,'discovered_count':len(entries),'exported_count':len(jobs),'failed_count':len(failures),'failures':failures,'collected_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'deadline_results':dict(collections.Counter(r['closing_date_check_result'] for r in jobs)),'jobs':jobs}
    path=pathlib.Path('/mnt/documents/brightermonday-uganda-full-archive.json');path.write_text(json.dumps(out,ensure_ascii=False,indent=2));print('EXPORT',path,len(jobs),'FAILURES',len(failures),flush=True)
if __name__=='__main__':main()
