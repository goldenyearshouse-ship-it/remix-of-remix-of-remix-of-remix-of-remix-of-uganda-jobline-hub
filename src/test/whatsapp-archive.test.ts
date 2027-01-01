import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import type { Job, Manifest } from '@/lib/jobs';

const manifest = JSON.parse(readFileSync('public/data/jobs/manifest.json', 'utf8')) as Manifest;
const adverts = [1800,1801,1802,1803].flatMap(bucket => Object.values(JSON.parse(readFileSync(`public/data/jobs/details/${bucket}.json`, 'utf8')) as Record<string,Job>));

describe('Imported WhatsApp employer adverts', () => {
  it('adds all 1,684 adverts alongside both original archives', () => {
    expect(manifest.sources.filter(source=>source.id!=='brightermonday').reduce((sum,source)=>sum+source.count,0)).toBe(102110);
    expect(manifest.sources.filter(source=>source.id!=='brightermonday')).toEqual([
      {id:'jobline',name:'The Ugandan Jobline',count:88434},
      {id:'ugjobnet',name:'Ugjobnet',count:11992},
      {id:'whatsapp',name:'WhatsApp',count:1684},
    ]);
    expect(adverts).toHaveLength(1684);
    expect(new Set(adverts.map(job=>job.id)).size).toBe(1684);
    expect(adverts.every(job=>job.source==='whatsapp' && job.id>=900001 && job.id<=901684)).toBe(true);
  });
  it('preserves the 23 unknown posting dates without inventing dates', () => {
    expect(adverts.filter(job=>job.published_at_utc===null)).toHaveLength(23);
    expect(manifest.years.find(year=>year.year==='undated')?.count).toBe(23);
    expect(adverts.filter(job=>job.published_at_utc?.startsWith('2027'))).toHaveLength(51);
  });
  it('keeps supplied advert dates unverified and phone contacts intact', () => {
    expect(adverts.filter(job=>job.closing_date)).toHaveLength(513);
    expect(adverts.filter(job=>job.closing_date).every(job=>job.closing_date_check_result==='advertised')).toBe(true);
    expect(adverts.filter(job=>job.application_phone)).toHaveLength(1025);
    expect(adverts.find(job=>job.id===900004)?.published_at_utc).toBeNull();
    expect(adverts.find(job=>job.id===900004)?.url).toBeNull();
  });
});