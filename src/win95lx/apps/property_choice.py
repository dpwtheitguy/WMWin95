"""Read-only property-sheet lists using the existing owned ComboPopup input loop.

Initial native evidence covers Date/Time's12/15-row lists at96dpi. The prepared
selection-border operation is consumer-specific; editable WordPad lists retain
their existing renderer and defaults.
"""
from gi.repository import Gdk
from win95lx.apps.combo_popup import ComboPopup
from win95lx.apps.popup_events import local_point
from win95lx.control_panel.list_focus import prepare
from win95lx.control_panel.theme_appearance import appearance
from win95lx.shell.widgets import Painter


class ReadOnlySelection:
    """Small selection protocol shared with ComboPopup; no hidden GTK widget."""
    def __init__(self,choices,value,callback):
        self.choices=tuple(choices)
        if (type(value)is not int or not 0<=value<len(self.choices)
                or len(self.choices)>4096 or not callable(callback)
                or any(not isinstance(s,str)or any(c in s for c in ('\n','\r','\0'))for s in self.choices)):
            raise ValueError('Invalid read-only selection.')
        self.value=value;self.callback=callback

    def get_model(self):return tuple((label,)for label in self.choices)
    def get_has_entry(self):return False
    def get_active(self):return self.value
    def set_active(self,index):
        if type(index)is not int or not 0<=index<len(self.choices):
            raise ValueError('Invalid read-only selection.')
        if index!=self.value:
            previous=self.value;self.value=index
            try:
                if self.callback is not None:self.callback(index)
            except Exception:
                self.value=previous
                raise


class PropertyChoicePopup(ComboPopup):
    def __init__(self,parent,rect,choices,value,callback,*,max_rows):
        self.logical_anchor=rect;self.selection=ReadOnlySelection(choices,value,callback)
        self.finishing=False;self.focus_pattern=prepare(appearance.color_state)
        super().__init__(parent,self.selection,parent.shell.font,
                         parent.logical_to_physical(rect),16,max_rows=max_rows)
        parent.caption_focus(True)
        if not self.palette_qualified:
            from win95lx.control_panel.display_preferences import install_palette_filter
            install_palette_filter(self,lambda:parent.shell.display_preferences.palette)
            self.palette_qualified=True

    def draw(self,cr):
        self.list.draw(Painter(cr,self.font),focus_pattern=self.focus_pattern)
        return False

    def refresh(self):
        if self.finished:return
        candidate=prepare(appearance.color_state)
        self.anchor=self.owner.logical_to_physical(self.logical_anchor)
        super().refresh();self.focus_pattern=candidate;self.position()

    def cleanup(self,*args):
        owner=self.owner
        super().cleanup(*args)
        if not self.finishing:self.selection.callback=None
        if owner is not None:owner.caption_focus(owner.is_active())

    def finish(self,index,*,restore=True):
        if self.finished:return True
        self.finishing=True
        try:return super().finish(index,restore=restore)
        finally:self.finishing=False;self.selection.callback=None

    def press(self,widget,event):
        if event.type in(Gdk.EventType._2BUTTON_PRESS,Gdk.EventType._3BUTTON_PRESS):return True
        if not self.finished and event.button==1:
            x,y=local_point(self,event)
            if not(0<=x<self.list.width and 0<=y<self.list.height):
                wx,wy=self.owner.get_position()
                rx,ry=event.x_root-wx,event.y_root-wy
                for rect in self.owner.tab_rects:
                    tx,ty,w,h=self.owner.logical_to_physical(rect)
                    if tx<=rx<tx+w and ty<=ry<ty+h:
                        # All three native Date/Time references consume the
                        # first outside tab click. The next click switches it.
                        return self.finish(None)
        return super().press(widget,event)

    def key(self,widget,event):
        if self.finished:return True
        name=Gdk.keyval_name(event.keyval)
        if name in ('Up','Down')and event.state&Gdk.ModifierType.MOD1_MASK:
            return self.finish(self.list.model.value)
        if name in ('Tab','ISO_Left_Tab')and not event.state&Gdk.ModifierType.MOD1_MASK:
            owner=self.owner;self.finish(self.list.model.value)
            owner.key(owner,event);return True
        return super().key(widget,event)
