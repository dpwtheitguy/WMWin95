"""The native preview Edit exposes290 pixels of text,including its end margin."""
import ast
from pathlib import Path
from types import SimpleNamespace as NS
import unittest
ROOT=Path(__file__).resolve().parents[1]


def draw(text,*,cursor=None,first=0):
    tree=ast.parse((ROOT/'src/win95lx/apps/theme_previews.py').read_text())
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=='ThemePreviews')
    method=next(n for n in cls.body if isinstance(n,ast.FunctionDef)and n.name=='draw_edit')
    namespace={'EDIT':(24,235,296,23),'outline':lambda *a:None}
    exec(compile(ast.fix_missing_locations(ast.Module(body=[method],type_ignores=[])),'<actual-preview-edit>','exec'),namespace)
    text_calls=[];clips=[]
    p=NS(bevel=lambda *a:None,fill=lambda *a:None,font=NS(width=len),
         cr=NS(save=lambda:None,restore=lambda:None,rectangle=lambda *a:clips.append(a),clip=lambda:None),
         text=lambda *a:text_calls.append(a))
    cursor=len(text)if cursor is None else cursor
    subject=NS(edit=NS(text=text,cursor=cursor,selection=(0,len(text))),text_first=first,focus='list',caret=False)
    namespace['draw_edit'](subject,p)
    return subject,text_calls,clips


class PreviewEditScroll(unittest.TestCase):
    def test_native_289_and_290_pixel_suffixes_remain_visible(self):
        for length in (287,288,289,290):
            with self.subTest(length=length):
                subject,text,clips=draw('x'*length)
                self.assertEqual(subject.text_first,0)
                self.assertEqual(text[0][0],'x'*length)
                self.assertEqual(clips,[(27,238,290,13)])

    def test_scroll_starts_only_after_the_actual_clip_width(self):
        for length in (291,300,600):
            with self.subTest(length=length):
                subject,text,_=draw('x'*length)
                self.assertEqual(subject.text_first,length-290)
                self.assertEqual(len(text[0][0]),290)

    def test_home_restores_the_beginning_of_a_scrolled_name(self):
        subject,text,_=draw('x'*300,cursor=0,first=10)
        self.assertEqual(subject.text_first,0);self.assertEqual(len(text[0][0]),300)

    def test_leftward_caret_cannot_remain_before_the_viewport(self):
        subject,_,_=draw('x'*300,cursor=4,first=10)
        self.assertEqual(subject.text_first,4)


if __name__=='__main__':unittest.main()
