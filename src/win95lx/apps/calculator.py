"""Standard-mode Calculator for the Win95LX desktop.

The arithmetic engine is independent of GTK. Run the application with
`python3 -m win95lx.apps.calculator`.
"""
from decimal import Decimal, DecimalException, DivisionByZero, localcontext
import operator
import re


OPERATIONS = {
    '+': operator.add,
    '-': operator.sub,
    '*': operator.mul,
    '/': operator.truediv,
}
NUMBER = re.compile(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d{1,4})?', re.ASCII)
DISPLAY_DIGITS = 13


class Calculator:
    """Immediate-execution arithmetic with entry, repeat, and memory state."""

    def __init__(self):
        self.memory = Decimal(0)
        self.clear()

    def clear(self):
        self.entry = '0'
        self.entering = False
        self.left = None
        self.operation = None
        self.repeat = None
        self.error = None

    @property
    def display(self):
        if self.error:
            return self.error
        return self.entry if '.' in self.entry or 'e' in self.entry else self.entry + '.'

    @property
    def memory_active(self):
        return bool(self.memory)

    def paste(self, text):
        text = text.strip()
        if len(text) > 48 or not NUMBER.fullmatch(text):
            return False
        value = Decimal(text)
        if value and abs(value.adjusted()) > 999:
            return False
        if self.error:
            self.clear()
        self._set_value(value)
        if self.operation is None:
            self.repeat = None
        self.entering = True
        return True

    def _set_value(self, value):
        if not value:
            self.entry = '0'
            return
        if abs(value.adjusted()) > 999:
            raise OverflowError
        with localcontext() as context:
            context.prec = DISPLAY_DIGITS
            rounded = (+value).normalize()
        if -5 <= rounded.adjusted() < DISPLAY_DIGITS:
            self.entry = format(rounded, 'f')
        else:
            self.entry = format(rounded, 'e')

    def press(self, key):
        """Apply a keypad label or a canonical operation symbol."""
        if key == 'MC':
            self.memory = Decimal(0)
            return
        if key == 'C':
            self.clear()
            return
        if self.error:
            if key == 'CE' or key == '.' or key in '0123456789' and len(key) == 1:
                self.clear()
            else:
                return
        try:
            with localcontext() as context:
                context.prec = 32
                self._press(key)
        except (DecimalException, OverflowError) as error:
            self.error = 'Cannot divide by zero.' if isinstance(error, DivisionByZero) else 'Error'
            self.left = self.operation = self.repeat = None
            self.entering = False

    def _press(self, key):
        if key in '0123456789' and len(key) == 1 or key == '.':
            self._digit(key)
            return
        value = Decimal(self.entry)
        if key == 'CE':
            self.entry = '0'
            self.entering = True
        elif key == 'Back' and self.entering:
            self.entry = self.entry[:-1] if 'e' not in self.entry else '0'
            if self.entry in ('', '-', '+'):
                self.entry = '0'
        elif key == '+/-':
            if value:
                self.entry = self.entry.removeprefix('-') if value < 0 else '-' + self.entry
            self.entering = True
        elif key in OPERATIONS:
            if self.operation and self.entering:
                self._set_value(OPERATIONS[self.operation](self.left, value))
            self.left = Decimal(self.entry)
            self.operation = key
            self.repeat = None
            self.entering = False
        elif key == '=':
            if self.operation:
                self.repeat = self.operation, value
                self._set_value(OPERATIONS[self.operation](self.left, value))
                self.left = self.operation = None
            elif self.repeat:
                operation, right = self.repeat
                self._set_value(OPERATIONS[operation](value, right))
            self.entering = False
        elif key in ('sqrt', '1/x', '%'):
            if key == 'sqrt':
                value = value.sqrt()
            elif key == '1/x':
                value = 1 / value
            else:
                value /= 100
                if self.operation in ('+', '-'):
                    value *= self.left
            self._set_value(value)
            self.entering = self.operation is not None
        elif key == 'MR':
            self._set_value(self.memory)
            self.entering = True
        elif key == 'MS':
            self.memory = value
            if self.operation is None:
                self.entering = False
        elif key == 'M+':
            result = self.memory + value
            if result and abs(result.adjusted()) > 999:
                raise OverflowError
            self.memory = result
            if self.operation is None:
                self.entering = False

    def _digit(self, digit):
        if not self.entering or 'e' in self.entry:
            self.entry = '0'
            self.entering = True
            if self.operation is None:
                self.repeat = None
        if digit == '.':
            if '.' not in self.entry:
                self.entry += digit
        elif len(self.entry.replace('.', '').lstrip('-')) < DISPLAY_DIGITS:
            self.entry = digit if self.entry == '0' else self.entry + digit


