import json,os,sys,tempfile,threading,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.logging.events import *
class EventTests(unittest.TestCase):
 def make(self,message='Hello',**kwargs):return event(message,source='Test',**kwargs)
 def test_lifecycle_has_correct_pinned_ids_and_standard_fields(self):
  e=self.make(application='Demo',activity=1,status=1);self.assertEqual((e['class_uid'],e['type_uid'],e['category_uid']),(6002,600201,6));self.assertNotIn('unmapped',e);self.assertEqual(e['metadata']['version'],'1.3.0')
 def test_invalid_values_cannot_enter_log(self):
  for kwargs in ({'severity':True},{'status':4},{'channel':'Made up'},{'activity':1},{'application':'Demo','activity':99}):
   with self.assertRaises(ValueError):self.make(**kwargs)
 def test_event_identity_is_unique(self):self.assertNotEqual(self.make()['metadata']['uid'],self.make()['metadata']['uid'])
 def test_invalid_classification_rejected(self):
  for key in ('type_uid','category_uid','class_uid'):
   e=self.make();e[key]=42
   with self.assertRaises(ValueError):validate(e)
 def test_schema_and_context_mismatches_rejected(self):
  for key,value in [('version','2.0.0'),('log_name','Invented')]:
   e=self.make();e['metadata'][key]=value
   with self.assertRaises(ValueError):validate(e)
 def test_directory_creation_is_setup_only(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'not-installed/events.jsonl'
   with self.assertRaises(FileNotFoundError):JsonlWriter(p).append(self.make())
   self.assertFalse(p.parent.exists())
 def test_lines_roundtrip_and_newlines_cannot_forge_records(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'events.jsonl';JsonlWriter(p).append(self.make('One\nTwo'))
   self.assertEqual(len(p.read_text().splitlines()),1);self.assertEqual(read_events(p).events[0]['message'],'One\nTwo')
 def test_rotation_preserves_recent_records_and_bounds_archives(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'events.jsonl';w=JsonlWriter(p,max_bytes=MAX_RECORD,backups=2)
   for i in range(60):w.append(self.make(str(i)+'x'*3000))
   rows=read_events(p,backups=2);self.assertTrue(rows.events[0]['message'].startswith('59x'));self.assertFalse((Path(d)/'events.jsonl.3').exists());self.assertTrue((Path(d)/'events.jsonl.2').exists())
 def test_concurrent_writers_do_not_split_records(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'events.jsonl';threads=[threading.Thread(target=lambda n=n:[JsonlWriter(p).append(self.make(f'{n}-{i}'))for i in range(20)])for n in range(4)]
   for t in threads:t.start()
   for t in threads:t.join()
   result=read_events(p);self.assertEqual(len(result.events),80);self.assertEqual(result.malformed,0)
 def test_symlinks_are_not_followed(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'events.jsonl';other=Path(d)/'other';other.write_text('untouched');p.symlink_to(other)
   with self.assertRaises(OSError):JsonlWriter(p).append(self.make())
   self.assertEqual(other.read_text(),'untouched');self.assertTrue(read_events(p).error)
 def test_malformed_and_partial_records_are_visible_as_counts(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'events.jsonl';JsonlWriter(p).append(self.make());p.write_bytes(p.read_bytes()+b'bad\n'+b'{"partial":')
   result=read_events(p);self.assertEqual(len(result.events),1);self.assertEqual(result.malformed,2)
 def test_search_is_literal_case_insensitive_and_checks_structured_fields(self):
  rows=[self.make('Installed',application='Demo',activity=1),self.make('Failed',channel='System',severity=4)]
  self.assertEqual(len(search(rows,'dEmO')),1);self.assertEqual(len(search(rows,channel='System',minimum=4)),1);self.assertEqual(search(rows,'['),())
 def test_limits_retain_newest_and_report_truncation(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'events.jsonl';w=JsonlWriter(p)
   for i in range(4):w.append(self.make(str(i)))
   result=read_events(p,limit=2);self.assertEqual([e['message']for e in result.events],['3','2']);self.assertTrue(result.truncated)
if __name__=='__main__':unittest.main()

class RecoveryTests(unittest.TestCase):
 def test_partial_tail_does_not_swallow_the_next_valid_event(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'events.jsonl';w=JsonlWriter(p);w.append(event('First',source='Test'))
   with p.open('ab')as f:f.write(b'{"partial":')
   w.append(event('Second',source='Test'));r=read_events(p);self.assertEqual([e['message']for e in r.events],['Second','First']);self.assertEqual(r.malformed,1)
 def test_logging_failure_is_a_result_not_an_operation_exception(self):
  with tempfile.TemporaryDirectory()as d:self.assertFalse(emit_best_effort(event('Test',source='Test'),Path(d)/'absent/events.jsonl'))
 def test_index_covers_nested_fields_without_regex_execution(self):
  from win95lx.logging.model import EventIndex
  index=EventIndex.build([event('Installed',source='Test',application='Example',activity=1)])
  self.assertEqual(index.find('example'),(0,));self.assertEqual(index.find('.*'),())

class RotationConcurrencyTests(unittest.TestCase):
 def test_rotation_and_concurrent_append_keep_all_retained_events(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'events.jsonl'
   def worker(n):
    for i in range(20):JsonlWriter(p,max_bytes=MAX_RECORD,backups=5).append(event(f'{n}-{i}',source='Test'))
   threads=[threading.Thread(target=worker,args=(n,))for n in range(4)]
   for thread in threads:thread.start()
   for thread in threads:thread.join()
   result=read_events(p);self.assertEqual(len(result.events),80);self.assertEqual(result.malformed,0);self.assertTrue(p.with_name('events.jsonl.1').exists())

class BusyLogTests(unittest.TestCase):
 def test_busy_log_does_not_block_producer_indefinitely(self):
  import time
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'events.jsonl';JsonlWriter(p).append(event('Initial',source='Test'));fd=os.open(p.with_name(p.name+'.lock'),os.O_RDONLY);fcntl.flock(fd,fcntl.LOCK_SH);start=time.monotonic()
   try:self.assertFalse(emit_best_effort(event('Busy',source='Test'),p));self.assertLess(time.monotonic()-start,1)
   finally:os.close(fd)
