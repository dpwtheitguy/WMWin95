"""Measured read-only ComboBox frame/client. Popup input belongs to its owner.

Candidate geometry: Date/Time75/362x21,16px arrow,prepared OSR2.5 profiles.
Birth arrow metrics are separate from current popup metrics. Wider metrics and
non-indexed focus output require their own native acceptance.
The owner must supply an independently qualified focus pattern; profile name
alone is insufficient. Integration is held by the native activation-history gate.
"""
from dataclasses import dataclass
from win95lx.shell.scrollbar import draw_scrollbar_face


@dataclass(frozen=True)
class ComboField:
    rect: tuple
    arrow: int=16

    def __post_init__(self):
        if (len(self.rect)!=4 or any(type(v)is not int for v in self.rect)
                or type(self.arrow)is not int or not 8<=self.arrow<=64
                or self.rect[2]<self.arrow+8 or self.rect[3]!=21):
            raise ValueError('Invalid closed combo geometry.')

    @property
    def client(self):
        x,y,w,h=self.rect
        return x+2,y+2,w-self.arrow-4,h-4

    @property
    def selection(self):
        x,y,w,h=self.client
        return x+1,y+1,w-2,h-2

    def draw(self,p,label,*,focused=False,expanded=False,focus_pattern=None):
        x,y,w,h=self.rect;cr=p.cr
        cr.save()
        try:
            cr.rectangle(x,y,w,h);cr.clip()
            p.fill(x+2,y+2,w-4,h-4,'Window')
            p.fill(x,y,w-1,1,'ButtonShadow');p.fill(x,y,1,h-1,'ButtonShadow')
            p.fill(x+w-1,y,1,h,'ButtonHilight');p.fill(x,y+h-1,w,1,'ButtonHilight')
            p.fill(x+1,y+1,w-3,1,'ButtonDkShadow');p.fill(x+1,y+1,1,h-3,'ButtonDkShadow')
            p.fill(x+w-2,y+1,1,h-2,'ButtonLight');p.fill(x+1,y+h-2,w-2,1,'ButtonLight')
            ax=x+w-self.arrow-2;ay=y+2
            draw_scrollbar_face(p,ax,ay,self.arrow,h-4,light_outer=True)
            for row,width in enumerate((7,5,3,1)):
                p.fill(ax+(self.arrow-width)//2,ay+6+row,width,1,'ButtonText')
            cr.save()
            try:
                cr.rectangle(*self.client);cr.clip()
                selected=focused and not expanded
                if selected:p.fill(*self.selection,'Hilight')
                p.text(label,x+4,y+4,'HilightText'if selected else'WindowText')
                if selected and focus_pattern is not None:
                    focus_pattern.draw(p,label,x+4,y+4,self.selection,self.selection[:2])
            finally:cr.restore()
        finally:cr.restore()
