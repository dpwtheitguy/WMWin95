"""Explicit managed-window shortcut routing before local control handlers.

No global X11 key grabs or foreign-window manager policy is installed here.
"""
import weakref
from types import SimpleNamespace
from gi.repository import Gtk,Gdk


def shell_for(owner):return getattr(owner,'shell',owner)
def unavailable(owner,command,reason):
    owner._shortcut_unavailable=getattr(owner,'_shortcut_unavailable',{})
    owner._shortcut_unavailable[command]=reason


def reserved_event(keyval,state):
    name=Gdk.keyval_name(keyval) or ''
    return (name in ('Super_L','Super_R') or bool(state&Gdk.ModifierType.MOD4_MASK)
            or state&Gdk.ModifierType.CONTROL_MASK and name=='Escape'
            or state&Gdk.ModifierType.MOD1_MASK and name in ('space','F4','Tab','ISO_Left_Tab'))


def reserved(event):return reserved_event(event.keyval,event.state)

def cancel_popup(widget):
    if hasattr(widget,'finish') and hasattr(widget,'parent_destroy'):widget.finish(None,restore_focus=False)
    elif isinstance(widget,Gtk.Menu):widget.popdown()
    elif isinstance(widget,Gtk.Window):widget.destroy()


def bind(widget,handler,owner=None,*,popup=False):
    owner=owner or widget;shell=shell_for(owner)
    if owner is not shell:
        if not hasattr(shell,'_shortcut_owners'):shell._shortcut_owners=[]
        if not any(ref() is owner for ref in shell._shortcut_owners):shell._shortcut_owners.append(weakref.ref(owner))
    if widget is owner and hasattr(owner,'area'):
        owner.area.connect('motion-notify-event',lambda _a,e:move_pointer(owner,e))
    def pressed(w,event):
        if popup and reserved(event):cancel_popup(widget)
        return dispatch(owner,event) or handler(w,event)
    # Capture also precedes native GTK editable children; the window envelope
    # remains the local-handler/fallback path for unreserved keys.
    controller=Gtk.EventControllerKey.new(widget);controller.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
    def captured(_controller,keyval,keycode,state):
        if not reserved_event(keyval,state) and getattr(owner,'_shortcut_operation',None) is None:return False
        event=Gtk.get_current_event()
        if event is None:
            event=SimpleNamespace(keyval=keyval,state=state,time=Gtk.get_current_event_time())
        if popup and reserved(event):cancel_popup(widget)
        return dispatch(owner,event)
    controller.connect('key-pressed',captured)
    controller.connect('key-released',lambda _c,keyval,_code,state:released(owner,SimpleNamespace(keyval=keyval,state=state)))
    widget._reserved_key_controller=controller
    if handler is not None:widget.connect('key-press-event',pressed)
    def destroyed(*_):
        pending=getattr(shell,'_shortcut_super_owner',None)
        if widget is owner and (owner is shell or pending is not None and pending() is owner):shell._shortcut_super_owner=None
    widget.connect('destroy',destroyed)


def dismiss(owner):
    shell=shell_for(owner)
    if owner is shell:
        shell.start_context=None;shell.popup=None
        if getattr(shell,'window_operation',None):
            window,operation=shell.window_operation;shell.apply_window_operation(window,operation.original);shell.window_operation=None
    else:
        for name in ('_shortcut_operation','operation'):
            operation=getattr(owner,name,None)
            if operation is not None and hasattr(operation,'original'):
                owner.move(*operation.original[:2]);owner.resize(*operation.original[2:]);setattr(owner,name,None)
    for name in ('_shortcut_menu','menu_popup','popup_window'):
        popup=getattr(owner,name,None)
        if popup is None:continue
        if hasattr(popup,'finish') and hasattr(popup,'parent_destroy'):popup.finish(None,restore_focus=False)
        elif isinstance(popup,Gtk.Menu):popup.popdown()
        elif isinstance(popup,Gtk.Window):popup.destroy()
    combo=getattr(owner,'combo',None)
    if combo is not None and getattr(combo,'expanded',False):
        combo.expanded=False
        if hasattr(owner,'scheme_choices'):combo.value=owner.scheme_choices.index(owner.controller.pending.scheme_label)
    if hasattr(owner,'area'):owner.area.queue_draw()


def start(owner):
    if owner.get_modal():unavailable(owner,'owner-modal-start','Owner-modal window groups need a separate focus gate; this shortcut was not delivered to the local Escape handler.');return
    shell=shell_for(owner);dismiss(owner);shell.popup=None;shell.start_context=None;shell.show_start();shell.area.queue_draw()


def run(owner):
    if owner.get_modal():unavailable(owner,'owner-modal-run','Run from owner-modal children needs the window-group ownership gate.');return
    shell=shell_for(owner);dismiss(owner);shell.action(('run',));shell.area.queue_draw()
    # The existing shaped taskbar host now owns the visible Run rectangle.


