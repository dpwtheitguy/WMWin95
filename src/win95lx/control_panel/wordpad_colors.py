"""Native WordPad color ownership; fixed artwork is handled separately."""
def caret_color(runtime):
 state=runtime.color_state
 if state is None:return runtime.display_color('WindowText')
 tile=state.indices.get('Window')
 if not isinstance(tile,bytes)or len(tile)!=64 or len(set(tile))!=1:
  return runtime.display_color('WindowText')
 index=tile[0]^255
 if not(index<10 or index>=246):return runtime.display_color('WindowText')
 from win95lx.control_panel.theme_preferences import native_256_component
 return tuple(native_256_component(v)for v in state.palette[index if index<10 else index-236])

def css(runtime):
 from win95lx.control_panel.theme_appearance import DEFAULT_COLORS
 if runtime.values['colors']==DEFAULT_COLORS:return b''
 c={role:'#%02x%02x%02x'%runtime.display_color(role)for role in runtime.values['colors']}
 state=getattr(runtime,'color_state',None)
 if state is not None and isinstance(state.brushes['Window'],tuple):c['Window']='#%02x%02x%02x'%state.brushes['Window']
 c['Caret']='#%02x%02x%02x'%caret_color(runtime)
 return ('''
.win95-wordpad, .win95-wordpad .toolbar, .win95-wordpad .status {{
 background-color:{ButtonFace};color:{ButtonText};
}}
.win95-wordpad menubar {{background:{Menu};color:{MenuText};}}
.win95-wordpad .toolbar {{border-top-color:{ButtonHilight};border-bottom-color:{ButtonShadow};}}
.win95-wordpad .toolbar button, .win95-wordpad .toolbar button.wordpad-command {{
 background:{ButtonFace};color:{ButtonText};
}}
.win95-wordpad .toolbar entry {{background:{Window};color:{WindowText};}}
.win95-wordpad textview, .win95-wordpad textview text {{
 background:{Window};color:{WindowText};caret-color:{Caret};
}}
.win95-wordpad textview text selection {{background:{Hilight};color:{HilightText};}}
.win95-wordpad .status {{border-top-color:{ButtonShadow};}}
.win95-wordpad scrolledwindow.wordpad-editor {{border-color:{WindowFrame} {ButtonFace} {ButtonFace} {WindowFrame};}}
.win95-wordpad .wordpad-editor-frame {{border-color:{ButtonShadow} {ButtonHilight} {ButtonFace} {ButtonShadow};}}
'''.format(**c)).encode('ascii')


def draw_editor_bottom(p,width,y):
 if type(width)is not int or width<2 or type(y)is not int or y<0:
  raise ValueError('Invalid WordPad editor bottom bounds.')
 p.fill(0,y,width,1,'ButtonLight')
 p.fill(0,y,1,1,'ButtonShadow')
 p.fill(width-1,y,1,1,'ButtonHilight')


def draw_editor_side(p,width,y,height,*,right=False):
 """The two CSS owners meet at the measured outer editor edge columns."""
 if right:
  p.fill(width-2,y,1,height,'ButtonFace')
  inner_top=max(y,5)
  if y+height>inner_top:p.fill(width-2,inner_top,1,y+height-inner_top,'ButtonLight')
  p.fill(width-1,y,1,height,'ButtonHilight')
 else:p.fill(0,y,1,height,'ButtonShadow')


def draw_toolbar_background(p,width,height,children):
 """Paint the known band roles, excluding every child-owned rectangle.

 Children are disjoint GtkBox allocations. Excluding them is essential: the
 parent's independent coverage must never protect later ordinary child art.
 """
 import cairo
 p.cr.save()
 try:
  p.cr.new_path();p.cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
  p.cr.rectangle(0,0,width,height)
  for x,y,w,h in children:p.cr.rectangle(x,y,w,h)
  p.cr.clip()
  p.fill(0,0,width,height,'ButtonFace')
  p.fill(0,0,width,1,'ButtonHilight')
  p.fill(0,height-1,width,1,'ButtonShadow')
 finally:p.cr.restore()


def draw_toolbar_button_border(p,pressed=False):
 """Measured toolbar soft edge; ordinary command buttons keep ButtonLight."""
 p.bevel(0,0,23,22,pressed)
 if not pressed:
  p.fill(1,1,20,1,'ButtonFace')
  p.fill(1,1,1,19,'ButtonFace')
