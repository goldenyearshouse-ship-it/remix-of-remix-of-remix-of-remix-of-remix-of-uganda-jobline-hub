import { describe, expect, it } from 'vitest';
import { matchesJob, paginateJobs, safeURL, deadlineResultLabel, formatDate, verifiedDeadline, jobSearchSchema, type Job, type JobRow } from '@/lib/jobs';
const rows:JobRow[]=[
 [1,'Finance Officer','Example NGO','Kampala, Uganda','2026-01-10',[2]],
 [2,'Graduate Engineer','Example Company','Gulu, Uganda','2025-06-01',[3]],
 [3,'Senior Finance Officer','Example NGO','Jinja, Uganda','2012-06-05',[2]],
];
describe('Fresh Jobs archive browsing',()=>{
 it('accepts numeric year and category values in shared URLs while leaving empty filters optional',()=>{
  expect(jobSearchSchema.parse({year:2026,category:2,page:3})).toEqual({year:'2026',category:'2',page:3});
  expect(jobSearchSchema.parse({})).toEqual({});
 });
 it('searches across title, employer and location with all query words',()=>{
  expect(rows.filter(r=>matchesJob(r,{q:'finance NGO Kampala'})).map(r=>r[0])).toEqual([1]);
  expect(rows.filter(r=>matchesJob(r,{q:'missing'}))).toHaveLength(0);
 });
 it('combines category, year, and location filters',()=>{
  expect(rows.filter(r=>matchesJob(r,{category:'2',year:'2026',location:'kampala'})).map(r=>r[0])).toEqual([1]);
  expect(rows.filter(r=>matchesJob(r,{category:'3',year:'2026'}))).toHaveLength(0);
 });
 it('filters both sources without mixing IDs and combines source with keywords',()=>{
  const sourced:JobRow[]=[[1,'Finance Officer','Employer','Kampala','2026-01-10',[],null,'jobline'],[500000,'Finance Officer','Employer','Kampala','2026-01-10',[],null,'ugjobnet']];
  expect(sourced.filter(r=>matchesJob(r,{source:'ugjobnet',q:'finance'})).map(r=>r[0])).toEqual([500000]);
  expect(sourced.filter(r=>matchesJob(r,{source:'jobline'})).map(r=>r[0])).toEqual([1]);
  expect(sourced.filter(r=>matchesJob(r,{}))).toHaveLength(2);
 });
 it('preserves original posting chronology including old archive entries',()=>{
  expect(paginateJobs(rows,1,'oldest').items.map(r=>r[0])).toEqual([3,2,1]);
  expect(paginateJobs(rows,1,'newest').items.map(r=>r[0])).toEqual([1,2,3]);
 });
 it('paginates without dropping or repeating jobs and clamps invalid pages',()=>{
  const many=Array.from({length:31},(_,i):JobRow=>[i+1,'Job','Company','Uganda','2026-01-01',[]]);
  const result=[1,2,3].flatMap(p=>paginateJobs(many,p,'newest').items);
  expect(result).toHaveLength(31);expect(new Set(result.map(r=>r[0])).size).toBe(31);
  expect(paginateJobs(many,999,'newest').page).toBe(3);
  expect(paginateJobs(many,-1,'newest').page).toBe(1);
 });
 it('allows real web application links but rejects unsafe schemes',()=>{
  expect(safeURL('https://example.org/apply')).toBe('https://example.org/apply');
  expect(safeURL('javascript:alert(1)')).toBeUndefined();
 });
 it('displays only verified closing dates and keeps conflicting dates unknown',()=>{
  const job:Job={id:1,title:'Job',organization:null,duty_station:null,published_at_utc:'2026-12-30',modified_at_utc:'2026-12-31',categories:[],url:'https://example.org',excerpt:'Summary',closing_date:'2027-01-07',open_status:'open',closing_date_check_result:'verified'};
  expect(verifiedDeadline(job)).toBe('7 Jan 2027');
  expect(verifiedDeadline({...job,closing_date_check_result:'parsed'})).toBe('7 Jan 2027');
  expect(deadlineResultLabel('parsed')).toContain('not independently verified');
  expect(deadlineResultLabel('conflicting_dates')).toContain('no deadline selected');
  expect(verifiedDeadline({...job,closing_date_check_result:'conflicting_dates'})).toBe('Not verified');
  expect(verifiedDeadline({...job,closing_date:null})).toBe('Not verified');
 });
 it('does not crash on missing or invalid dates',()=>{
  expect(formatDate('')).toBe('Not verified');
  expect(formatDate('invalid')).toBe('Not verified');
 });
});
