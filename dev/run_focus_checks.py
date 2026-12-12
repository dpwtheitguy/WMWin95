#!/usr/bin/env python3
"""Bounded focus regression gate; only owned Xvfb servers and temporary fixtures."""
import argparse,hashlib,json,os,signal,subprocess,sys,time,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--python',default=sys.executable,help='Python executable with GTK3/Cairo bridge available')
    p.add_argument('--xvfb-run',default=shutil.which('xvfb-run'))
    p.add_argument('--source-root',type=Path,default=ROOT/'src',help='Candidate src tree; never modifies it')
    p.add_argument('--extended',action='store_true',help='Also test larger viewport and125%% DPI')
    p.add_argument('--timeout',type=float,default=60,help='Seconds per case, including owned server startup')
    p.add_argument('--keep-going',action='store_true')
    a=p.parse_args()
    if not a.xvfb_run:p.error('xvfb-run is required; prepare QA dependencies before running')
    if a.timeout<=0:p.error('timeout must be positive')
    if not shutil.which(a.python) or not shutil.which(a.xvfb_run):p.error('Python and xvfb-run must be executable')
    output=a.output.resolve();private=(ROOT/'private').resolve()
    if not output.is_relative_to(private):p.error('Keep native visual evidence under the project private directory')
    output.mkdir(parents=True,exist_ok=False)
    source=a.source_root.resolve()
    bootstrap=output/'bootstrap.py'
    bootstrap.write_text('import sys,runpy\nsys.path.insert(0,'+repr(str(source))+')\nimport win95lx.shell.app\nsys.argv=sys.argv[1:]\nrunpy.run_path(sys.argv[0],run_name="__main__")\n')
    cases=[('tabs-800','check_taskbar_tabs.py','800x600',[]),('stacking-800','check_taskbar_stacking.py','800x600',[]),('menus-800','check_menu_pointer.py','800x600',[]),('commands-800','check_taskbar_commands.py','800x600',[])]
    if a.extended:cases += [('tabs-1280','check_taskbar_tabs.py','1280x1024',[]),('stacking-125dpi','check_taskbar_stacking.py','1280x1024',['--dpi','120']),('menus-125dpi','check_menu_pointer.py','800x600',['--dpi','120']),('commands-1280','check_taskbar_commands.py','1280x1024',[])]
    files=['shell/app.py','shell/start_context.py','shell/start_menu.py','shell/taskbar_layer.py','shell/dock_stacking.py','apps/taskbar.py','apps/property_sheet.py','shell/taskbar_commands.py','shell/start_customization.py','apps/start_customization.py']
    summary={'scope':'Taskbar focus/visual/input and Explorer menu tracking; not all applets or original-VM acceptance','source_root':str(source),'source_sha256':{f:hashlib.sha256((source/'win95lx'/f).read_bytes()).hexdigest()for f in files},'cases':[]}
    tracked={str(source/'win95lx'/f)for f in files}|{str(ROOT/'dev'/script)for _,script,_,_ in cases}|{str(Path(__file__).resolve())}
    def fingerprints():
        # Track the relevant asset families too; a new/missing staged image is
        # an input change, just like editing a handler while a gate runs.
        assets=ROOT/'private/shell-assets'
        paths=set(tracked)
        for pattern in ('taskbar-*.png','start-small-*.png','start-customization-*.png','ms-sans-serif-8.fnt'):
            paths.update(str(path)for path in assets.glob(pattern))
        return {path:hashlib.sha256(Path(path).read_bytes()).hexdigest()if Path(path).is_file()else None for path in sorted(paths)}
    initial=fingerprints();summary['input_sha256']=initial
    env={**os.environ,'GDK_BACKEND':'x11'};env.pop('WAYLAND_DISPLAY',None)
    failed=False
    for name,script,size,extra in cases:
        if failed and not a.keep_going:
            summary['cases'].append({'name':name,'status':'not_tested','reason':'Stopped after prior failure'});continue
        cmd=[a.xvfb_run,'-a','-s','-screen 0 '+size+'x24',a.python,str(bootstrap),str(ROOT/'dev'/script),'--output',str(output/name),*extra]
        started=time.monotonic();timed_out=False
        with (output/(name+'.log')).open('wb')as log:
            child=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            try:code=child.wait(timeout=a.timeout)
            except subprocess.TimeoutExpired:
                timed_out=True;os.killpg(child.pid,signal.SIGTERM)
                try:child.wait(timeout=2)
                except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);child.wait()
                code=child.returncode
        evidence=(output/name/'report.json').is_file()
        record={'name':name,'status':'timeout'if timed_out else'pass'if code==0 and evidence else'fail','exit_code':code,'elapsed_seconds':round(time.monotonic()-started,3),'log':name+'.log','evidence':name+'/report.json'}
        if code==0 and not evidence:record['reason']='Child exited without its evidence report'
        summary['cases'].append(record);failed|=record['status']!='pass'
        (output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    final=fingerprints();changed=[path for path in sorted(initial.keys()|final.keys()) if initial.get(path)!=final.get(path)]
    summary['changed_inputs']=changed
    summary['status']='invalidated'if changed else'fail'if failed else'pass'
    failed|=bool(changed)
    (output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({'status':summary['status'],'cases':{r['name']:r['status']for r in summary['cases']},'summary':str(output/'summary.json')}))
    return int(failed)

if __name__=='__main__':raise SystemExit(main())
