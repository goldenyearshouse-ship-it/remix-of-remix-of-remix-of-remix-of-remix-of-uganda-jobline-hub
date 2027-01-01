import { readFileSync, readdirSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { sourceName, verifiedDeadline, type Job, type JobRow, type Manifest } from '@/lib/jobs';
const manifest = JSON.parse(readFileSync('public/data/jobs/manifest.json','utf8')) as Manifest;
const rows = readdirSync('public/data/jobs/lists').flatMap(file=>JSON.parse(readFileSync(`public/data/jobs/lists/${file}`,'utf8')) as JobRow[]);
const added = rows.filter(row=>row[7]==='brightermonday');
const buckets = [...new Set(added.map(row=>Math.floor(row[0]/500)))];
const jobs = buckets.flatMap(bucket=>Object.values(JSON.parse(readFileSync(`public/data/jobs/details/${bucket}.json`,'utf8')) as Record<string,Job>));
describe('BrighterMonday archive import',()=>{
 it('adds all discovered employer listings without replacing original sources',()=>{
  const count=manifest.sources.find(source=>source.id==='brightermonday')?.count;
  expect(count).toBe(1233);
  expect(added).toHaveLength(1233);
  expect(jobs).toHaveLength(1233);
  expect(manifest.total).toBe(103343);
  expect(manifest.locations.length).toBeLessThan(1000);
  expect(new Set(rows.map(row=>row[0])).size).toBe(manifest.total);
  expect(rows.filter(row=>row[7]!=='brightermonday')).toHaveLength(102110);
  expect(sourceName('brightermonday')).toBe('BrighterMonday');
 });
 it('preserves full descriptions, source dates and usable detail IDs',()=>{
  expect(jobs.every(job=>!!job.description_text && !!job.url && job.source==='brightermonday' && job.id>=950000 && job.id<1000000)).toBe(true);
  expect(new Set(jobs.map(job=>job.source_id)).size).toBe(1233);
  expect(jobs.some(job=>['Full Time','Part Time','Contract','Internship'].includes(job.duty_station||''))).toBe(false);
  for(const job of jobs){
   if(job.closing_date_check_result==='structured'){
    expect(job.validThrough?.some(value=>value.slice(0,10)===job.closing_date)).toBe(true);
    expect(verifiedDeadline(job)).not.toBe('Not verified');
   }else{
    expect(job.closing_date).toBeNull();
    expect(verifiedDeadline(job)).toBe('Not verified');
   }
  }
 });
});
