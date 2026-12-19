"""Measured OSR2.5 desktop menu profiles; no configuration inheritance claims."""
from dataclasses import dataclass
from functools import lru_cache
from win95lx.shell.widgets import menu_frame
from win95lx.control_panel.theme_appearance import appearance
from win95lx.shell.command_button import parse_label

@dataclass(frozen=True)
class Row:
 label:str
 command:str=''
 enabled:bool=True
 children:tuple=()
 checked:bool=False
 reason:str=''

ARRANGE=(Row('by &Name','sort-name'),Row('by &Type','sort-type'),Row('by Si&ze','sort-size'),Row('by &Date','sort-date'),None,Row('&Auto Arrange','auto-arrange'))
ACTIVE=(Row('View As &Web Page','active-web'),Row('&Customize my Desktop...','active-customize'),Row('&Update Now','active-update'))
def rows(profile='ie4',*,paste=False,paste_shortcut=False,new=(),auto_arrange=False):
 if profile not in ('classic','ie4','plus'):raise ValueError('Unknown desktop menu reference profile.')
 arrange=tuple(Row(r.label,r.command,r.enabled,r.children,auto_arrange if r.command=='auto-arrange'else r.checked,r.reason)if r else None for r in ARRANGE)
 result=[Row('Arrange &Icons',children=arrange),Row('Lin&e up Icons'if profile=='classic'else'Line &Up Icons','line-up'),None]
 if profile!='classic':result=[Row('&Active Desktop',children=ACTIVE),None,*result,Row('Re&fresh','refresh'),None]
 result.extend((Row('&Paste','paste',paste),Row('Paste &Shortcut','paste-shortcut',paste_shortcut),None,Row('Ne&w'if profile=='classic'else'&New',children=new or (Row('&Folder','new-folder'),Row('&Shortcut','new-shortcut'))),None,Row('P&roperties','properties')))
 return tuple(result)

def dimensions(items,width):return width,6+sum(9 if r is None else 17 for r in items)
def draw(p,x,y,items,width,selected=None):
 _,height=dimensions(items,width);menu_frame(p,x,y,width,height);p.fill(x+width-1,y,1,1,'ButtonDkShadow');p.fill(x,y+height-1,1,1,'ButtonDkShadow');top=y+3;hit=[]
 for index,row in enumerate(items):
  if row is None:
   p.fill(x+3,top+3,width-6,1,'ButtonShadow');p.fill(x+3,top+4,width-6,1,'ButtonHilight');top+=9;continue
  active=index==selected and row.enabled
  if active:p.fill(x+3,top,width-6,17,'Hilight')
  text,mnemonic=parse_label(row.label);color='HilightText' if active else 'MenuText' if row.enabled else 'GrayText'
  def paint(dx,dy,c):
   p.text(text,x+24+dx,top+1+dy,c)
   if mnemonic is not None:p.fill(x+24+dx+p.font.width(text[:mnemonic]),top+13+dy,p.font.width(text[mnemonic]),1,c)
  if not row.enabled and not active and appearance.color('Menu')==appearance.color('ButtonFace'):paint(1,1,'ButtonHilight')
  paint(0,0,color)
  if row.children:
   for column,size in enumerate((7,5,3,1)):p.fill(x+width-13+column,top+4+column,1,size,color)
  if row.checked:
   for xx,yy in enumerate((7,8,9,8,7,6,5)):p.fill(x+9+xx,top+yy,1,3,color)
  hit.append((index,x+3,top,width-6,17,row));top+=17
 return tuple(hit)

@lru_cache(maxsize=1)
def _native_item_type():
 from gi.repository import Gtk
 class NativeItem(Gtk.MenuItem):
  def do_get_preferred_height(self):return self._native_height,self._native_height
  def do_get_preferred_height_for_width(self,_width):return self._native_height,self._native_height
 return NativeItem