CLIENT_WIDTH = 268
CLIENT_HEIGHT = 244
KEY_WIDTH = 36
KEY_HEIGHT = 28
KEY_COLUMNS = (10, 62, 102, 142, 182, 222)
KEY_ROWS = (
    ('MC', '7', '8', '9', '/', 'sqrt'),
    ('MR', '4', '5', '6', '*', '%'),
    ('MS', '1', '2', '3', '-', '1/x'),
    ('M+', '0', '+/-', '.', '+', '='),
)

STYLE = b"""
window.win95-calculator,
window.win95-calculator .calculator-panel,
window.win95-calculator menubar {
    background: #c0c0c0;
    color: #000;
}
window.win95-calculator * {
    font-family: "MS Sans Serif", "Liberation Sans", sans-serif;
    font-size: 12px;
}
window.win95-calculator menubar {
    border: none;
    box-shadow: none;
    padding: 0;
}
window.win95-calculator menubar > menuitem {
    min-width: 0;
    min-height: 14px;
    padding: 0 4px;
}
window.win95-calculator .menu-rule {
    background: #fff;
    border-top: 1px solid #808080;
    min-height: 1px;
}
window.win95-calculator .readout,
window.win95-calculator .memory-indicator {
    color: black;
    border: 1px solid;
    border-color: #808080 #fff #fff #808080;
    box-shadow: inset 1px 1px #000, inset -1px -1px #c0c0c0;
}
window.win95-calculator .readout {
    background: white;
    padding: 0 7px 0 2px;
}
window.win95-calculator .key {
    background: #c0c0c0;
    color: #00f;
    border: 1px solid;
    border-color: #fff #000 #000 #fff;
    border-radius: 0;
    box-shadow: inset -1px -1px #808080;
    padding: 0;
    min-width: 0;
    min-height: 0;
}
window.win95-calculator .key label {
    font-size: 14px;
    font-weight: bold;
}
window.win95-calculator .key.operation { color: #f00; }
window.win95-calculator .key.function { color: #000080; }
window.win95-calculator .key.command { color: #800000; }
window.win95-calculator .key:active {
    border-color: #808080 #fff #fff #808080;
    box-shadow: inset 1px 1px #000;
}
"""

