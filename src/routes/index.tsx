import { ClientOnly, createFileRoute, redirect } from '@tanstack/react-router';
import { Suspense } from 'react';
import { jobSearchSchema } from '@/lib/jobs';
import { HomePage } from '@/components/home-page';
import { LoadingJobs } from '@/components/site-shell';
export const Route = createFileRoute('/')({
  validateSearch: jobSearchSchema,
  beforeLoad: ({ search }) => { if (Object.values(search).some(v => v !== undefined && v !== '')) throw redirect({to:'/jobs',search}); },
  head: () => ({meta:[{title:'Fresh Jobs — Find your next opportunity in Uganda'},{name:'description',content:'Explore 100,426 jobs across Uganda. Search by role, employer, location, or year in the complete Fresh Jobs archive.'},{property:'og:title',content:'Fresh Jobs — Your next chapter starts here'},{property:'og:description',content:'Explore jobs and opportunities across Uganda, with a searchable archive dating back to 2012.'},{property:'og:type',content:'website'},{name:'twitter:card',content:'summary_large_image'}]}),
  component: Index,
});
function Index() { return <ClientOnly fallback={<LoadingJobs/>}><Suspense fallback={<LoadingJobs/>}><HomePage/></Suspense></ClientOnly>; }
