import { ClientOnly, createFileRoute } from '@tanstack/react-router';
import { Suspense } from 'react';
import { jobSearchSchema } from '@/lib/jobs';
import { JobBoard } from '@/components/job-board';
import { LoadingJobs } from '@/components/site-shell';
export const Route=createFileRoute('/jobs/')({validateSearch:jobSearchSchema,head:()=>({meta:[{title:'Find Jobs in Uganda — Fresh Jobs'},{name:'description',content:'Search the Fresh Jobs archive by keyword, category, location and year.'},{property:'og:title',content:'Find Jobs in Uganda — Fresh Jobs'},{property:'og:description',content:'Explore 100,426 original job listings across Uganda.'},{property:'og:type',content:'website'},{name:'twitter:card',content:'summary_large_image'}]}),component:()=> <ClientOnly fallback={<LoadingJobs/>}><Suspense fallback={<LoadingJobs/>}><JobBoard/></Suspense></ClientOnly>});
