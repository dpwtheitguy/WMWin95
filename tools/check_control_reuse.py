#!/usr/bin/env python3
"""Block newly introduced raw GTK controls outside reviewed shared adapters.

Diff gate, not pixel/theme acceptance. Existing legacy calls remain visible as
baseline debt. --staged reads the index rather than trusting unstaged files.
"""
import argparse,ast,json,subprocess
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


def sites(source):
    tree=ast.parse(source);aliases={};found=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.ImportFrom):
            for item in node.names:
                aliases[item.asname or item.name]=(node.module+'.'+item.name)if node.module else item.name
        elif isinstance(node,ast.Import):
            for item in node.names:
                if item.asname:aliases[item.asname]=item.name
    def name(node):
        value=ast.unparse(node);head,sep,tail=value.partition('.')
        value=aliases.get(head,head)+(sep+tail if sep else'')
        return value.replace('gi.repository.Gtk.','Gtk.')
    def walk(node,owner=(),bound=False):
        if isinstance(node,ast.ClassDef):
            bound=any(name(base)in('win95lx.apps.gtk_controls.SystemDialog','win95lx.apps.gtk_controls.SystemWindow')for base in node.bases)
            owner=owner+(node.name,)
            for base in node.bases:
                value=name(base)
                if value.startswith('Gtk.')and value[4:5].isupper():found.append((value,'base',owner,False,node.lineno))
        elif isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):owner=owner+(node.name,)
        if isinstance(node,ast.Call):
            value=name(node.func);parts=value.split('.')
            if len(parts)>=2 and parts[0]=='Gtk'and parts[1][:1].isupper():
                # Also recognize Gtk.Button.new_with_label factories.
                found.append(('.'.join(parts[:2]),ast.dump(node,include_attributes=False),owner,bound,node.lineno))
        for child in ast.iter_child_nodes(node):walk(child,owner,bound)
    walk(tree);return found


def check_change(path,before,after,inventory):
    shared=path in inventory['shared_implementations']
    old=Counter((control,shape,owner)for control,shape,owner,_,_ in sites(before))
    controls={gtk:r for r in inventory['controls']for gtk in r['gtk']};errors=[];documented=None
    for control,shape,owner,bound,line in sites(after):
        key=(control,shape,owner)
        if old[key]:old[key]-=1;continue
        rule=controls.get(control)
        if shared and rule:continue
        if rule and rule['kind']=='layout':continue
        if bound and rule and rule.get('system_dialog_adapter'):continue
        if documented is None:
            from audit_gtk_usage import scan
            documented={(r['line'],r['symbol'])for r in scan(path,after,inventory)if r['kind']=='gtk'and r['status']=='documented_exception'}
        if (line,control)in documented:continue
        errors.append(dict(path=path,line=line,gtk=control,owner='.'.join(owner),
            reason='Use the mapped shared control first; implement a shared adapter before adding a missing control.',
            alternatives=rule['win95lx']if rule else[],map_status=rule['status']if rule else'unmapped'))
    return errors


def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,stderr=subprocess.DEVNULL)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--staged',action='store_true');p.add_argument('--lookup');p.add_argument('--inventory',action='store_true');a=p.parse_args()
    inv=json.loads(git('show',':config/control-map.json').decode())if a.staged else json.loads((ROOT/'config/control-map.json').read_text())
    if a.inventory:
        seen={row[0]for source in (ROOT/'src').rglob('*.py')for row in sites(source.read_text())}
        mapped={gtk for r in inv['controls']for gtk in r['gtk']}
        missing=sorted(seen-mapped)
        print(json.dumps(dict(used_gtk=sorted(seen),unmapped=missing,scope=inv['scope']),indent=2));return int(bool(missing))
    if a.lookup:
        rows=[r for r in inv['controls']if a.lookup.casefold()in json.dumps(r).casefold()];print(json.dumps(rows,indent=2));return int(not rows)
    args=['diff']+(['--cached']if a.staged else[])+['--name-only','--diff-filter=ACMR','-z','--','src/']
    paths=[s.decode()for s in git(*args).split(b'\0')if s and s.endswith(b'.py')]
    if not a.staged:paths+=list(s.decode()for s in git('ls-files','--others','--exclude-standard','-z','src/').split(b'\0')if s.endswith(b'.py'))
    errors=[]
    for path in sorted(set(paths)):
        try:before=git('show','HEAD:'+path).decode()
        except subprocess.CalledProcessError:before=''
        after=git('show',':'+path).decode()if a.staged else(ROOT/path).read_text()
        errors+=check_change(path,before,after,inv)
    print(json.dumps(dict(passed=not errors,files=len(set(paths)),violations=errors,scope='New GTK reuse decisions only; not native control acceptance.'),indent=2))
    return int(bool(errors))
if __name__=='__main__':raise SystemExit(main())
