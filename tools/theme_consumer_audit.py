#!/usr/bin/env python3
"""Check that known GUI entry points have explicit theme-audit coverage metadata.

Coverage only. This cannot prove pixels, theme inheritance or live effects.
Pure drawing helpers and dynamically loaded external plugins also need review.
"""
import argparse
import ast
import json
from pathlib import Path, PurePosixPath

ROOT=Path(__file__).resolve().parents[1]
GTK_WINDOWS={'Gtk.Window','Gtk.Dialog','Gtk.MessageDialog','Gtk.FileChooserDialog',
             'Gtk.ColorChooserDialog','Gtk.FontChooserDialog','Gtk.AboutDialog'}
WINDOW_BASES=GTK_WINDOWS|{'PropertySheet','FontWindow','ComboPopup','SystemDialog','SystemWindow','TextPromptDialog','NoticeDialog'}


def discover(source):
    source=Path(source).resolve();found={}
    for path in sorted(source.rglob('*.py')):
        if '__pycache__'in path.parts:continue
        if path.is_symlink():raise ValueError('Redirected GUI source is not supported.')
        tree=ast.parse(path.read_text(),filename=str(path));reasons=[]
        for node in ast.walk(tree):
            if isinstance(node,ast.ClassDef)and any(ast.unparse(base)in WINDOW_BASES for base in node.bases):
                reasons.append('window class '+node.name)
            elif isinstance(node,ast.Call)and ast.unparse(node.func)in GTK_WINDOWS:
                reasons.append('window/dialog constructor')
        if reasons:found['src/'+path.relative_to(source).as_posix()]=sorted(set(reasons))
    registry=source/'win95lx/shell/accessories.py'
    if registry.exists():
        for node in ast.parse(registry.read_text()).body:
            if isinstance(node,ast.Assign)and any(isinstance(n,ast.Name)and n.id=='APPLICATIONS'for n in node.targets):
                for name,(module,factory)in ast.literal_eval(node.value).items():
                    key='src/win95lx/apps/'+module+'.py'
                    found.setdefault(key,[]).append('registered '+name+' factory '+factory)
    return found


def check(source,document):
    source=Path(source).resolve()
    if document.get('schema')!=1 or not isinstance(document.get('consumers'),list):
        raise ValueError('Invalid theme consumer audit schema.')
    rows=document['consumers'];identities=set();paths=set()
    for row in rows:
        name=row['id'];path=PurePosixPath(row['source'])
        if (not name or name in identities or str(path)in paths or path.is_absolute()
                or '..'in path.parts or not path.parts or path.parts[0]!='src'
                or path.suffix!='.py' or str(path)!=row['source']):
            raise ValueError('Duplicate or invalid theme consumer identity/path.')
        identities.add(name);paths.add(str(path))
        relative=Path(*path.parts[1:]);actual=Path(source)/relative
        if not actual.is_file()or actual.is_symlink()or actual.resolve()!=actual:raise ValueError('Missing or redirected theme consumer source.')
        if row['status']not in('not_tested','partial_evidence','accepted','failed'):
            raise ValueError('Unknown theme audit state.')
        if not row.get('required_regions')or not isinstance(row.get('evidence'),list):
            raise ValueError('Theme audit needs regions and an evidence inventory.')
        if row['status']!='not_tested'and not row['evidence']:
            raise ValueError('Theme status requires actual evidence.')
    discovered=discover(source);missing=sorted(set(discovered)-paths)
    return dict(passed=not missing,gui_modules=len(discovered),registered_modules=len(paths),
                missing=missing,discovered=discovered,
                scope=__doc__)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=ROOT/'src')
    parser.add_argument('--audit',type=Path,default=ROOT/'config/theme-consumer-audit.json')
    args=parser.parse_args();report=check(args.source,json.loads(args.audit.read_text()))
    print(json.dumps(report,indent=2));return int(not report['passed'])


if __name__=='__main__':raise SystemExit(main())