def gtk_menu(font,items,width,activate,root=None):
 """GTK owns native navigation/grabs; Cairo owns exactly measured row pixels."""
 import gi
 gi.require_version('Gtk','3.0')
 from gi.repository import Gtk
 from win95lx.shell.widgets import Painter
 menu=Gtk.Menu();root=root or menu;menu._desktop_root=root;menu.set_reserve_toggle_size(False);menu.get_style_context().add_class('desktop-native-popup')
 provider=Gtk.CssProvider();provider.load_from_data(b'''
 .desktop-native-popup, .desktop-native-popup menuitem {padding:0;margin:0;border:0;min-width:0;min-height:0;box-shadow:none;background:#c0c0c0;}
 menu.desktop-native-popup {padding:3px;}
 menu.desktop-native-popup.desktop-arrange {-GtkMenu-horizontal-offset:-9;}
 .desktop-native-popup label {font:8pt Sans;min-width:0;min-height:0;padding:0;margin:0;}
 .desktop-native-popup arrow {min-width:0;min-height:0;padding:0;margin:0;-gtk-icon-source:none;}
 ''');menu.get_style_context().add_provider(provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION+10)
 cumulative=3;total=dimensions(items,width)[1]
 for index,row in enumerate(items):
  height=9 if row is None else 17
  item=Gtk.SeparatorMenuItem()if row is None else _native_item_type()(label=row.label.replace('&','_'),use_underline=True)
  item._native_height=height
  item.get_style_context().add_class('desktop-native-popup');item.get_style_context().add_provider(provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION+10)
  item.set_size_request(width-6,height)
  if row is not None:
   item.set_reserve_indicator(False);item.set_sensitive(row.enabled);label=item.get_child();label.set_accel_widget(None);label.set_size_request(width-6,height)
   item.get_accessible().set_name(parse_label(row.label)[0]);item.get_accessible().set_description(row.reason)
   if row.children:
    arrange=any(child and child.command=='auto-arrange' for child in row.children)
    child_width=110 if arrange else max(118,max(font.width(parse_label(child.label)[0])+43 for child in row.children if child))
    submenu=gtk_menu(font,row.children,child_width,activate,root)
    if arrange:_arrange_host(menu,item,submenu)
    item.set_submenu(submenu)
   elif row.command:item.connect('activate',lambda _item,command=row.command:activate(command))
  else:label=item
  # Bind each closure explicitly; never share the loop's last item/row.
  def renderer(index,offset,own,entry):
   def paint(_widget,cr):
    selected=index if entry is not None and own.get_sensitive()and own.get_state_flags()&(Gtk.StateFlags.PRELIGHT|Gtk.StateFlags.SELECTED)else None
    draw(Painter(cr,font),-3,-offset,items,width,selected);return False
   return paint
  label.connect_after('draw',renderer(index,cumulative,item,row));menu.append(item);cumulative+=height
 def frame(_menu,cr):
  p=Painter(cr,font)
  for x,y,w,h in ((0,0,width,3),(0,total-3,width,3),(0,3,3,total-6),(width-3,3,3,total-6)):p.fill(x,y,w,h,'ButtonFace')
  p.fill(1,1,width-2,1,'ButtonHilight');p.fill(1,1,1,total-2,'ButtonHilight');p.fill(width-2,1,1,total-2,'ButtonShadow');p.fill(1,total-2,width-2,1,'ButtonShadow');p.fill(width-1,0,1,total,'ButtonDkShadow');p.fill(0,total-1,width,1,'ButtonDkShadow')
  return False
 def contains(current,event):
  if not current.get_visible():return False
  left,top=current.get_toplevel().get_position();w,h=current.get_toplevel().get_size()
  if left<=event.x_root<left+w and top<=event.y_root<top+h:return True
  return any(child.get_submenu()is not None and contains(child.get_submenu(),event)for child in current.get_children()if isinstance(child,Gtk.MenuItem))
 def outside(_menu,event):
  if contains(root,event):return resume(root)
  if replay(root,event):return True
  from win95lx.apps.popup_events import dismiss_and_replay
  return dismiss_and_replay(event,root.cancel)
 from win95lx.shell.desktop_replay import attach,replay,resume
 attach(menu,root,contains,outside)
 menu.connect_after('draw',frame)
 menu.show_all();menu._desktop_provider=provider;return menu


def _arrange_host(parent,item,child):
 """The synchronous child grab can keep parent motion and Left in the child."""
 from gi.repository import Gdk,GLib,Gtk
 child.get_style_context().add_class('desktop-arrange')
 timer=0
 def cancel(*_):
  nonlocal timer
  if timer:GLib.source_remove(timer);timer=0
 def close_to(target):
  if child.get_mapped():child.deselect();child.popdown()
  if target.get_sensitive() and not isinstance(target,Gtk.SeparatorMenuItem):parent.select_item(target)
  else:parent.deselect()
 def back(_,event):
  cancel()
  if child.get_mapped() and event.keyval in (Gdk.KEY_Left,Gdk.KEY_Escape):
   close_to(item)
   return True
  return False
 def current_row():
  if not parent.get_mapped():return None
  pointer=parent.get_display().get_default_seat().get_pointer()
  _,px,py=pointer.get_position()
  if child.get_mapped():
   x,y=child.get_toplevel().get_position();w,h=child.get_toplevel().get_size()
   if x<=px<x+w and y<=py<y+h:return None
  x,y=parent.get_toplevel().get_position()
  for row in parent.get_children():
   left,top=row.translate_coordinates(parent,0,0)
   if x+left<=px<x+left+row.get_allocated_width() and y+top<=py<y+top+row.get_allocated_height():return row
  return None
 def handoff():
  nonlocal timer
  timer=0;target=current_row()
  if target and target!=item:close_to(target)
  return False
 def motion(_,event):
  nonlocal timer
  if not child.get_mapped() or event.type not in (Gdk.EventType.MOTION_NOTIFY,Gdk.EventType.ENTER_NOTIFY,Gdk.EventType.LEAVE_NOTIFY):return False
  target=current_row()
  if target is None or target==item:cancel();return False
  if not timer:timer=GLib.timeout_add(500,handoff)
  return False
 for menu in (parent,child):
  menu.connect('key-press-event',back)
  menu.connect('event',motion)
 parent.connect('unmap',cancel)
