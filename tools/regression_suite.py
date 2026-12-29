#!/usr/bin/env python3
"""Run scoped Win95LX regressions with durable JSON, identities and timings.

Never boots/mutates a VM. GUI/native gates remain separate acceptance evidence.
"""
import argparse,hashlib,json,sys,time,unittest,platform
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools'),str(ROOT/'tests'),str(ROOT)]
SUITES={
 'gtk-controls':('test_appearance_watch','test_minesweeper','test_file_dialog_close_key','test_control_reuse','test_theme_consumer_audit'),
 'palette':('test_paint_gaps','test_gtk_background_palette','test_gtk_caption_palette','test_palette_damage','test_native_palette'),
 'event-viewer':('test_event_console','test_event_routes','test_events','test_gtk_theme_css'),
 'network':('test_qa_identity_bootstrap','test_network_runtime','test_network_policy_preparation','test_wireless','test_wireless_refresh','test_network_preferences','test_network_service','test_network_registration','test_network_capabilities','test_network_secondary_qa'),
 'lifecycle':('test_window_lifecycle_contract',),
 'tooling':('test_owned_x11','test_regression_summary','test_gtk_usage_audit','test_control_reuse','test_theme_consumer_audit'),
 'installer':('test_local_installer','test_local_component_boundary','test_package_service','test_component_set_contract','test_component_recovery_inventory','test_local_apt_repair'),
 'views':('test_namespace_layout','test_explorer_namespace','test_namespace_rearrange','test_drop_geometry','test_classic_explorer_layout','test_view_commands','test_file_view_modes'),
 'start-menu':('test_installed_applications','test_start_customization','test_run_recovery'),
}
class Result(unittest.TextTestResult):
 def startTest(self,test):self.started=time.perf_counter();super().startTest(test)
 def stopTest(self,test):self.timings.append(dict(test=test.id(),seconds=round(time.perf_counter()-self.started,6)));super().stopTest(test)
 def __init__(self,*a,**k):super().__init__(*a,**k);self.timings=[]
def load_module(loader,name):
 try:return loader.loadTestsFromName(name)
 except unittest.SkipTest as reason:
  case=unittest.FunctionTestCase(lambda:None,description=name)
  message=str(reason)
  case.setUp=lambda:(_ for _ in ()).throw(unittest.SkipTest(message))
  return unittest.TestSuite([case])
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--suite',choices=(*SUITES,'all'),default='all');p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 names=tuple(dict.fromkeys(n for key,values in SUITES.items()if a.suite in(key,'all')for n in values));loader=unittest.TestLoader();suite=unittest.TestSuite(load_module(loader,n)for n in names)
 inputs={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest()for folder in('src','tests','tools','dev')for f in sorted((ROOT/folder).rglob('*.py'))}
 start=time.perf_counter()
 with(a.output/'tests.log').open('w')as log:result=unittest.TextTestRunner(stream=log,verbosity=2,resultclass=Result).run(suite)
 value=dict(suite=a.suite,modules=names,python=platform.python_version(),seconds=round(time.perf_counter()-start,3),total=result.testsRun,passed=result.testsRun-len(result.failures)-len(result.errors)-len(result.skipped),failed=[t.id()for t,_ in result.failures],errors=[t.id()for t,_ in result.errors],skipped=[dict(test=t.id(),reason=r)for t,r in result.skipped],timings=result.timings,input_sha256=inputs,scope='Unit/regression only; no GUI/native/physical display acceptance')
 (a.output/'result.json').write_text(json.dumps(value,indent=2)+'\n');print(json.dumps({k:value[k]for k in('suite','total','passed','failed','errors','seconds')}));return not result.wasSuccessful()
if __name__=='__main__':raise SystemExit(main())