def close(owner):
    shell=shell_for(owner);dismiss(owner)
    if owner is shell:
        if shell.state.dialog=='run' and hasattr(shell,'run_surface'):
            unavailable(owner,'desktop-close-with-Run','The desktop close provider is not implemented here; the inactive Run dialog was preserved.');return
        if shell.state.dialog:
            if shell.state.dialog=='run':shell.state.dialog=None
            else:unavailable(owner,'close-modal','This modal needs its own close/Cancel policy; the parent was not closed.')
        elif shell.state.active is not None:shell.action(('close',shell.state.active))
        shell.area.queue_draw()
    elif callable(getattr(owner,'action',None)):owner.action(('cancel',))
    else:owner.destroy()


def cycle(owner,reverse=False,time=Gdk.CURRENT_TIME):
    if owner.get_modal():unavailable(owner,'owner-modal-switch','Owner-modal grouping and task switching are not accepted yet.');return
    shell=shell_for(owner);dismiss(owner);targets=[]
    for window in [*shell.taskbar_windows(),*(ref() for ref in getattr(shell,'_shortcut_owners',()))]:
        if window is None or window is shell or not isinstance(window,Gtk.Window):continue
        if not window.get_realized() or window.get_skip_taskbar_hint() or window.get_modal():continue
        if not any(window is item for item in targets):targets.append(window)
    if not targets:
        unavailable(owner,'switch','There are no qualified managed GTK task targets. Internal canvas/foreign tasks and the native switcher UI are not supported by this bounded provider.');return
    current=targets.index(owner) if owner in targets else (-1 if not reverse else 0)
    target=targets[(current+(-1 if reverse else 1))%len(targets)]
    if target is not owner:target.show_all();target.present();target.get_window().focus(time)
    unavailable(owner,'switch-ui','Managed GTK targets switch directly. Native held-Alt switcher UI, foreign tasks and internal canvas activation remain unimplemented.')


def system_menu(owner,event):
    if owner is shell_for(owner) and owner.state.dialog=='run':
        unavailable(owner,'run-system-menu','Run system-menu ownership and Move semantics are not implemented; the underlying applet was not activated.');return
    dismiss(owner)
    if hasattr(owner,'system_menu'):owner.system_menu()
    elif owner is shell_for(owner) and owner.state.active is not None and owner.state.active.kind!='display':
        owner.open_system_menu(owner.state.active,keyboard=True);owner.area.queue_draw()
    else:
        from win95lx.apps.applet_system_menu import show
        show(owner,event)


def dispatch(owner,event):
    name=Gdk.keyval_name(event.keyval) or '';state=event.state;ctrl=bool(state&Gdk.ModifierType.CONTROL_MASK);alt=bool(state&Gdk.ModifierType.MOD1_MASK);shift=bool(state&Gdk.ModifierType.SHIFT_MASK);superkey=bool(state&Gdk.ModifierType.MOD4_MASK)
    if name in ('Super_L','Super_R'):shell_for(owner)._shortcut_super_owner=weakref.ref(owner);return True
    if superkey:
        shell_for(owner)._shortcut_super_owner=None
        if name.casefold()=='r':run(owner)
        else:unavailable(owner,'windows-'+name,'This Windows-key combination is not implemented; printable input was not sent to the field.')
        return True
    if ctrl and name=='Escape':shell_for(owner)._shortcut_super_owner=None;start(owner);return True
    if alt and name=='F4':shell_for(owner)._shortcut_super_owner=None;close(owner);return True
    if alt and name=='space':system_menu(owner,event);return True
    if alt and name in ('Tab','ISO_Left_Tab'):cycle(owner,shift or name=='ISO_Left_Tab',getattr(event,'time',Gdk.CURRENT_TIME));return True
    operation=getattr(owner,'_shortcut_operation',None)
    if operation is not None:
        from win95lx.shell.system_menu import ARROWS
        if name=='Escape':owner.move(*operation.original[:2]);owner._shortcut_operation=None;return True
        if name in ('Return','KP_Enter'):owner._shortcut_operation=None;return True
        if name in ARROWS:
            screen=owner.get_screen();bounds=operation.step(*ARROWS[name],(screen.get_width(),screen.get_height()));owner.move(*bounds[:2]);return True
    return False


def begin_move(owner):
    shell=shell_for(owner)
    if owner is shell:shell.system_command(shell.state.active,'move');return
    from win95lx.shell.system_menu import WindowOperation
    pointer=owner.get_display().get_default_seat().get_pointer().get_position()
    owner._shortcut_operation=WindowOperation.begin('move',(*owner.get_position(),*owner.get_size()),(pointer.x,pointer.y))


def move_pointer(owner,event):
    operation=getattr(owner,'_shortcut_operation',None)
    if operation is None:return False
    screen=owner.get_screen();bounds=operation.motion(event.x_root,event.y_root,(screen.get_width(),screen.get_height()));owner.move(*bounds[:2]);return True


def released(owner,event):
    name=Gdk.keyval_name(event.keyval)
    if name in ('Super_L','Super_R'):
        shell=shell_for(owner);pending=getattr(shell,'_shortcut_super_owner',None);shell._shortcut_super_owner=None
        target=pending() if pending is not None else None
        if target is not None and target.get_realized():start(target)
        return True
    return False
