"""Functional classic-style Wi-Fi child sheets; pixel qualification pending."""
from gi.repository import Gtk
from win95lx.apps.gtk_controls import SystemDialog
from win95lx.control_panel.wireless import ConnectRequest
from win95lx.apps.dialogs import run_dialog



class WirelessConnectDialog(SystemDialog):
    def __init__(self,parent,device,point=None):
        super().__init__(title='Connect to Wireless Network',transient_for=parent,modal=True)
        self.device=device;self.point=point;self.set_border_width(8);self.set_decorated(False)
        caption=Gtk.Label(label='Connect to Wireless Network',xalign=0);caption.get_style_context().add_class('win95-caption');self.get_content_area().pack_start(caption,False,False,0)
        self.add_buttons('_Cancel',Gtk.ResponseType.CANCEL,'_Connect',Gtk.ResponseType.OK)
        self.set_default_response(Gtk.ResponseType.OK)
        grid=Gtk.Grid(column_spacing=8,row_spacing=8,margin=8)
        self.get_content_area().add(grid)
        self.name=Gtk.Entry(text=point.name if point else'',hexpand=True)
        self.name.set_editable(point is None)
        self.security=Gtk.ComboBoxText()
        for key,label in [('wpa-psk','WPA/WPA2 Personal'),('sae','WPA3 Personal'),('open','Open (no encryption)')]:self.security.append(key,label)
        self.security.set_active_id(point.security if point else'wpa-psk');self.security.set_sensitive(point is None)
        self.password=Gtk.Entry(visibility=False,activates_default=True)
        self.reveal=Gtk.CheckButton.new_with_mnemonic('_Show network key')
        self.reveal.connect('toggled',lambda b:self.password.set_visibility(b.get_active()))
        self.remember=Gtk.CheckButton.new_with_mnemonic('_Remember this network');self.remember.set_active(True)
        self.auto=Gtk.CheckButton.new_with_mnemonic('Connect _automatically');self.auto.set_active(True)
        self.error=Gtk.Label(xalign=0,wrap=True);self.error.set_max_width_chars(48)
        for row,(text,widget)in enumerate([('_Network name:',self.name),('Securit_y:',self.security),('Network _key:',self.password)]):
            label=Gtk.Label.new_with_mnemonic(text);label.set_xalign(0);label.set_mnemonic_widget(widget)
            grid.attach(label,0,row,1,1);grid.attach(widget,1,row,1,1)
        for row,widget in enumerate([self.reveal,self.remember,self.auto,self.error],3):grid.attach(widget,0,row,2,1)
        def security_changed(*_):
            enabled=self.security.get_active_id()!='open';self.password.set_sensitive(enabled);self.reveal.set_sensitive(enabled)
            if not enabled:self.password.set_text('');self.reveal.set_active(False)
        self.security.connect('changed',security_changed);security_changed()
        def remember_changed(button):
            self.auto.set_sensitive(button.get_active())
            if not button.get_active():self.auto.set_active(False)
        self.remember.connect('toggled',remember_changed)
    def request(self):
        return ConnectRequest(self.device,self.point.ssid if self.point else self.name.get_text().encode('utf-8'),self.security.get_active_id(),self.password.get_text(),self.point is None,self.auto.get_active(),self.remember.get_active(),self.point.path if self.point else'/').validate()
    def run_request(self):
        self.show_all();self.password.grab_focus()if self.point and self.point.security!='open'else self.name.grab_focus()
        try:
            while run_dialog(self)==Gtk.ResponseType.OK:
                try:return self.request()
                except ValueError as error:self.error.set_text(str(error))
            return None
        finally:self.password.set_text('');self.destroy()

class WirelessOptionsDialog(SystemDialog):
    def __init__(self,parent,enabled=False,devices=(),current=None,names=None):
        super().__init__(title='Wireless Options',transient_for=parent,modal=True)
        self.set_border_width(12);self.add_buttons('_Cancel',Gtk.ResponseType.CANCEL,'_OK',Gtk.ResponseType.OK)
        self.set_default_response(Gtk.ResponseType.OK)
        self.tray=Gtk.CheckButton.new_with_mnemonic('_Show network settings icon on the taskbar');self.tray.set_active(enabled)
        self.get_content_area().pack_start(self.tray,False,False,4)
        self.adapter=Gtk.ComboBoxText()
        for device in devices:self.adapter.append(device,(names or{}).get(device,device))
        self.adapter.set_active_id(current or(devices[0]if devices else''));self.adapter.set_sensitive(bool(devices))
        self.get_content_area().pack_start(Gtk.Label(label='Wireless adapter:',xalign=0),False,False,4)
        self.get_content_area().pack_start(self.adapter,False,False,4)
    def run_value(self):
        self.show_all()
        try:return (self.tray.get_active(),self.adapter.get_active_id())if run_dialog(self)==Gtk.ResponseType.OK else None
        finally:self.destroy()
