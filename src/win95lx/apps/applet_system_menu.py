"""Measured OSR2.5 fixed-property-sheet Move/Close menu on the shared GTK host."""
from gi.repository import Gdk,GObject,Gtk,GLib
from win95lx.shell.widgets import Painter,BLACK,LIGHT,SHADOW,NAVY
from win95lx.shell.desktop_context import Row,gtk_menu

WIDTH=116;HEIGHT=40

def draw(p,selected=None):
    p.window_frame(0,0,WIDTH,HEIGHT);p.fill(WIDTH-1,0,1,1,BLACK);p.fill(0,HEIGHT-1,1,1,BLACK)
    for index,label in enumerate(('Move','Close')):
        y=3+index*17;color=LIGHT if selected==index else BLACK;bold=index==1
        if selected==index:p.fill(3,y,WIDTH-6,17,NAVY)
        p.text(label,24,y+1,color,bold=bold);p.fill(24,y+13,p.font.width(label[0])+2*int(bold),1,color)
        if bold:p.text('Alt+F4',64,y+1,color,bold=True)


def _caption(owner,active):
    if hasattr(owner,'caption_active'):
        owner.caption_active=active;owner.area.queue_draw()
    elif getattr(getattr(owner,'shell',None),'run_surface',None)is owner:
        owner.focused(active)


def _menu_focus_out(owner,*_):
    menu=getattr(owner,'_shortcut_menu',None)
    if menu is not None and menu.get_visible():_caption(owner,True)
    return False


def show(owner,event):
    from win95lx.apps.reserved_shortcuts import shell_for,bind,close,begin_move
    shell=shell_for(owner)
    if owner is shell and shell.state.active is None:return None
    def activate(command):
        menu.popdown()
        if command=='close':close(owner)
        else:begin_move(owner)
    menu=gtk_menu(shell.font,(Row('&Move','move'),Row('&Close','close')),WIDTH,activate)
    owner._shortcut_menu=menu
    if not getattr(owner,'_shortcut_menu_caption_watch',None):
        owner._shortcut_menu_caption_watch=owner.connect('focus-out-event',_menu_focus_out)
    for index,item in enumerate(menu.get_children()):
        def paint(widget,cr,index=index,item=item):
            selected=index if item.get_state_flags()&(Gtk.StateFlags.PRELIGHT|Gtk.StateFlags.SELECTED)else None
            cr.save();cr.translate(-3,-3-index*17);draw(Painter(cr,shell.font),selected);cr.restore()
            GObject.signal_stop_emission_by_name(widget,'draw');return True
        item.get_child().connect('draw',paint)
    bind(menu,lambda *_:False,owner,popup=True)
    def deactivated(*_):
        owner._shortcut_menu=None
        _caption(owner,owner.is_active())
        GLib.idle_add(lambda:menu.destroy() or False)
    menu.connect('deactivate',deactivated)
    destroy_id=owner.connect('destroy',lambda *_:menu.destroy())
    menu.connect('destroy',lambda *_:owner.disconnect(destroy_id) if owner.handler_is_connected(destroy_id) else None)
    ox=oy=0
    if owner is shell:
        win=shell.state.active;ox,oy=win.x,win.y
    anchor=Gdk.Rectangle()
    anchor.x,anchor.y,anchor.width,anchor.height=ox+3,oy+21,1,1
    menu.popup_at_rect(owner.get_window(),anchor,Gdk.Gravity.NORTH_WEST,Gdk.Gravity.NORTH_WEST,event if hasattr(event,'copy') else None)
    menu.select_first(False)
    return menu