def build_window():
    """Create a GTK3 Calculator window. GTK is loaded only for the UI."""
    import gi
    gi.require_version('Gdk', '3.0')
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gdk, Gtk
    from win95lx.apps.dialogs import about_dialog, message_box

    class CalculatorWindow(Gtk.Window):
        def __init__(self):
            super().__init__(title='Calculator')
            self.set_resizable(False)
            self.win95_frame_padding=2;self.win95_frame_spacing=1;self.win95_native_frame=True
            self.get_style_context().add_class('win95-calculator')
            self.calculator = Calculator()
            self.clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
            self._closed=False;self._clipboard_handler=None;self._menu_check=None
            self.connect('destroy',self.cleanup_calculator)
            provider = Gtk.CssProvider()
            provider.load_from_data(STYLE)
            Gtk.StyleContext.add_provider_for_screen(
                self.get_screen(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )

            self.set_default_size(CLIENT_WIDTH, CLIENT_HEIGHT)
            self.set_mnemonics_visible(True)
            content = Gtk.Fixed()
            content.set_size_request(CLIENT_WIDTH, CLIENT_HEIGHT)
            panel = Gtk.EventBox()
            panel.get_style_context().add_class('calculator-panel')
            panel.add(content)
            self.add(panel)

            menu = self.build_menu()
            menu.set_size_request(CLIENT_WIDTH - 2, 16)
            content.put(menu, 1, 0)
            menu_rule = Gtk.Box()
            menu_rule.get_style_context().add_class('menu-rule')
            menu_rule.set_size_request(CLIENT_WIDTH, 2)
            content.put(menu_rule, 1, 24)

            self.readout = Gtk.Label(xalign=1)
            self.readout.get_style_context().add_class('readout')
            self.readout.set_size_request(249, 26)
            content.put(self.readout, 11, 39)
            self.readout.connect_after('draw',self.draw_readout)

            self.memory_indicator = Gtk.Label()
            self.memory_indicator.get_style_context().add_class('memory-indicator')
            self.memory_indicator.set_size_request(KEY_WIDTH, 26)
            content.put(self.memory_indicator, 11, 71)
            self.memory_indicator.connect_after('draw',self.draw_memory)
            for column, key in enumerate(('Back', 'CE', 'C')):
                button = self.button(key, 'command', width=49)
                content.put(button, 104 + 53 * column, 71)

            for row, keys in enumerate(KEY_ROWS):
                for column, key in enumerate(keys):
                    style = ''
                    if column in (0, 4) or key == '=':
                        style = 'operation'
                    elif column == 5:
                        style = 'function'
                    button = self.button(key, style)
                    content.put(button, KEY_COLUMNS[column]+1, 105 + 34 * row)
            self.connect('key-press-event', self.on_key)
            self.refresh()

        def menu_font(self):
            if getattr(self,'_bitmap_menu_font',None) is None:
                from pathlib import Path
                from win95lx.assets.bitmap import BitmapFont
                assets=getattr(self,'dialog_assets',None)
                if assets is not None and (Path(assets)/'ms-sans-serif-8.fnt').is_file():
                    self._bitmap_menu_font=BitmapFont((Path(assets)/'ms-sans-serif-8.fnt').read_bytes())
                    import cairo
                    mark=Path(assets)/'menu-check.png'
                    if mark.is_file():self._menu_check=cairo.ImageSurface.create_from_png(str(mark))
            return getattr(self,'_bitmap_menu_font',None)

        def bitmap_item(self,caption,width,height,shortcut='',checked=False,heading=False,top=0,bottom=0):
            item=Gtk.MenuItem.new_with_mnemonic(caption);item.set_reserve_indicator(False)
            # Retain GTK's native sole label child for menu-shell enter/grab
            # routing; paint its full allocation after normal label drawing.
            label=item.get_child();label.set_size_request(width,height)
            label.set_accel_widget(None)
            item.get_accessible().set_name(caption.replace('_',''))
            def draw(_widget,context):
                font=self.menu_font()
                if font is None:return False
                from win95lx.shell.widgets import Painter,BLACK,LIGHT,SHADOW,FACE,NAVY
                p=Painter(context,font);selected=bool(item.get_state_flags()&(Gtk.StateFlags.PRELIGHT|Gtk.StateFlags.SELECTED))
                p.fill(0,0,width,height,FACE)
                if heading:
                    if selected:p.fill(0,0,width,height,NAVY)
                    x=5;y=2
                else:
                    p.fill(1,0,1,height,LIGHT);p.fill(width-2,0,1,height,SHADOW);p.fill(width-1,0,1,height,BLACK)
                    if top:
                        p.fill(1,1,width-3,1,LIGHT);p.fill(0,0,width-1,1,FACE)
                    if bottom:
                        p.fill(1,height-2,width-2,1,SHADOW);p.fill(0,height-1,width,1,BLACK)
                    if selected:p.fill(3,top,width-6,17,NAVY)
                    x=24;y=top+1
                color=LIGHT if selected else BLACK if item.get_sensitive() else SHADOW
                text=caption.replace('_','')
                if not item.get_sensitive() and not selected:p.text(text,x+1,y+1,LIGHT)
                p.text(text,x,y,color)
                if '_' in caption:
                    n=caption.index('_')
                    if not item.get_sensitive() and not selected:p.fill(x+1+font.width(text[:n]),y+13,font.width(text[n]),1,LIGHT)
                    p.fill(x+font.width(text[:n]),y+12,font.width(text[n]),1,color)
                if shortcut:
                    if not item.get_sensitive() and not selected:p.text(shortcut,60,y+1,LIGHT)
                    p.text(shortcut,59,y,color)
                if checked and self._menu_check is not None:
                    context.set_source_rgb(*(v/255 for v in color));context.mask_surface(self._menu_check,9,top+5)
                return False
            label.connect_after('draw',draw)
            return item

        def refresh_paste_capability(self,*_):
            if self._closed:return
            def received(_clipboard,text):
                if self._closed:return
                from win95lx.control_panel.regional_preferences import current
                valid=text is not None and Calculator().paste(current().calculator_input(text))
                self.paste_item.set_sensitive(valid)
            self.clipboard.request_text(received)

        def build_menu(self):
            bar=Gtk.MenuBar();self.menu_bar=bar;self.menus={};self.menu_items={}
            bar.get_style_context().add_class('calculator-native-bar')
            accelerators=Gtk.AccelGroup();self.add_accel_group(accelerators)
            css=Gtk.CssProvider();css.load_from_data(b"""
            .calculator-native-bar { padding:0; border:0; margin:0; }
            .calculator-native-bar > menuitem { padding:0; min-width:0; min-height:0; }
            .calculator-native-menu { padding:0; border:0; margin:0; background:#c0c0c0; background-image:none; box-shadow:none; }
            .calculator-native-menu > menuitem { padding:0; min-height:0; min-width:0; }
            .calculator-native-menu > separator { min-height:0; padding:0; margin:0; background:#c0c0c0; box-shadow:none; }
            """)
            Gtk.StyleContext.add_provider_for_screen(self.get_screen(),css,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION+5)
            self.connect('destroy',lambda *_:Gtk.StyleContext.remove_provider_for_screen(self.get_screen(),css))
            definitions=(
                ('_Edit',30,109,(('_Copy',self.copy,'c',False),('_Paste',self.paste,'v',False))),
                ('_View',35,91,(('_Scientific',self.scientific,None,False),('S_tandard',lambda _:None,None,True))),
                ('_Help',32,126,(('_Help Topics',self.help,None,False),None,('_About Calculator',self.about,None,False))),
            )
            for title,heading_width,width,items in definitions:
                root=self.bitmap_item(title,heading_width,18,heading=True)
                menu=Gtk.Menu();menu.set_reserve_toggle_size(False);menu.get_style_context().add_class('calculator-native-menu');root.set_submenu(menu);bar.append(root)
                self.menus[title.replace('_','').lower()]=menu
                menu.connect('key-press-event',self.menu_key)
                menu.connect('button-release-event',self.menu_release)
                menu.set_property('rect-anchor-dx',-1)
                for row_index,row in enumerate(items):
                    if row is None:
                        separator=Gtk.SeparatorMenuItem();separator.set_size_request(width,9)
                        def draw_separator(widget,context,width=width):
                            font=self.menu_font()
                            if font is None:return False
                            from win95lx.shell.widgets import Painter,FACE,LIGHT,SHADOW,BLACK
                            p=Painter(context,font);h=widget.get_allocated_height();p.fill(0,0,width,h,FACE);p.fill(1,0,1,h,LIGHT);p.fill(width-2,0,1,h,SHADOW);p.fill(width-1,0,1,h,BLACK);p.fill(3,3,width-6,1,SHADOW);p.fill(3,4,width-6,1,LIGHT);return False
                        separator.connect_after('draw',draw_separator);menu.append(separator);continue
                    caption,callback,shortcut,checked=row
                    top=3 if row_index==0 else 0;bottom=3 if row_index==len(items)-1 else 0
                    item=self.bitmap_item(caption,width,17+top+bottom,('Ctrl+'+shortcut.upper()) if shortcut else '',checked,top=top,bottom=bottom)
                    item.win95_mnemonic=caption[caption.index('_')+1].lower()
                    item.connect('activate',callback);menu.append(item);self.menu_items[caption.replace('_','')]=item
                    if shortcut:
                        item.add_accelerator('activate',accelerators,Gdk.keyval_from_name(shortcut),Gdk.ModifierType.CONTROL_MASK,Gtk.AccelFlags(0));item.get_child().set_accel_widget(None)
                    if caption=='_Paste':self.paste_item=item;item.set_sensitive(False)
                menu.set_size_request(width,-1)
            self.menus['edit'].connect('show',self.refresh_paste_capability)
            self._clipboard_handler=self.clipboard.connect('owner-change',self.refresh_paste_capability)
            return bar

        def menu_release(self,menu,event):
            if event.button!=1:return False
            px,py=event.x_root,event.y_root
            for popup in self.menus.values():
                if popup.get_mapped():
                    x,y=popup.get_window().get_origin()[-2:];rect=popup.get_allocation()
                    if x<=px<x+rect.width and y<=py<y+rect.height:return False
            wx,wy=self.get_position()
            for heading in self.menu_bar.get_children():
                x,y=heading.translate_coordinates(self,0,0);rect=heading.get_allocation()
                if wx+x<=px<wx+x+rect.width and wy+y<=py<wy+y+rect.height:return False
            # A drag that began in a heading and ends outside cancels tracking.
            # Leave row releases to GTK so commands activate exactly once.
            menu.popdown();self.menu_bar.cancel();return True

        def menu_key(self,menu,event):
            name=(Gdk.keyval_name(event.keyval) or '').lower()
            for item in menu.get_children():
                caption=next((label for label,value in self.menu_items.items() if value is item),None)
                if caption and name==getattr(item,'win95_mnemonic','') and item.get_sensitive():
                    menu.popdown();item.activate();return True
            return False

        def cleanup_calculator(self,*_):
            self._closed=True
            if self._clipboard_handler is not None:
                if self.clipboard.handler_is_connected(self._clipboard_handler):self.clipboard.disconnect(self._clipboard_handler)
                self._clipboard_handler=None

        def scientific(self,_):
            self.message('Calculator','Scientific mode is not implemented yet. Standard mode remains active. Scientific functions, number bases, statistics and scientific-mode settings are incomplete.')

        def key_font(self):
            if getattr(self,'_bitmap_key_font',None) is None:
                from pathlib import Path
                from win95lx.assets.bitmap import BitmapFont
                assets=getattr(self,'dialog_assets',None)
                if assets is not None and (Path(assets)/'calculator-system-10.fnt').is_file():
                    self._bitmap_key_font=BitmapFont((Path(assets)/'calculator-system-10.fnt').read_bytes())
            return getattr(self,'_bitmap_key_font',None)

        def draw_readout(self,widget,context):
            font=self.menu_font()
            if font is None:return False
            from win95lx.shell.widgets import Painter,BLACK,LIGHT
            p=Painter(context,font);w,h=widget.get_allocated_width(),widget.get_allocated_height()
            p.bevel(0,0,w,h,True);p.fill(1,1,w-3,1,BLACK);p.fill(1,1,1,h-3,BLACK);p.fill(2,2,w-4,h-4,LIGHT)
            text=widget.get_text();context.save();context.rectangle(3,3,w-6,h-6);context.clip();p.text(text,w-8-font.width(text),6);context.restore();return False

        def draw_memory(self,widget,context):
            font=self.menu_font()
            if font is None:return False
            from win95lx.shell.widgets import Painter,BLACK
            p=Painter(context,font);w,h=widget.get_allocated_width(),widget.get_allocated_height();p.bevel(0,0,w,h,True);p.fill(1,1,w-3,1,BLACK);p.fill(1,1,1,h-3,BLACK)
            if widget.get_text():p.text(widget.get_text(),(w-font.width(widget.get_text()))//2,(h-font.height)//2+1)
            return False

        def draw_key(self,widget,context,key,style):
            font=self.key_font()
            if font is None:return False
            from win95lx.shell.widgets import Painter
            from win95lx.control_panel.regional_preferences import current
            text=current().decimal if key=='.' else key
            p=Painter(context,font);w,h=widget.get_allocated_width(),widget.get_allocated_height();pressed=bool(widget.get_state_flags()&Gtk.StateFlags.ACTIVE)
            p.bevel(0,0,w,h,pressed)
            color={'operation':(255,0,0),'function':(0,0,128),'command':(128,0,0)}.get(style,(0,0,255))
            offset=int(pressed);p.text(text,(w-font.width(text))//2+offset,(h-font.height)//2+offset,color)
            return False

        def button(self, key, style, width=KEY_WIDTH):
            button = Gtk.Button(label=key)
            if key=='.':self.decimal_button=button
            button.set_size_request(width, KEY_HEIGHT)
            button.set_focus_on_click(False)
            button.get_style_context().add_class('key')
            if style:
                button.get_style_context().add_class(style)
            button.connect('clicked', lambda _: self.press(key))
            button.connect_after('draw',self.draw_key,key,style)
            return button

        def refresh(self):
            from win95lx.control_panel.regional_preferences import current
            self.readout.set_text(self.calculator.display if self.calculator.error else current().calculator_text(self.calculator.display))
            self.decimal_button.set_label(current().decimal)
            self.memory_indicator.set_text('M' if self.calculator.memory_active else '')

        def press(self, key):
            self.calculator.press(key)
            self.refresh()

        def copy(self, _):
            if not self.calculator.error:
                from win95lx.control_panel.regional_preferences import current
                self.clipboard.set_text(current().calculator_text(self.calculator.display), -1)

        def paste(self, _):
            if self._closed:return
            self.clipboard.request_text(self.paste_text)

        def paste_text(self, _, text):
            if self._closed:return
            from win95lx.control_panel.regional_preferences import current
            if text is not None and self.calculator.paste(current().calculator_input(text)):
                self.refresh()

        def message(self, title, body):
            return message_box(self,title,body,Gtk.MessageType.INFO)

        def help(self, _):
            self.message(
                'Calculator Help',
                'Use the keypad or number keys. Enter evaluates, Backspace removes a digit, '
                'Delete clears the entry, and Esc clears the calculation. F9 changes the sign. '
                'Memory shortcuts use Ctrl+L, Ctrl+R, Ctrl+M, and Ctrl+P.',
            )

        def about(self, _):
            about_dialog(self, 'Calculator')

        def on_key(self, _, event):
            # GTK menu shells own Enter/Escape/arrows while a menu is active.
            grab=Gtk.grab_get_current()
            if isinstance(grab,Gtk.MenuShell) or self.menu_bar.get_selected_item() is not None or any(menu.get_visible() for menu in self.menus.values()):return False
            name = Gdk.keyval_name(event.keyval) or ''
            if event.state & Gdk.ModifierType.CONTROL_MASK:
                key = {'l': 'MC', 'r': 'MR', 'm': 'MS', 'p': 'M+'}.get(name.lower())
            else:
                key = {
                    'Return': '=', 'KP_Enter': '=', 'equal': '=', 'KP_Equal': '=',
                    'BackSpace': 'Back', 'Escape': 'C', 'Delete': 'CE', 'KP_Delete': 'CE',
                    'period': '.', 'KP_Decimal': '.', 'KP_Separator': '.',
                    'plus': '+', 'minus': '-', 'asterisk': '*', 'slash': '/',
                    'KP_Add': '+', 'KP_Subtract': '-', 'KP_Multiply': '*', 'KP_Divide': '/',
                    'percent': '%', 'F9': '+/-',
                }.get(name)
                digit = name.removeprefix('KP_')
                if key is None and len(digit) == 1 and digit in '0123456789':
                    key = digit
                if key is None:
                    from win95lx.control_panel.regional_preferences import current
                    code=Gdk.keyval_to_unicode(event.keyval)
                    if code and chr(code)==current().decimal:key='.'
            if key is None:
                return False
            self.press(key)
            return True

    return CalculatorWindow()


def main():
    window = build_window()
    from gi.repository import Gtk
    window.connect('destroy', Gtk.main_quit)
    window.show_all()
    Gtk.main()


if __name__ == '__main__':
    main()
