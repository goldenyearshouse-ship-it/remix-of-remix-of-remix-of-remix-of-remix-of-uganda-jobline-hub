import importlib.util,json,unittest
spec=importlib.util.spec_from_file_location('collector','scripts/collect-brightermonday.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Dates(unittest.TestCase):
 def convert(self,values):
  postings=[{'@type':'JobPosting','title':'Accountant','description':'<p>Full duties</p>','datePosted':'2026-12-31T00:00:00Z',**({'validThrough':v} if v is not None else {})} for v in values]
  return m.convert('<script type="application/ld+json">'+json.dumps({'@graph':postings})+'</script>',{'url':'https://www.brightermonday.co.ug/listings/example','categories':['finance'],'lastmod':''})
 def test_exact_dates_preserved(self):
  r=self.convert(['2027-01-30T00:00:00.000000Z']);self.assertEqual(r['validThrough'],['2027-01-30T00:00:00.000000Z']);self.assertEqual(r['closing_date'],'2027-01-30');self.assertEqual(r['closing_date_check_result'],'structured')
 def test_missing_not_invented(self):
  r=self.convert([None]);self.assertIsNone(r['closing_date']);self.assertEqual(r['closing_date_check_result'],'no_deadline_found')
 def test_conflicts_not_selected(self):
  r=self.convert(['2027-01-30','2027-01-31']);self.assertIsNone(r['closing_date']);self.assertEqual(r['closing_date_check_result'],'conflicting_dates')
 def test_invalid_date_not_selected(self):
  r=self.convert(['2027-02-30']);self.assertIsNone(r['closing_date']);self.assertEqual(r['closing_date_check_result'],'unparsed_deadline')
if __name__=='__main__':unittest.main()
