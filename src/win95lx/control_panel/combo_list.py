"""Measured ComboLBox viewport; drawing and hit geometry share one model.

The initial13px/16px WordPad size-list profiles need independent native gates.
Colors use native system roles, including the popup's white-highlight trough.
This module does not install a GTK input grab or claim a complete ComboBox.
"""
from dataclasses import dataclass
from win95lx.shell.combo_box import ComboBox
from win95lx.shell.scrollbar import VerticalScrollbar,draw_scrollbar_face


def opening_selection(choices,text):
    """Native editable ComboBox opens at the first matching text prefix.

    A valid custom size need not match a list row. Keep that state unselected
    rather than silently turning18.5 into8. Native7 completes to72 on opening.
    """
    prefix=text.casefold()
    return next((i for i,label in enumerate(choices)if label.casefold().startswith(prefix)),-1)


@dataclass
class ComboList:
    model: ComboBox
    width: int
    scrollbar_width: int=13
    max_rows: int=13
    scroll: int=0

    def __post_init__(self):
        if (type(self.width)is not int or self.width<self.scrollbar_width+4
                or self.scrollbar_width not in (13,16)
                or type(self.max_rows)is not int or not 1<=self.max_rows<=40
                or not self.model.choices or len(self.model.choices)>4096
                or type(self.model.value)is not int or not -1<=self.model.value<len(self.model.choices)
                or any(not isinstance(s,str)or any(c in s for c in('\n','\r','\0'))for s in self.model.choices)):
            raise ValueError('Invalid combo list profile.')
        self.scroll=max(0,min(self.scroll,self.maximum))

    @property
    def rows(self):return min(self.max_rows,len(self.model.choices))
    @property
    def height(self):return self.rows*self.model.row_height+2
    @property
    def maximum(self):return len(self.model.choices)-self.rows
    @property
    def gutter(self):return self.scrollbar_width if self.maximum else 0
    @property
    def bar(self):
        return VerticalScrollbar.for_page(self.height-2,self.maximum,self.rows,self.scrollbar_width)

    def open(self):
        self.model.open()
        self.scroll=max(0,min(self.model.value,self.maximum))

    def row_at(self,x,y):
        if 1<=x<self.width-1-self.gutter and 1<=y<self.height-1:
            return self.scroll+int((y-1)//self.model.row_height)
        return None

    def reveal(self):
        self.scroll=max(0,min(self.maximum,self.scroll,self.model.value))
        self.scroll=max(self.scroll,self.model.value-self.rows+1)

    def step(self,delta):
        self.model.step(delta);self.reveal()

    def draw(self,p,x=0,y=0,*,focus_pattern=None):
        p.cr.save()
        try:
            p.cr.rectangle(x,y,self.width,self.height);p.cr.clip()
            p.fill(x,y,self.width,self.height,'WindowFrame')
            client=self.width-2-self.gutter
            p.fill(x+1,y+1,client,self.height-2,'Window')
            p.cr.save()
            try:
                p.cr.rectangle(x+1,y+1,client,self.height-2);p.cr.clip()
                for row,label in enumerate(self.model.choices[self.scroll:self.scroll+self.rows]):
                    top=y+1+row*self.model.row_height
                    selected=self.scroll+row==self.model.value
                    if selected:p.fill(x+1,top,client,self.model.row_height,'Hilight')
                    p.text(label,x+3,top,'HilightText'if selected else'WindowText')
                    if selected and focus_pattern is not None:
                        focus_pattern.draw(p,label,x+3,top,
                                           (x+1,top,client,self.model.row_height),
                                           (x+1,y+1))
            finally:p.cr.restore()
            if self.gutter:
                bar=self.bar;bx=x+self.width-1-self.gutter;by=y+1
                # Native ComboLBox trough follows ButtonHilight even when the
                # logical Scrollbar color is different. Keep this explicit.
                p.fill(bx,by,self.gutter,bar.height,'ButtonHilight')
                for offset,height,direction in ((0,bar.arrow,'up'),(bar.thumb_top(self.scroll),bar.thumb,None),(bar.height-bar.arrow,bar.arrow,'down')):
                    draw_scrollbar_face(p,bx,by+offset,self.gutter,height,light_outer=True)
                    if direction:
                        widths=(1,3,5)if self.gutter==13 else(1,3,5,7)
                        if direction=='down':widths=tuple(reversed(widths))
                        for n,width in enumerate(widths):
                            p.fill(bx+(self.gutter-width)//2,by+offset+(5 if self.gutter==13 else 6)+n,width,1,'ButtonText')
        finally:p.cr.restore()
