#!/usr/bin/env python3
"""Audit repository GTK construction and fixed/local colors with scoped reasons.

Default scans authored code known to Git (including untracked, nonignored code).
Ignored private/generated trees are excluded. Static findings are review work,
not proof of a rendered defect. Exception comments are not visual acceptance.
"""
import argparse,ast,hashlib,io,json,re,subprocess,tokenize
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
EXTENSIONS={'.py','.css','.ui','.js','.ts','.html'}
ALLOW=re.compile(r'win95lx-theme-allow\[(gtk|color)\]:\s*(.+)')
HEX=re.compile(r'(?<![\w#])#[0-9a-fA-F]{3,8}\b')
CSS=re.compile(r'\b(?:background(?:-color)?|color|border(?:-[\w-]+)?|box-shadow|text-shadow|fill|stroke)\s*:\s*([^;\n}]+)')
FIXED=re.compile(r'\b(?:black|white|gray|grey|navy|red|blue|green|yellow|silver|maroon|teal|transparent)\b|\brgba?\s*\(',re.I)
COLOR_CALLS={'override_color','override_background_color','modify_bg','modify_fg','modify_base','modify_text','set_source_rgb','set_source_rgba','set_rgba','set_color','set_background_rgba','RGBA','Color'}


def non_python_comments(source):
    ranges=[];i=0
    while i<len(source):
        if source[i]in("'",'"','`'):
            quote=source[i];i+=1
            while i<len(source):
                if source[i]=='\\':i+=2;continue
                if source[i]==quote:i+=1;break
                i+=1
            continue
        end_token='-->'if source.startswith('<!--',i)else'*/'if source.startswith('/*',i)else'\n'if source.startswith('//',i)else None
        if end_token:
            end=source.find(end_token,i+2);end=len(source)if end<0 else end+(0 if end_token=='\n'else len(end_token));ranges.append((i,end));i=end;continue
        i+=1
    return ranges


def annotations(source,python=True):
    rows={}
    if python:
        try:comments=[(t.start[0],t.string)for t in tokenize.generate_tokens(io.StringIO(source).readline)if t.type==tokenize.COMMENT]
        except tokenize.TokenError:comments=[]
    else:
        comments=[]
        for start,end in non_python_comments(source):
            for offset,line in enumerate(source[start:end].splitlines()):comments.append((source[:start].count('\n')+1+offset,line))
    for line,text in comments:
        match=ALLOW.search(text)
        if match:
            reason=match[2].strip().removesuffix('*/').removesuffix('-->').strip()
            valid=len(reason)>=35 and len(reason.split())>=7 and bool(re.search(r'\bbecause\b',reason,re.I)) and not re.search(r'\b(?:TODO|TBD|FIXME|placeholder)\b',reason,re.I)
            rows.setdefault(line,[]).append((match[1],reason,valid))
    return rows


