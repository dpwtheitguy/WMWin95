import unittest
from audit_gtk_usage import scan,new_findings
INV={'shared_implementations':['shared.py'],'controls':[{'gtk':['Gtk.Button','Gtk.Entry'],'kind':'control','system_dialog_adapter':True},{'gtk':['Gtk.Dialog'],'kind':'control','system_dialog_adapter':False},{'gtk':['Gtk.Box'],'kind':'layout'}]}
REASON='because this original icon mask uses fixed white alpha coverage rather than a visible system surface.'
def rows(code,path='src/app.py'):return scan(path,code,INV)
class AuditTests(unittest.TestCase):
 def test_raw_widget_found_with_alias(self):
  value=rows('from gi.repository import Gtk as G\nx=G.Button.new_with_label("OK")');self.assertEqual((value[0]['symbol'],value[0]['status']),('Gtk.Button','unreviewed'))
 def test_static_window_query_is_not_construction(self):self.assertEqual(rows('Gtk.Window.list_toplevels()'),[])
 def test_shared_adapter_is_recorded_without_exception(self):
  value=rows('from gi.repository import Gtk\nfrom win95lx.apps.gtk_controls import SystemDialog\nclass App(SystemDialog):\n def build(self): return Gtk.Entry()');self.assertEqual(value[0]['status'],'shared_adapter')
 def test_local_css_literal_detected(self):self.assertEqual(rows('STYLE="entry {background:#c0c0c0;}"')[0]['kind'],'color')
 def test_named_css_color_detected(self):self.assertEqual(rows('STYLE="entry {color:white;}"')[0]['status'],'unreviewed')
 def test_manual_cairo_literal_detected(self):self.assertEqual(rows('cr.set_source_rgb(1,1,1)')[0]['kind'],'color')
 def test_dynamic_cairo_role_not_fixed_literal(self):self.assertEqual(rows('cr.set_source_rgb(*(c/255 for c in color))'),[])
 def test_inline_exception_reason(self):
  value=rows('cr.set_source_rgb(1,1,1) # win95lx-theme-allow[color]: '+REASON);self.assertEqual(value[0]['status'],'documented_exception')
 def test_multiline_css_reason_scoped_to_constant(self):
  value=rows('# win95lx-theme-allow[color]: '+REASON+'\nSTYLE="""\nentry { color:white; }\nbutton {color:#fff;}\n"""\nOTHER="button {color:black;}"');self.assertEqual([r['status']for r in value],['documented_exception','documented_exception','unreviewed'])
 def test_reason_does_not_cover_unrelated_next_statement(self):
  value=rows('# win95lx-theme-allow[color]: '+REASON+'\ncr.set_source_rgb(1,1,1)\ncr.set_source_rgb(0,0,0)');self.assertEqual([r['status']for r in value],['documented_exception','unreviewed'])
 def test_wrong_exception_kind_does_not_waive_widget(self):self.assertEqual(rows('# win95lx-theme-allow[color]: '+REASON+'\nx=Gtk.Entry()')[0]['status'],'unreviewed')
 def test_placeholder_reason_invalid(self):self.assertEqual(rows('# win95lx-theme-allow[color]: because TODO replace this color with something appropriate later\ncr.set_source_rgb(1,1,1)')[0]['status'],'invalid_exception')
 def test_missing_because_invalid(self):self.assertEqual(rows('# win95lx-theme-allow[color]: This mask is a fixed original image and never a themed window surface\ncr.set_source_rgb(1,1,1)')[0]['status'],'invalid_exception')
 def test_marker_in_string_not_documentation(self):self.assertEqual(rows('doc="# win95lx-theme-allow[gtk]: '+REASON+'"\nx=Gtk.Entry()')[0]['status'],'unreviewed')
 def test_ordinary_comment_color_not_code(self):self.assertEqual(rows('# Existing gray was #c0c0c0 before migrating\nx=3'),[])
 def test_removed_exception_fails_new_gate(self):
  before=rows('# win95lx-theme-allow[color]: '+REASON+'\ncr.set_source_rgb(1,1,1)');after=rows('cr.set_source_rgb(1,1,1)');self.assertEqual(len(new_findings(before,after)),1)
 def test_duplicate_new_calls_not_hidden_by_baseline(self):self.assertEqual(len(new_findings(rows('Gtk.Entry()'),rows('Gtk.Entry()\nGtk.Entry()'))),1)
 def test_unchanged_legacy_stays_visible_without_regression(self):
  value=rows('Gtk.Entry()');self.assertEqual(value[0]['status'],'unreviewed');self.assertEqual(new_findings(value,value),[])
 def test_builder_xml_requires_review(self):self.assertEqual(rows('<object class="GtkButton"/>','src/app.ui')[0]['symbol'],'Gtk.Button')

 def test_js_marker_string_cannot_waive(self):
  code='const fake="// win95lx-theme-allow[gtk]: '+REASON+'";\nconst x=new Gtk.Entry();'
  self.assertEqual(rows(code,'src/ui.js')[0]['status'],'unreviewed')
 def test_nonpython_comment_colors_are_not_runtime_values(self):self.assertEqual(rows('/* previous background:#fff; */','src/ui.css'),[])
 def test_css_exception_comment_is_scoped(self):
  code='/* win95lx-theme-allow[color]: '+REASON+' */\nentry{color:white;}\nbutton{color:black;}'
  self.assertEqual([r['status']for r in rows(code,'src/ui.css')],['documented_exception','unreviewed'])

 def test_literal_color_binding_requires_reason(self):self.assertEqual(rows('FACE=(192,192,192)')[0]['symbol'],'literal-color-binding')
 def test_legacy_imported_color_alias_use_is_visible(self):
  value=rows('from win95lx.shell.widgets import FACE as F\np.fill(0,0,30,30,F)');self.assertEqual(value[0]['symbol'],'legacy-color-alias')
 def test_geometry_tuple_is_not_color_binding(self):self.assertEqual(rows('bounds=(0,0,200,100)'),[])
 def test_gdk_rgba_literal_requires_reason(self):self.assertEqual(rows('color=Gdk.RGBA(0,0,0,1)')[0]['kind'],'color')

 def test_conditional_legacy_color_aliases_are_not_hidden(self):
  value=rows('from win95lx.shell.widgets import BLACK,LIGHT\np.text("Row",3,1,LIGHT if selected else BLACK)');self.assertEqual(value[0]['symbol'],'legacy-color-alias')

