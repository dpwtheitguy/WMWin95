"""Static label ink measured separately from tab/button ink in native Plus."""
import ast,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def labels(tab,colors):
    tree=ast.parse((ROOT/'src/win95lx/apps/theme_previews.py').read_text());cls=next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=='ThemePreviews');draw=next(n for n in cls.body if isinstance(n,ast.FunctionDef)and n.name=='draw')
    # Execute the real three label paint operations without GTK/window lifecycle.
    calls=[n for n in draw.body if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Attribute)and isinstance(n.value.func.value,ast.Name)and n.value.func.value.id=='p'and n.value.func.attr in('text','menu_text')and len(n.value.args)>1 and isinstance(n.value.args[1],ast.Constant)and n.value.args[1].value==24]
    if len(calls)!=3:raise AssertionError('Native static-label inventory changed.')
    rows=[]
    class Painter:
        def text(self,label,x,y,role):rows.append((label,x,y,role,colors.get(role,role)))
        def menu_text(self,label,x,y,role,underline):self.text(label,x,y,role)
    namespace={'p':Painter(),'self':type('Page',(),{'tab':tab})()};exec(compile(ast.fix_missing_locations(ast.Module(body=calls,type_ignores=[])),'<actual-preview-static-labels>','exec'),namespace);return rows

class PreviewStaticLabels(unittest.TestCase):
    def test_native_contrast_uses_window_text_on_every_page(self):
        for tab in range(3):
            with self.subTest(tab=tab):
                rows=labels(tab,{'WindowText':(255,0,0),'ButtonText':(0,0,255)})
                self.assertTrue(all(row[3:] == ('WindowText',(255,0,0))for row in rows))
    def test_labels_and_measured_origins_stay_unchanged(self):
        for tab in range(3):
            self.assertEqual([row[:3]for row in labels(tab,{})],[(('Mouse pointer type:','Sound event:','Visual element:')[tab],24,62),('File Name:',24,220),(('Preview:','Icon:','Picture:')[tab],24,269)])
    def test_role_resolves_live_values_instead_of_a_literal_color(self):
        for rgb in [(0,0,0),(32,128,64),(255,0,0)]:
            self.assertTrue(all(row[4]==rgb for row in labels(2,{'WindowText':rgb,'ButtonText':(0,0,255)})))

class AppearanceLifetime(unittest.TestCase):
    def subject(self):
        from types import SimpleNamespace
        tree=ast.parse((ROOT/'src/win95lx/apps/theme_previews.py').read_text());cls=next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=='ThemePreviews');methods=[n for n in cls.body if isinstance(n,ast.FunctionDef)and n.name in('watch_appearance','redraw_appearance','unwatch_appearance','dispose')]
        state=SimpleNamespace(listeners=[]);ns={'appearance':state};exec(compile(ast.fix_missing_locations(ast.Module(body=[ast.ClassDef(name='Subject',bases=[],keywords=[],body=methods,decorator_list=[])],type_ignores=[])),'<actual-preview-listener-lifetime>','exec'),ns)
        w=ns['Subject']();w.draws=0;w.live=True
        def redraw():w.draws+=1
        w.area=SimpleNamespace(queue_draw=redraw);w.stop=lambda:None;w.caret_timer=0;w.owner=SimpleNamespace(previews_window=w,get_mapped=lambda:False);w.selection=[2,3,4];w.focus='edit';return w,state
    def test_notifications_queue_existing_window_without_changing_input_state(self):
        w,state=self.subject();w.watch_appearance();state.listeners[0]();self.assertEqual(w.draws,1);self.assertEqual(w.selection,[2,3,4]);self.assertEqual(w.focus,'edit')
    def test_duplicate_watch_does_not_accumulate_callbacks(self):
        w,state=self.subject();w.watch_appearance();w.watch_appearance();self.assertEqual(len(state.listeners),1)
    def test_dispose_removes_only_its_callback_and_is_repeatable(self):
        w,state=self.subject();other=lambda:None;state.listeners.append(other);w.watch_appearance();w.dispose();w.dispose();self.assertEqual(state.listeners,[other]);self.assertIsNone(w.owner.previews_window);self.assertFalse(w.live)
    def test_later_notifications_do_not_draw_a_disposed_window(self):
        w,state=self.subject();w.watch_appearance();w.dispose()
        for callback in state.listeners:callback()
        self.assertEqual(w.draws,0)
    def test_callback_captured_before_dispose_cannot_redraw_after_it(self):
        w,state=self.subject();w.watch_appearance();pending=tuple(state.listeners);w.dispose()
        for callback in pending:callback()
        self.assertEqual(w.draws,0)
