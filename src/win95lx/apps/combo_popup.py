"""Owned native-drawn ComboLBox for GTK numeric combo consumers.

Gtk retains the editable field/model; this popup owns its own grab, selection
and viewport. Hover edits remain pending until release/Enter commits a row.
"""
from gi.repository import Gtk,Gdk
from win95lx.control_panel.combo_list import ComboList,opening_selection
from win95lx.control_panel.theme_appearance import appearance
from win95lx.shell.combo_box import ComboBox
from win95lx.shell.widgets import Painter
from win95lx.apps.popup_events import dismiss_and_replay,local_point


class ComboPopup(Gtk.Window):
    def __init__(self,owner,combo,font,rect,field_arrow,return_focus=None,*,max_rows=13):
        super().__init__(type=Gtk.WindowType.POPUP)
        self.owner=owner;self.combo=combo;self.font=font;self.anchor=rect;self.field_arrow=field_arrow
        self.finished=False;self.drag=None;self.armed=False;self.prefix='';self.prefix_time=0
        self.restore=return_focus if return_focus is not None else owner.get_focus();self.original=combo.get_active()
        choices=tuple(str(row[0])for row in combo.get_model())
        entry=combo.get_child()if combo.get_has_entry()else None
        selected=opening_selection(choices,entry.get_text())if entry is not None else self.original
        if selected>=0 and selected!=self.original:
            combo.set_active(selected)
        if entry is not None:
            entry.grab_focus();entry.select_region(0,-1 if selected>=0 else 0)
        self.list=ComboList(ComboBox(choices,selected),rect[2],self.metrics(),max_rows=max_rows);self.list.open()
        self.entry=entry;self.updating=False
        self.committed_index=combo.get_active()
        self.committed_text=entry.get_text()if entry is not None else None
        self.entry_changed=entry.connect('changed',self.edited)if entry is not None else None
        self.set_transient_for(owner);self.set_decorated(False);self.set_resizable(False)
        self.set_skip_taskbar_hint(True);self.set_skip_pager_hint(True)
        preferences=getattr(owner,'win95_palette_preferences',None)
        self.palette_qualified=preferences is not None
        if preferences is not None:
            from win95lx.control_panel.display_preferences import install_palette_filter
            install_palette_filter(self,preferences)
        self.area=Gtk.DrawingArea();self.area.set_size_request(self.list.width,self.list.height);self.add(self.area)
        self.area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK|Gdk.EventMask.BUTTON_RELEASE_MASK|Gdk.EventMask.POINTER_MOTION_MASK|Gdk.EventMask.SCROLL_MASK)
        self.area.connect('draw',lambda _a,cr:self.draw(cr))
        for target in(self.area,self):
            target.connect('button-press-event',self.press);target.connect('button-release-event',self.release)
        for target in(self.area,self):
            target.connect('motion-notify-event',self.motion);target.connect('scroll-event',self.wheel)
        self.connect('key-press-event',self.key)
        self.connect('focus-out-event',self.lost_focus)
        self.connect('grab-broken-event',lambda *_:self.finish(None,restore=False))
        self.connect('destroy',self.cleanup)
        self.parent_destroy=owner.connect('destroy',lambda *_:self.finish(None,restore=False))
        self.changed=lambda:self.refresh()
        appearance.listeners.append(self.changed)
        owner.win95_combo_popup=self
        self.position();self.show_all();self.grab_add();self.present()
        self.get_window().focus(Gdk.CURRENT_TIME);owner.queue_draw()
        from win95lx.apps.entry_caret import refresh
        refresh(combo)

    def lost_focus(self,*_):
        from win95lx.shell.window_activation import has_input_focus
        if not self.finished and not has_input_focus(self):return self.finish(None,restore=False)
        return False

    def metrics(self):
        values=appearance.values['metrics'];width=values['scroll_width']
        self.metrics_qualified=width in(13,16)and width==values['scroll_height']
        return width if self.metrics_qualified else 16

    def position(self):
        x,y=self.owner.get_position();left=x+self.anchor[0];top=y+self.anchor[1]+self.anchor[3]
        screen=self.owner.get_screen()
        if top+self.list.height>screen.get_height():top=y+self.anchor[1]-self.list.height
        self.move(max(0,min(left,screen.get_width()-self.list.width)),max(0,top))

    def refresh(self):
        if self.finished:return
        self.list.scrollbar_width=self.metrics();self.area.queue_draw();self.owner.queue_draw()

    def draw(self,cr):
        self.list.draw(Painter(cr,self.font));return False

    def cleanup(self,*_):
        self.finished=True
        if self.has_grab():self.grab_remove()
        if self.entry is not None and self.entry_changed and self.entry.handler_is_connected(self.entry_changed):self.entry.disconnect(self.entry_changed)
        self.entry_changed=None;self.entry=None
        if self.changed in appearance.listeners:appearance.listeners.remove(self.changed)
        owner=self.owner
        if owner is not None:
            if getattr(owner,'win95_combo_popup',None)is self:owner.win95_combo_popup=None
            if self.parent_destroy and owner.handler_is_connected(self.parent_destroy):owner.disconnect(self.parent_destroy)
            owner.queue_draw()
        if self.combo is not None:
            from win95lx.apps.entry_caret import refresh
            refresh(self.combo)
        self.parent_destroy=None;self.owner=None;self.combo=None;self.restore=None

    def finish(self,index,*,restore=True):
        if self.finished:return True
        owner,combo,focused=self.owner,self.combo,self.restore
        entry=self.entry;committed_index=self.committed_index;committed_text=self.committed_text
        self.cleanup();self.destroy()
        if restore and owner.get_visible():
            owner.present()
            if focused is not None and focused.get_visible():focused.grab_focus()
        if owner.get_visible():
            if index is not None and index>=0:combo.set_active(index)
            elif entry is not None:
                combo.set_active(committed_index)
                if committed_index<0:entry.set_text(committed_text)
        return True

    def keyboard_selection(self):
        # Unlike pointer hover, native keyboard navigation changes the field
        # immediately. Escape closes the list without undoing that change.
        if self.finished:return
        self.updating=True
        try:self.combo.set_active(self.list.model.value)
        finally:self.updating=False
        # A callback can dismiss the list to show an error or destroy its owner.
        if self.finished:return
        self.committed_index=self.combo.get_active()
        if self.entry is not None:
            self.committed_text=self.entry.get_text()
            self.entry.grab_focus();self.entry.select_region(0,-1)
        self.area.queue_draw()

    def edited(self,entry):
        if self.finished or self.updating:return
        self.list.model.value=-1
        match=opening_selection(self.list.model.choices,entry.get_text())
        self.list.scroll=max(0,min(match,self.list.maximum));self.area.queue_draw()

    def edit_key(self,event):
        copied=event.copy();copied.window=self.entry.get_window()
        # Route editing to the existing Entry without moving the X11 grab.
        self.entry.event(copied)
        return True

    def press(self,_widget,event):
        if self.finished:return True
        if event.type in(Gdk.EventType._2BUTTON_PRESS,Gdk.EventType._3BUTTON_PRESS):return True
        x,y=local_point(self,event)
        if not(0<=x<self.list.width and 0<=y<self.list.height):
            wx,wy=self.owner.get_position();ax,ay,aw,ah=self.anchor
            # A second arrow press closes the list; replaying it would reopen.
            rx,ry=getattr(event,'x_root',-1)-wx,getattr(event,'y_root',-1)-wy
            if ax+aw-self.field_arrow-2<=rx<ax+aw and ay<=ry<ay+ah:return self.finish(None)
            # A click on this owner's menu returns native WordPad focus to
            # the document before entering the menu loop. A peer click must
            # never reactivate the old owner while dismissing its popup.
            bar=getattr(self.owner,'menubar',None)
            if event.button==1 and bar is not None and bar.get_mapped():
                bx,by=bar.translate_coordinates(self.owner,0,0)
                if bx<=rx<bx+bar.get_allocated_width() and by<=ry<by+bar.get_allocated_height():
                    # The native editable ComboBox consumes this first menu
                    # click. The next physical click opens the menu normally.
                    return self.finish(None)
            ow,oh=self.owner.get_size()
            inside=0<=rx<ow and 0<=ry<oh
            return dismiss_and_replay(event,lambda:self.finish(None,restore=inside))
        if event.button!=1:return self.finish(None)
        if self.list.gutter and x>=self.list.width-1-self.list.gutter:
            bar=self.list.bar;yy=y-1;top=bar.thumb_top(self.list.scroll)
            if top<=yy<top+bar.thumb:self.drag=yy-top
            else:
                delta=-1 if yy<bar.arrow else 1 if yy>=bar.height-bar.arrow else -(self.list.rows-1)if yy<top else self.list.rows-1
                self.list.scroll=max(0,min(self.list.maximum,self.list.scroll+delta));self.area.queue_draw()
            return True
        index=self.list.row_at(x,y)
        if index is not None:self.list.model.value=index;self.armed=True;self.area.queue_draw()
        return True

    def motion(self,_widget,event):
        if self.finished:return True
        x,y=local_point(self,event)
        if self.drag is not None:
            self.list.scroll=self.list.bar.value_at(y-1-self.drag);self.area.queue_draw();return True
        index=self.list.row_at(x,y)
        if index is not None:self.list.model.value=index;self.area.queue_draw()
        return True

    def release(self,_widget,event):
        if self.finished:return True
        if self.drag is not None:self.drag=None;return True
        x,y=local_point(self,event);index=self.list.row_at(x,y)
        # Handles a held arrow press dragged into the list before release too.
        if event.button==1 and index is not None:return self.finish(index)
        self.armed=False;return True

    def wheel(self,_widget,event):
        if self.finished:return True
        if event.direction in(Gdk.ScrollDirection.UP,Gdk.ScrollDirection.DOWN):
            delta=-3 if event.direction==Gdk.ScrollDirection.UP else 3
            self.list.scroll=max(0,min(self.list.maximum,self.list.scroll+delta));self.area.queue_draw()
        return True

    def key(self,_widget,event):
        if self.finished:return True
        name=Gdk.keyval_name(event.keyval)
        if name=='F4'and event.state&Gdk.ModifierType.MOD1_MASK:
            owner=self.owner;self.finish(None,restore=False);owner.close();return True
        if name=='Escape'and event.state&Gdk.ModifierType.CONTROL_MASK:
            owner=self.owner;shell=owner.get_transient_for();self.finish(None,restore=False)
            if shell is not None and callable(getattr(shell,'show_start',None)):
                shell.show_start();shell.area.queue_draw()
            else:owner.present()
            return True
        if (name in('space','Tab','ISO_Left_Tab')and event.state&Gdk.ModifierType.MOD1_MASK
                or name in('Super_L','Super_R')):
            owner=self.owner;copied=event.copy();self.finish(None)
            copied.window=owner.get_window();Gtk.main_do_event(copied);return True
        if name=='Escape':return self.finish(None)
        if name in('Return','KP_Enter')or name=='F4'and not event.state&Gdk.ModifierType.CONTROL_MASK:return self.finish(self.list.model.value)
        if name in('Tab','ISO_Left_Tab'):
            owner=self.owner;self.finish(self.list.model.value)
            owner.child_focus(Gtk.DirectionType.TAB_BACKWARD if event.state&Gdk.ModifierType.SHIFT_MASK else Gtk.DirectionType.TAB_FORWARD);return True
        if name in('Up','Down','Page_Up','Page_Down','Home','End')and not(self.entry is not None and name in('Home','End')):
            if name in('Home','End'):self.list.model.value=0 if name=='Home'else len(self.list.model.choices)-1;self.list.reveal()
            else:self.list.step({'Up':-1,'Down':1,'Page_Up':-(self.list.rows-1),'Page_Down':self.list.rows-1}[name])
            self.keyboard_selection();return True
        if self.entry is not None:return self.edit_key(event)
        code=Gdk.keyval_to_unicode(event.keyval)
        if code and chr(code).isprintable()and not event.state&(Gdk.ModifierType.CONTROL_MASK|Gdk.ModifierType.MOD1_MASK):
            char=chr(code).casefold();self.prefix=(self.prefix if event.time-self.prefix_time<1000 else'')+char;self.prefix_time=event.time
            choices=self.list.model.choices;matches=[i for i,s in enumerate(choices)if s.casefold().startswith(self.prefix)]
            if not matches:self.prefix=char;matches=[i for i,s in enumerate(choices)if s.casefold().startswith(char)]
            if matches:self.list.model.value=matches[0];self.list.reveal();self.area.queue_draw()
            return True
        return False


