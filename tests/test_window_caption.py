"""Portable contracts; native raster acceptance has separate sealed evidence."""
import sys,unittest,ast
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import cairo
from win95lx.shell.window_caption import CaptionMetrics,draw
from win95lx.shell.widgets import Painter

class Font:
    height=13
    def glyph(self,char):return 4,((0,0),(1,1))

class CaptionTests(unittest.TestCase):
    def test_variable_caption_hit_edges_share_painted_command_rectangles(self):
        for width,height in ((18,18),(20,20),(23,23),(18,19)):
            layout=CaptionMetrics(width=width,height=height).layout(0,0,600)
            for _,(x,y,w,h),action in layout.buttons:
                for point in ((x,y),(x+w-1,y),(x,y+h-1),(x+w-1,y+h-1)):
                    self.assertEqual(layout.action_at(*point),action)
                self.assertNotEqual(layout.action_at(x+w,y+h-1),action)
                self.assertNotEqual(layout.action_at(x+w-1,y+h),action)
            self.assertEqual(layout.action_at(*layout.system_menu[:2]),'system-menu')
            self.assertIsNone(layout.action_at(600,10))

    def test_actual_gtk_adapter_accepts_new_close_edge_instead_of_maximize(self):
        # Native caption20 grows the close command leftward and downward.
        # The former fixed18px handler misroutes this point to maximize.
        root=Path(__file__).resolve().parents[1]
        tree=ast.parse((root/'src/win95lx/shell/accessories.py').read_text())
        press=next(n for n in ast.walk(tree)if isinstance(n,ast.FunctionDef)and n.name=='press')
        press.body=[n for n in press.body if not isinstance(n,ast.Nonlocal)]
        calls=[]
        scope=dict(variable_caption=True,
            caption_layout=lambda:CaptionMetrics(width=20,height=20).layout(0,0,600),
            window=NS(close=lambda:calls.append('close')),
            toggle_maximize=lambda:calls.append('maximize'),
            minimize=lambda:calls.append('minimize'))
        exec(compile(ast.fix_missing_locations(ast.Module(body=[press],type_ignores=[])),
                     'actual-accessory-caption-input','exec'),scope)
        event=NS(button=1,x=573,y=17)
        self.assertTrue(scope['press'](NS(get_allocated_width=lambda:592),event))
        self.assertEqual(calls,['close'])

    def test_default_geometry_matches_native_normal_window(self):
        v=CaptionMetrics().layout(100,65,512)
        self.assertEqual(v.band,(104,69,504,18))
        self.assertEqual(v.icon,(106,70,16,16))
        self.assertEqual(v.buttons,(('close',(590,71,16,14),'close'),('minimize',(556,71,16,14),'minimize'),('maximize',(572,71,16,14),'maximize')))
        self.assertEqual(v.text,(124,69,426,18))
    def test_golden_realized_metrics_move_and_resize_commands(self):
        v=CaptionMetrics(width=23,height=23,icon_width=20,icon_height=20).layout(100,65,512)
        self.assertEqual(v.band,(104,69,504,23));self.assertEqual(v.icon,(106,70,20,20))
        self.assertEqual(v.buttons,(('close',(585,71,21,19),'close'),('minimize',(541,71,21,19),'minimize'),('maximize',(562,71,21,19),'maximize')))
        self.assertEqual(v.text,(129,69,406,23))
    def test_restore_changes_command_symbol_not_action_or_geometry(self):
        a=CaptionMetrics().layout(0,0,512);b=CaptionMetrics().layout(0,0,512,restored=True)
        self.assertEqual(a.buttons[2][1:],b.buttons[2][1:]);self.assertEqual(b.buttons[2][0],'restore')
    def test_pointer_targets_use_the_same_realized_rectangles_as_painting(self):
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,620,120);p=Painter(cairo.Context(image),Font());hits=[]
        v=CaptionMetrics().layout(100,65,512)
        self.assertTrue(draw(p,'Title',v,hit=lambda *args:hits.append(args),owner='window'))
        self.assertEqual(hits[:2],[(*v.drag,('drag','window')),(*v.system_menu,('system-menu','window'))])
        self.assertEqual([h[:4]for h in hits[2:]],[b[1]for b in v.buttons])
    def test_variable_legacy_fallback_is_explicitly_unqualified(self):
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,620,120);p=Painter(cairo.Context(image),Font())
        self.assertFalse(draw(p,'Title',CaptionMetrics(width=23,height=23).layout(100,65,512)))
    def test_active_and_inactive_use_caption_font_without_double_bolding(self):
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,620,120);p=Painter(cairo.Context(image),Font());font=NS(height=16)
        for active,ink in ((True,'TitleText'),(False,'InactiveTitleText')):
            with patch('win95lx.shell.window_caption.appearance.font',return_value=font),patch.object(p,'text')as text:
                draw(p,'Title',CaptionMetrics(height=23).layout(100,65,512),active=active)
                self.assertEqual(text.call_args.args,('Title',124,72,ink));self.assertEqual(text.call_args.kwargs,{'bold':False,'role':'caption'})
    def test_unprepared_icon_is_rejected_before_any_paint(self):
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,620,120);p=Painter(cairo.Context(image),Font())
        icon=cairo.ImageSurface(cairo.FORMAT_ARGB32,16,16)
        with patch.object(p,'fill')as fill:
            with self.assertRaises(ValueError):draw(p,'Title',CaptionMetrics(icon_width=20).layout(100,65,512),icon=icon)
            fill.assert_not_called()
    def test_bounded_integer_metrics_and_window_geometry(self):
        for value in (True,0,-1,129,1.0):
            with self.assertRaises(ValueError):CaptionMetrics(width=value)
        with self.assertRaises(ValueError):CaptionMetrics(width=7)
        with self.assertRaises(ValueError):CaptionMetrics().layout(0,0,8)
        with self.assertRaises(ValueError):CaptionMetrics().layout(0,False,512)

    def test_actual_shell_consumer_shares_normal_and_maximized_button_targets(self):
        # Compile the actual nonclient section without constructing a GTK app.
        # Native raster and actual guest event tests remain separate gates.
        root=Path(__file__).resolve().parents[1]
        tree=ast.parse((root/'src/win95lx/shell/app.py').read_text())
        cls=next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=='Shell')
        method=next(n for n in cls.body if isinstance(n,ast.FunctionDef)and n.name=='window')
        stop=next(i for i,n in enumerate(method.body)if isinstance(n,ast.If)and isinstance(n.test,ast.Name)and n.test.id=='explorer')
        method.body=method.body[:stop]
        code=compile(ast.fix_missing_locations(ast.Module(body=[method],type_ignores=[])),'actual-shell-nonclient','exec')
        from win95lx.control_panel.theme_appearance import appearance
        scope={'appearance':appearance,'computer_view':NS(geometry=lambda w:(w.x,w.y,w.width,w.height)), 'window_icon':lambda *_:None}
        exec(code,scope)
        for bounds,maximized in (((100,65,512,461),False),((-4,-4,808,580),True)):
            win=NS(kind='computer',x=bounds[0],y=bounds[1],width=bounds[2],height=bounds[3],title='My Computer',restored_bounds=(100,65,512,461)if maximized else None)
            targets=[];shell=NS(images={},state=NS(active=win),canvas_activation=NS(canvas_active=lambda:True),hit=lambda *args:targets.append(args))
            surface=cairo.ImageSurface(cairo.FORMAT_RGB24,800,600);p=Painter(cairo.Context(surface),Font())
            with patch.object(p,'caption_button',wraps=p.caption_button)as painted:
                scope['window'](shell,p,win)
                expected=CaptionMetrics().layout(*bounds[:3],restored=maximized)
                commands=[t for t in targets if t[-1][0]in('close','minimize','maximize')]
                self.assertEqual([t[:4]for t in commands],[r for _,r,_ in expected.buttons])
                for call,(_,rect,_)in zip(painted.call_args_list,expected.buttons):
                    self.assertEqual(call.args[1:],rect[:2]);self.assertEqual(call.kwargs,{'width':rect[2],'height':rect[3]})

    def test_warm_geometry_and_paint_need_no_filesystem_reads(self):
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,620,120);p=Painter(cairo.Context(image),Font())
        with patch.object(Path,'open',side_effect=AssertionError('unexpected caption I/O')):
            for _ in range(3):
                self.assertTrue(draw(p,'Title',CaptionMetrics().layout(100,65,512)))

    def test_resolved_raster_icon_is_painted_and_qualified_in_realized_caption(self):
        from win95lx.assets.icon_stretch import prepare
        from win95lx.assets.live_regions import LiveContext
        source=[(0,0,0,0)]*256;source[2*16+4]=(128,128,128,255)
        palette=[(0,0,0)]*256;palette[8]=(192,223,192);palette[240]=(11,23,47);palette[248]=(128,128,128)
        icon=prepare(source).resolve(8,palette)
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,620,120);context=LiveContext(cairo.Context(image),620,120);p=Painter(context,Font())
        layout=CaptionMetrics(width=23,height=23,icon_width=20,icon_height=20).layout(100,65,512)
        draw(p,'Title',layout,icon=icon)
        image.flush();raw=image.get_data();stride=image.get_stride();x,y,w,h=layout.icon
        context.region.mask.flush();coverage=context.region.mask.get_data();cs=context.region.mask.get_stride()
        for yy in range(h):
            for xx in range(w):
                offset=(y+yy)*stride+(x+xx)*4;rgb=bytes(raw[offset+i]for i in((2,1,0)if sys.byteorder=='little'else(1,2,3)))
                self.assertEqual(rgb,icon.prepared.rgb[(yy*w+xx)*3:(yy*w+xx)*3+3])
                self.assertEqual(bytes(coverage[(y+yy)*cs+x+xx:(y+yy)*cs+x+xx+1]),b'\xff')

if __name__=='__main__':unittest.main()