def scan(path,source,inventory):
    python=path.endswith('.py');notes=annotations(source,python);lines=source.splitlines();found=[];spans=[];comment_columns={}
    if python:
        try:comment_columns={t.start[0]:t.start[1]for t in tokenize.generate_tokens(io.StringIO(source).readline)if t.type==tokenize.COMMENT}
        except tokenize.TokenError:pass
    controls={g:r for r in inventory['controls']for g in r['gtk']};shared=path in inventory['shared_implementations']
    def add(kind,symbol,line,owner='',key=None,start=None,status=None):
        candidates=notes.get(line,[])+notes.get(line-1,[])
        if start is not None:candidates+=notes.get(start,[])+notes.get(start-1,[])
        matching=[r for r in candidates if r[0]==kind]
        valid=next((r for r in matching if r[2]),None)
        reason=valid[1]if valid else None
        status='documented_exception'if valid else'invalid_exception'if matching else status or'unreviewed'
        snippet=lines[line-1].strip()if 0<line<=len(lines)else symbol
        identity='|'.join((path,kind,symbol,owner,key or snippet))
        found.append(dict(id=hashlib.sha256(identity.encode()).hexdigest(),path=path,line=line,kind=kind,symbol=symbol,owner=owner,status=status,reason=reason,invalid_annotation=bool(matching and not valid),snippet=snippet))
    if python:
        try:tree=ast.parse(source)
        except SyntaxError as e:
            add('gtk','syntax-error',e.lineno or 1,key=str(e));return found
        aliases={};fixed_aliases=set()
        for node in ast.walk(tree):
            if isinstance(node,ast.ImportFrom):
                for item in node.names:
                    aliases[item.asname or item.name]=(node.module+'.'+item.name)if node.module else item.name
                    if node.module=='win95lx.shell.widgets'and item.name in('FACE','LIGHT','SHADOW','BLACK','NAVY','TEAL'):fixed_aliases.add(item.asname or item.name)
            elif isinstance(node,ast.Import):
                for item in node.names:
                    if item.asname:aliases[item.asname]=item.name
        def name(node):
            value=ast.unparse(node);head,sep,tail=value.partition('.')
            return (aliases.get(head,head)+(sep+tail if sep else'')).replace('gi.repository.Gtk.','Gtk.')
        def widget(value,node,owner,bound):
            rule=controls.get(value)
            if rule and rule['kind']=='layout':return
            status='shared_implementation'if shared and rule else'shared_adapter'if bound and rule and rule.get('system_dialog_adapter')else None
            add('gtk',value,node.lineno,owner,ast.dump(node,include_attributes=False),status=status)
        def walk(node,owner=(),bound=False):
            if isinstance(node,ast.ClassDef):
                owner=owner+(node.name,);bound=any(name(b)in('win95lx.apps.gtk_controls.SystemDialog','win95lx.apps.gtk_controls.SystemWindow','win95lx.apps.gtk_controls.TextPromptDialog','win95lx.apps.gtk_controls.NoticeDialog')for b in node.bases)
                for base in node.bases:
                    value=name(base)
                    if value.startswith('Gtk.'):widget(value,base,'.'.join(owner),False)
            elif isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):owner=owner+(node.name,)
            if isinstance(node,(ast.Constant,ast.JoinedStr))and isinstance(getattr(node,'value',None),(str,bytes)):
                spans.append((node.lineno,node.end_lineno,'.'.join(owner)))
            if isinstance(node,(ast.Assign,ast.AnnAssign)):
                value=node.value
                if isinstance(value,(ast.Tuple,ast.List))and len(value.elts)in(3,4)and all(isinstance(v,ast.Constant)and isinstance(v.value,(int,float))for v in value.elts):
                    targets=node.targets if isinstance(node,ast.Assign)else[node.target]
                    for target in targets:
                        label=ast.unparse(target)
                        if re.search(r'(?:color|rgba?|background|foreground)$|^(?:FACE|LIGHT|SHADOW|BLACK|WHITE|NAVY|TEAL|RED|GREEN|BLUE)$',label,re.I):
                            fixed_aliases.add(label);add('color','literal-color-binding',node.lineno,'.'.join(owner),ast.dump(node,include_attributes=False))
            if isinstance(node,ast.Call):
                value=name(node.func);parts=value.split('.')
                if parts[0]=='Gtk'and len(parts)==2 and parts[1][:1].isupper()or parts[0]=='Gtk'and len(parts)==3 and parts[2].startswith('new'):
                    widget('.'.join(parts[:2]),node,'.'.join(owner),bound)
                attr=getattr(node.func,'attr','')
                if attr in COLOR_CALLS:
                    # Dynamic Cairo role/asset values aren't fixed colors; GTK
                    # override calls remain manual styling even when dynamic.
                    direct=attr.startswith(('override_','modify_'))or attr in('set_color','set_rgba','set_background_rgba')
                    numeric=bool(node.args)and all(isinstance(a,ast.Constant)and isinstance(a.value,(int,float))for a in node.args)
                    tuple_color=any(isinstance(a,(ast.Tuple,ast.List))and len(a.elts)in(3,4)and all(isinstance(v,ast.Constant)and isinstance(v.value,(int,float))for v in a.elts)for a in node.args)
                    if direct or numeric or tuple_color:add('color',attr,node.lineno,'.'.join(owner),ast.dump(node,include_attributes=False))
                if attr in('fill','text','source')and node.args:
                    last=node.args[-1]
                    if any(isinstance(value,ast.Name)and value.id in fixed_aliases for value in ast.walk(last)):add('color','legacy-color-alias',node.lineno,'.'.join(owner),ast.dump(node,include_attributes=False))
                    if isinstance(last,(ast.Tuple,ast.List))and len(last.elts)in(3,4)and all(isinstance(v,ast.Constant)and isinstance(v.value,(int,float))for v in last.elts):add('color',attr,node.lineno,'.'.join(owner),ast.dump(node,include_attributes=False))
            for child in ast.iter_child_nodes(node):walk(child,owner,bound)
        walk(tree)
    # Literal values, including standalone CSS and CSS embedded in Python/JS.
    scanned_lines=lines
    if not python:
        masked=list(source)
        for start,end in non_python_comments(source):
            for i in range(start,end):
                if masked[i]!='\n':masked[i]=' '
        scanned_lines=''.join(masked).splitlines()
    for number,line in enumerate(scanned_lines,1):
        if python and number in comment_columns:line=line[:comment_columns[number]]
        if not python:
            xml=re.search(r'<object\b[^>]*\bclass=[\"\'](Gtk[A-Z]\w*)',line)
            if xml:add('gtk','Gtk.'+xml[1][3:],number,'GtkBuilder XML')
            for js in re.finditer(r'\bGtk\.([A-Z]\w*)(?:\.new\w*)?\s*\(',line):
                symbol='Gtk.'+js[1];rule=controls.get(symbol)
                if not rule or rule['kind']!='layout':add('gtk',symbol,number,'non-Python GTK')
        values=[m[0]for m in HEX.finditer(line)]
        values += [m[1].strip()for m in CSS.finditer(line)if FIXED.search(m[1])and not HEX.search(m[1])]
        for value in values:
            span=next((s for s in spans if s[0]<=number<=s[1]),None)
            add('color','literal',number,span[2]if span else'',key=line.strip()+'|'+value,start=span[0]if span else None)
    return found