class IndexAuditTests(unittest.TestCase):
 def test_index_color_not_masked_by_unstaged_exception_or_missing_worktree_file(self):
  import tempfile,subprocess,json,io
  from pathlib import Path
  from contextlib import redirect_stdout
  from unittest.mock import patch
  import audit_gtk_usage as audit
  with tempfile.TemporaryDirectory()as tmp:
   root=Path(tmp);(root/'src').mkdir();(root/'config').mkdir();(root/'config/control-map.json').write_text(json.dumps(INV));css=root/'src/dialog.css';css.write_text('entry{}')
   def git(*args):subprocess.run(['git',*args],cwd=root,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   git('init');git('add','.');git('-c','user.name=QA','-c','user.email=qa@example.invalid','commit','-m','baseline')
   css.write_text('entry{color:white;}');git('add','src/dialog.css');css.unlink()
   with patch.object(audit,'ROOT',root),patch('sys.argv',['audit','--staged-new']),redirect_stdout(io.StringIO()):self.assertEqual(audit.main(),1)
   css.write_text('/* win95lx-theme-allow[color]: '+REASON+' */\nentry{color:white;}')
   with patch.object(audit,'ROOT',root),patch('sys.argv',['audit','--staged-new']),redirect_stdout(io.StringIO()):self.assertEqual(audit.main(),1)
   git('add','src/dialog.css')
   with patch.object(audit,'ROOT',root),patch('sys.argv',['audit','--staged-new']),redirect_stdout(io.StringIO()):self.assertEqual(audit.main(),0)
