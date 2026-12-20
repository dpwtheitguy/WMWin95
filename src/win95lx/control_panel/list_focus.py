"""Prepared APPWIZ ListBox focus operation for the measured stock20 DC.

Native visible-list probes establish PATINVERT with a two-color dotted brush:
WindowText and Window are the DC's monochrome brush colors. Prepared classic
and IE4 references use a solid Window brush; the prepared Plus reference uses
the dotted brush. These are measured configurations, not a claim that installing
Plus alone changes the GDI operation. This is not RGB
inversion, nor a global focus-ring policy. Unavailable device indices remain
unqualified instead of borrowing colors from an unrelated palette.
"""
from dataclasses import dataclass
from functools import lru_cache
import cairo
from win95lx.control_panel.theme_preferences import native_256_component

@dataclass
class ListFocus:
 background: object
 text: object
 empty: object

 def draw(self,p,label,text_x,text_y,rect,origin,*,empty=False):
  x,y,w,h=rect;cr=p.cr;cr.save()
  for box in ((x,y,w,1),(x,y+h-1,w,1),(x,y+1,1,h-2),(x+w-1,y+1,1,h-2)):
   cr.rectangle(*box)
  cr.clip()
  # A list's brush origin stays fixed when its selected row changes.
  matrix=cairo.Matrix(x0=-origin[0],y0=-origin[1])
  background=self.empty if empty else self.background
  background.set_matrix(matrix);self.text.set_matrix(matrix)
  if hasattr(cr,'qualify'):cr.qualify()
  cr.set_source(background);cr.paint()
  cr.set_source(self.text)
  for char in label:
   advance,points=p.font.glyph(char)
   for xx,yy in points:cr.rectangle(int(text_x+xx),int(text_y+yy),1,1)
   text_x+=advance
  cr.fill();cr.restore()

def device_index(logical):return logical if logical<10 else logical+236

@lru_cache(maxsize=128)
def _prepared(palette,indices,dotted):
 def color(index):
  if not(index<10 or index>=246):raise ValueError('Unmodeled middle device palette index.')
  logical=index if index<10 else index-236
  return tuple(native_256_component(v)for v in palette[logical])
 def pattern(source):
  ink,background=indices[:2];surface=cairo.ImageSurface(cairo.FORMAT_RGB24,2,2);cr=cairo.Context(surface)
  for y in range(2):
   for x in range(2):
    rgb=color(source^(background if not dotted or (x+y)&1 else ink))
    cr.set_source_rgb(*(v/255 for v in rgb));cr.rectangle(x,y,1,1);cr.fill()
  result=cairo.SurfacePattern(surface);result.set_extend(cairo.EXTEND_REPEAT);result.set_filter(cairo.FILTER_NEAREST);return result
 try:return ListFocus(pattern(indices[2]),pattern(indices[3]),pattern(indices[1]))
 except ValueError:return None

def prepare(state,*,dotted=False):
 if state is None:return None
 palette=tuple(state.palette)
 try:
  ink,background,text=(device_index(palette.index(state.effective[role]))for role in ('WindowText','Window','HilightText'))
  tile=state.indices['Hilight']
  if len(tile)!=64 or len(set(tile))!=1:return None
  return _prepared(palette,(ink,background,tile[0],text),bool(dotted))
 except (KeyError,ValueError):return None


def prepare_combo(state,*,dotted=False):
 """Closed ComboBox DC uses selection colors, unlike the APPWIZ list DC."""
 if state is None:return None
 palette=tuple(state.palette)
 try:
  ink,background=(device_index(palette.index(state.effective[role]))for role in ('HilightText','Hilight'))
  tile=state.indices['Hilight']
  if len(tile)!=64 or len(set(tile))!=1:return None
  return _prepared(palette,(ink,background,tile[0],ink),bool(dotted))
 except (KeyError,ValueError):return None