def install(owner,combo,font,width,field_arrow,*,return_focus=None):
    """Intercept native combo opening before GTK maps an unthemed menu.

    Keep ordinary Entry editing and closed Up/Down handling inside GTK.
    The caller's measured bitmap field is21px even if GTK allocates22px.
    """
    def open_list():
        current=getattr(owner,'win95_combo_popup',None)
        if current is not None and not current.finished:return current.finish(None)
        entry=combo.get_child()if combo.get_has_entry()else None
        if entry is not None:entry.grab_focus()
        x,y=combo.translate_coordinates(owner,0,0)
        ComboPopup(owner,combo,font,(x,y,width,21),field_arrow,return_focus)
        return True
    gesture=Gtk.GestureMultiPress.new(combo);gesture.set_propagation_phase(Gtk.PropagationPhase.CAPTURE);gesture.set_button(1)
    def pressed(control,_count,x,y):
        if x>=width-field_arrow-2 or y>=21:
            control.set_state(Gtk.EventSequenceState.CLAIMED)
            if y<21 and combo.get_sensitive():open_list()
    gesture.connect('pressed',pressed)
    controller=Gtk.EventControllerKey.new(owner);controller.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
    def key(_controller,keyval,_keycode,state):
        focus=owner.get_focus();inside=False
        while focus is not None and focus is not owner:
            if focus is combo:inside=True;break
            focus=focus.get_parent()
        if not inside:return False
        name=Gdk.keyval_name(keyval)
        if name=='F4'and not state&Gdk.ModifierType.MOD1_MASK or name=='Down'and state&Gdk.ModifierType.MOD1_MASK:
            if combo.get_sensitive():return open_list()
        return False
    controller.connect('key-pressed',key)
    combo.win95_popup_gesture=gesture;combo.win95_popup_keys=controller
