import json,sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.logging.events import validate
from win95lx.logging.sources import PlatformLogs,normalize
from win95lx.logging.service import LogReader
class SourceTests(unittest.TestCase):
 def test_fixed_source_allowlist_and_limit(self):
  backend=PlatformLogs(run=Mock());reader=LogReader(backend)
  for request in ({'op':'read','source':'../../etc/shadow','limit':5},{'op':'read','source':'journal','limit':True},{'op':'read','source':'journal','limit':501},{'op':'clear','source':'auth','limit':1}):
   with self.assertRaises((ValueError,TypeError)):reader.operation(request)
  backend.run.assert_not_called()
 def test_text_iso_timestamp_rotation_and_stable_identity(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'var/log';p.mkdir(parents=True);(p/'auth.log.1').write_text('2026-12-10T10:00:00+00:00 first\n');(p/'auth.log').write_text('2026-12-10T11:00:00+00:00 second\n')
   b=PlatformLogs(d);r=b.read('auth');self.assertEqual(len(r.events),2);self.assertIn('second',r.events[0]['message']);self.assertEqual(r.events[0]['metadata']['log_name'],'Security');self.assertEqual(r.events[0]['metadata']['uid'],b.read('auth').events[0]['metadata']['uid']);validate(r.events[0])
 def test_missing_audit_is_not_an_empty_accepted_audit_log(self):
  with tempfile.TemporaryDirectory()as d:
   b=PlatformLogs(d);self.assertFalse(next(c for c in b.catalogue()if c['id']=='audit')['available']);self.assertTrue(b.read('audit').error)
 def test_symlink_source_not_followed(self):
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);p=root/'var/log';p.mkdir(parents=True);(root/'secret').write_text('secret\n');(p/'syslog').symlink_to(root/'secret');self.assertTrue(PlatformLogs(d).read('syslog').error)
 def test_partial_source_line_skipped_and_counted(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'var/log';p.mkdir(parents=True);(p/'syslog').write_text('complete\npartial');r=PlatformLogs(d).read('syslog');self.assertEqual(len(r.events),1);self.assertEqual(r.malformed,1);self.assertEqual(r.events[0]['time'],0)
 def test_literal_journal_argv_no_user_shell_parameters(self):
  raw={'MESSAGE':'A failure','__REALTIME_TIMESTAMP':'1000000','PRIORITY':'3','SYSLOG_IDENTIFIER':'example','__CURSOR':'abc'};run=Mock(return_value=SimpleNamespace(returncode=0,stdout=json.dumps(raw)+'\n'));r=PlatformLogs(run=run).read('journal',5);self.assertEqual(r.events[0]['time'],1000);self.assertEqual(r.events[0]['severity_id'],4);validate(r.events[0]);self.assertIn('--lines=5',run.call_args.args[0]);self.assertNotIn('shell',run.call_args.kwargs)
 def test_binary_journal_payload_and_bad_records_do_not_crash(self):
  raw={'MESSAGE':[0,1,2],'__REALTIME_TIMESTAMP':'1000000','__CURSOR':'abc'};run=Mock(return_value=SimpleNamespace(returncode=0,stdout='bad\n'+json.dumps(raw)+'\n'));r=PlatformLogs(run=run).read('journal');self.assertEqual(r.malformed,1);self.assertIn('binary',r.events[0]['message'])
 def test_large_unicode_source_is_explicitly_truncated_and_valid(self):
  row=normalize('雪'*4000,'source',raw='雪'*4000);validate(row);self.assertTrue(row['unmapped']['win95lx']['source_truncated'])
 def test_journal_failure_stays_visible(self):
  r=PlatformLogs(run=Mock(return_value=SimpleNamespace(returncode=1,stdout=''))).read('journal');self.assertTrue(r.error)

class JournalEnvelopeTests(unittest.TestCase):
 def test_trusted_ocsf_envelope_keeps_original_event_identity(self):
  from win95lx.logging.events import event
  e=event('Installed',source='Package Installer',application='Demo',activity=1,status=1)
  raw={'_UID':'0','WIN95LX_EVENT':json.dumps(e),'MESSAGE':'Installed','__REALTIME_TIMESTAMP':'1000000'}
  result=PlatformLogs(run=Mock(return_value=SimpleNamespace(returncode=0,stdout=json.dumps(raw)+'\n'))).read('journal');self.assertEqual(result.events[0]['metadata']['uid'],e['metadata']['uid']);self.assertEqual(result.events[0]['class_uid'],6002)
 def test_ordinary_journal_sender_cannot_claim_trusted_envelope(self):
  from win95lx.logging.events import event
  e=event('Forged',source='Package Installer',application='Demo',activity=1,status=1)
  raw={'_UID':'1001','WIN95LX_EVENT':json.dumps(e),'MESSAGE':'Untrusted message','__REALTIME_TIMESTAMP':'1000000','SYSLOG_IDENTIFIER':'example'}
  result=PlatformLogs(run=Mock(return_value=SimpleNamespace(returncode=0,stdout=json.dumps(raw)+'\n'))).read('journal');self.assertEqual(result.events[0]['class_uid'],0);self.assertEqual(result.events[0]['metadata']['log_provider'],'example')