def new_findings(before,after):
    old=Counter(r['id']for r in before if r['status']in('unreviewed','invalid_exception'))
    result=[]
    for row in after:
        if row['status']not in('unreviewed','invalid_exception'):continue
        if old[row['id']]:old[row['id']]-=1
        else:result.append(row)
    return result


def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,stderr=subprocess.DEVNULL)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path);p.add_argument('--new',action='store_true');p.add_argument('--staged-new',action='store_true');a=p.parse_args()
    staged=a.staged_new
    def read(path,index=False):
        if index:return git('show',':'+path).decode()
        return(ROOT/path).read_text()
    inv=json.loads(read('config/control-map.json',staged));baseline=json.loads(git('show','HEAD:config/control-map.json'))
    if staged:paths=[s.decode()for s in git('diff','--cached','--name-only','--diff-filter=ACMR','-z').split(b'\0')if s]
    else:paths=[s.decode()for s in git('ls-files','--cached','--others','--exclude-standard','-z').split(b'\0')if s]
    paths=sorted(set(s for s in paths if Path(s).suffix in EXTENSIONS and (staged or (ROOT/s).is_file())))
    all_rows=[];regressions=[];inputs={};baseline_unreviewed=0
    for path in paths:
        source=read(path,staged);inputs[path]=hashlib.sha256(source.encode()).hexdigest();rows=scan(path,source,inv)
        for row in rows:row['scope']='production'if path.startswith('src/')else'test-fixture'if path.startswith('tests/')else'development'
        all_rows+=rows
        if (staged or a.new)and path.startswith('src/'):
            try:old=git('show','HEAD:'+path).decode()
            except subprocess.CalledProcessError:old=''
            old_rows=scan(path,old,baseline);baseline_unreviewed+=sum(r['status']in('unreviewed','invalid_exception')for r in old_rows)
            regressions+=new_findings(old_rows,rows)
    unreviewed=[r for r in all_rows if r['status']in('unreviewed','invalid_exception')and r['scope']=='production']
    failures=regressions if staged or a.new else unreviewed
    summary=dict(passed=not failures,mode='staged-new'if staged else'new'if a.new else'full-repository',files=len(paths),findings=len(all_rows),production_unreviewed=len(unreviewed),baseline_production_unreviewed=baseline_unreviewed if staged or a.new else None,new_unreviewed=len(regressions)if staged or a.new else None,statuses=dict(Counter(r['status']for r in all_rows)),scope='Authored repository code per Git ignore rules; static risk audit, not rendered defect or acceptance. Production regressions block; tests/dev are reported separately.')
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True)
        with a.output.open('x')as f:json.dump(dict(summary=summary,baseline_commit=git('rev-parse','HEAD').decode().strip(),inventory_sha256=hashlib.sha256(json.dumps(inv,sort_keys=True).encode()).hexdigest(),input_sha256=inputs,findings=all_rows,regressions=regressions),f,indent=2);f.write('\n')
    print(json.dumps(summary))
    if failures:print(json.dumps({'failures':failures if staged else failures[:12]},indent=2))
    return int(bool(failures))
if __name__=='__main__':raise SystemExit(main())
