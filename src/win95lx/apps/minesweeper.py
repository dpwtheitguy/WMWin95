"""Classic Minesweeper for the Win95LX desktop."""
from io import BytesIO
import random
import time


DIFFICULTIES = {
    'Beginner': (8, 8, 10),
    'Intermediate': (16, 16, 40),
    'Expert': (30, 16, 99),
}
CELL = 16
MARGIN = 9
BOARD_Y = 52


class Minefield:
    """A minefield with first-click safety, flags, and chord reveals."""

    def __init__(self, width, height, mine_count, rng=None):
        self.width = width
        self.height = height
        self.mine_count = mine_count
        self.rng = rng if rng is not None else random.Random()
        self.cells = {(x, y) for y in range(height) for x in range(width)}
        if not 0 < mine_count < len(self.cells):
            raise ValueError('Mine count must leave at least one safe cell')
        self.mines = set()
        self.revealed = set()
        self.flags = set()
        self.questions = set()
        self.state = 'ready'
        self.exploded = None

    def neighbors(self, cell):
        x, y = cell
        return {
            (x + dx, y + dy)
            for dy in (-1, 0, 1)
            for dx in (-1, 0, 1)
            if (dx or dy) and (x + dx, y + dy) in self.cells
        }

    def number(self, cell):
        return len(self.neighbors(cell) & self.mines)

    def mark(self, cell, questions=True):
        if self.state not in ('ready', 'playing') or cell not in self.cells or cell in self.revealed:
            return
        if cell in self.flags:
            self.flags.remove(cell)
            if questions:
                self.questions.add(cell)
        elif cell in self.questions:
            self.questions.remove(cell)
        else:
            self.flags.add(cell)

    def reveal(self, cell):
        if self.state not in ('ready', 'playing') or cell not in self.cells or cell in self.flags:
            return
        if self.state == 'ready':
            self.mines = set(self.rng.sample(sorted(self.cells - {cell}), self.mine_count))
            self.state = 'playing'
        self._reveal_cells({cell})

    def chord(self, cell):
        if self.state != 'playing' or cell not in self.revealed:
            return
        around = self.neighbors(cell)
        if len(around & self.flags) == self.number(cell):
            self._reveal_cells(around)

    def _reveal_cells(self, cells):
        pending = cells - self.flags - self.revealed
        while pending:
            cell = pending.pop()
            if cell in self.mines:
                self.exploded = cell
                self.state = 'lost'
                return
            self.questions.discard(cell)
            self.revealed.add(cell)
            if not self.number(cell):
                pending.update(self.neighbors(cell) - self.revealed - self.flags)
        if len(self.revealed) == len(self.cells) - self.mine_count:
            self.flags = self.mines.copy()
            self.questions.clear()
            self.state = 'won'


# Native resource500 labels/order retained independently of GTK widgets.
GAME_MENU=(('&New','new',510,'F2'),None,('&Beginner','Beginner',521,''),
 ('&Intermediate','Intermediate',522,''),('&Expert','Expert',523,''),('&Custom...','custom',524,''),None,
 ('&Marks (?)','marks',527,''),('Co&lor','color',529,''),None,
 ('Best &Times...','times',528,''),None,('E&xit','exit',512,''))
HELP_MENU=(('&Help Topics','help',591,''),None,('&About Minesweeper','about',596,''))
MENU_PROFILES=(('&Game',GAME_MENU,127),('&Help',HELP_MENU,142))
CELL=16
MARGIN=12
BOARD_Y=55
BLACK=(0,0,0)
WHITE=(1,1,1)
PANEL=(192/255,192/255,192/255)
GRAY=(128/255,128/255,128/255)

def rectangle(context,x,y,width,height,color):
    context.set_source_rgb(*color);context.rectangle(x,y,width,height);context.fill()

def bevel(context,x,y,width,height,depth,raised,shadow=GRAY):
    rectangle(context,x,y,width,height,PANEL)
    first,last=(WHITE,shadow)if raised else(shadow,WHITE)
    for i in range(depth):
        rectangle(context,x+i,y+i,width-2*i-1,1,first)
        rectangle(context,x+i,y+i,1,height-2*i-1,first)
        rectangle(context,x+width-1-i,y+i+1,1,height-2*i-1,last)
        rectangle(context,x+i+1,y+height-1-i,width-2*i-1,1,last)

def asset_directory(assets=None):
    from pathlib import Path
    if assets is not None:return Path(assets)
    root=Path(__file__).resolve().parents[3]
    for path in (root/'assets',root/'private/shell-assets'):
        if(path/'winmine-cells-color.png').is_file():return path
    raise FileNotFoundError('Prepare the original Minesweeper artwork before starting the game.')

def load_sprites(assets):
    import cairo
    return {(kind,mode):cairo.ImageSurface.create_from_png(str(assets/f'winmine-{kind}-{mode}.png'))
            for kind in ('cells','digits','faces')for mode in ('color','mono')}

def sprite(context,image,index,width,height,x,y):
    context.save();context.rectangle(x,y,width,height);context.clip()
    context.set_source_surface(image,x,y-index*height);context.paint();context.restore()

def counter_indices(value):
    value=min(999,max(-99,int(value)))
    return tuple(0 if char=='-'else 11-int(char)for char in f'{value:03d}')

def cell_index(field,cell,pressed=None):
    if field.state=='lost':
        if cell==field.exploded:return 3
        if cell in field.flags:return 1 if cell in field.mines else 4
        if cell in field.mines:return 5
    if cell in field.revealed:return 15-field.number(cell)
    if cell in field.flags:return 1
    pushed=pressed and (pressed==(cell,1) or pressed[1]==2 and pressed[0]is not None and cell in field.neighbors(pressed[0]))
    if cell in field.questions:return 6 if pushed else 2
    return 15 if pushed else 0

def face_index(field,pressed=None):
    if pressed==(None,1):return 0
    if field.state=='lost':return 2
    if field.state=='won':return 1
    if pressed and pressed[0]is not None and pressed[1]in(1,2):return 3
    return 4

def render_field(field,sprites,elapsed=0,pressed=None,keyboard=False,selected=(0,0),color=True):
    import cairo
    width=field.width*CELL+24;height=field.height*CELL+67
    surface=cairo.ImageSurface(cairo.FORMAT_RGB24,width,height);cr=cairo.Context(surface)
    cr.set_antialias(cairo.ANTIALIAS_NONE);rectangle(cr,0,0,width,height,PANEL)
    shadow=GRAY if color else BLACK
    bevel(cr,0,0,width,height,3,True,shadow);bevel(cr,9,9,width-18,37,2,False,shadow)
    mode='color'if color else'mono'
    for x,value in ((17,field.mine_count-len(field.flags)),(width-58,elapsed)):
        bevel(cr,x-1,15,41,25,1,False,shadow)
        for column,index in enumerate(counter_indices(value)):sprite(cr,sprites['digits',mode],index,13,23,x+13*column,16)
    face_x=(width-24)//2
    rectangle(cr,face_x-1,15,26,26,shadow)
    rectangle(cr,face_x+24,15,1,1,PANEL);rectangle(cr,face_x-1,40,1,1,PANEL)
    sprite(cr,sprites['faces',mode],face_index(field,pressed),24,24,(width-24)//2,16)
    bevel(cr,9,52,field.width*CELL+6,field.height*CELL+6,3,False,shadow)
    for cell in sorted(field.cells):
        x=MARGIN+cell[0]*CELL;y=BOARD_Y+cell[1]*CELL
        sprite(cr,sprites['cells',mode],cell_index(field,cell,pressed),16,16,x,y)
        if keyboard and cell==selected:
            cr.set_source_rgb(0,0,0);cr.set_line_width(1);cr.set_dash([1,1]);cr.rectangle(x+2.5,y+2.5,11,11);cr.stroke();cr.set_dash([])
    return surface

def custom_dimensions(width,height,mines):
    def number(value):
        try:return int(value)
        except(ValueError,TypeError):return 0
    width=max(8,min(30,number(width)));height=max(8,min(24,number(height)))
    return width,height,max(10,min((width-1)*(height-1),number(mines)))

def build_window(assets=None):
    """Build a standalone GTK3 Minesweeper window."""
    import cairo
    import gi
    gi.require_version('Gdk', '3.0')
    gi.require_version('GdkPixbuf', '2.0')
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gdk, GdkPixbuf, GLib, Gtk
    from win95lx.apps.dialogs import run_dialog

    class FlatCheckMenuItem(Gtk.CheckMenuItem):
        def do_toggle_size_request(self,_requisition):return 0

    class MinesweeperWindow(Gtk.Window):
        def __init__(self):
            super().__init__(title='Minesweeper')
            self.set_resizable(False)
            self.set_icon_name('mines')
            self.win95_frame_padding=2;self.win95_frame_spacing=1;self.win95_native_frame=True;self.win95_caption_text_x=20
            self.assets=self.dialog_assets=asset_directory(assets)
            from win95lx.assets.bitmap import BitmapFont
            self.font=BitmapFont((self.assets/'ms-sans-serif-8.fnt').read_bytes())
            self.sprites=load_sprites(self.assets);self.menu_check=cairo.ImageSurface.create_from_png(str(self.assets/'menu-check.png'))
            geometry=Gdk.Geometry();geometry.min_width=160;self.set_geometry_hints(None,geometry,Gdk.WindowHints.MIN_SIZE)
            self.get_style_context().add_class('win95-minesweeper')
            style = Gtk.CssProvider()
            style.load_from_data(b"""
                window.win95-minesweeper { background:#c0c0c0; }
                .win95-mine-menubar.win95-app-menubar,.win95-mine-menubar { background:#c0c0c0; background-image:none; border:0; padding:0; margin:0; min-height:19px; }
                .win95-mine-menubar > menuitem { padding:0; margin:0; border:0; min-height:19px; min-width:0; }
                menu.win95-mine-menu { background:#c0c0c0; background-image:none; border:3px solid transparent; border-radius:0; padding:0; margin:0; box-shadow:none; }
                menu.win95-mine-menu > menuitem { padding:0; margin:0; border:0; min-height:17px; min-width:0; }
                menu.win95-mine-menu > menuitem check { min-height:0; min-width:0; margin:0; padding:0; border:0; -gtk-icon-source:none; opacity:0; }
                menu.win95-mine-menu > separator { padding:0; margin:0; border:0; min-height:9px; background:none; }
            """)
            Gtk.StyleContext.add_provider_for_screen(self.get_screen(),style,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION+20)
            self.connect('destroy',lambda *_:Gtk.StyleContext.remove_provider_for_screen(self.get_screen(),style))
            self.difficulty = 'Beginner'
            self.questions=True;self.color=True;self.custom=(8,8,10)
            self.times={name:{'seconds':999,'name':'Anonymous'}for name in DIFFICULTIES}
            from pathlib import Path
            import json
            try:
                saved=json.loads((Path.home()/'.config/win95lx/minesweeper.json').read_text())
                if saved.get('difficulty')in(*DIFFICULTIES,'Custom'):self.difficulty=saved['difficulty']
                if type(saved.get('questions'))is bool:self.questions=saved['questions']
                if type(saved.get('color'))is bool:self.color=saved['color']
                if isinstance(saved.get('custom'),list)and len(saved['custom'])==3:self.custom=custom_dimensions(*saved['custom'])
                for name in DIFFICULTIES:
                    score=saved.get('times',{}).get(name,{})
                    if type(score.get('seconds'))is int and 0<=score['seconds']<=999 and isinstance(score.get('name'),str):self.times[name]={'seconds':score['seconds'],'name':score['name'][:32]}
            except(OSError,ValueError,TypeError,AttributeError):pass
            layout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            self.add(layout)
            self.menu = self.menu_bar()
            layout.pack_start(self.menu, False, False, 0)
            self.board = Gtk.EventBox()
            self.image = Gtk.Image()
            self.image.set_halign(Gtk.Align.START);self.image.set_valign(Gtk.Align.START)
            self.board.add(self.image)
            layout.pack_start(self.board, False, False, 0)
            self.board.set_can_focus(True)
            self.board.add_events(
                Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK,
            )
            self.board.connect('button-press-event', self.press_button)
            self.board.connect('button-release-event', self.release_button)
            self.connect('key-press-event', self.press_key)
            self.connect('destroy', self.stop_timer)
            self.new_game()
            self.timer = GLib.timeout_add(150, self.tick)

        def menu_checked(self,action):
            if action in DIFFICULTIES:return self.difficulty==action
            if action=='custom':return self.difficulty=='Custom'
            if action=='marks':return self.questions
            if action=='color':return self.color
            return False

        def menu_bar(self):
            from win95lx.shell.widgets import Painter,FACE,LIGHT,NAVY,BLACK,SHADOW
            from win95lx.shell.command_button import parse_label
            bar=Gtk.MenuBar();bar.get_style_context().add_class('win95-mine-menubar')
            self.accels=Gtk.AccelGroup();self.add_accel_group(self.accels)
            self.menu_entries={};self.popup_menus=[]
            def outside_release(_menu,event):
                if event.button!=1:return False
                px,py=event.x_root,event.y_root
                for popup in self.popup_menus:
                    if popup.get_mapped():
                        origin=popup.get_window().get_origin();x,y=origin[-2:]
                        if x<=px<x+popup.get_allocated_width()and y<=py<y+popup.get_allocated_height():return False
                wx,wy=self.get_position()
                for heading in bar.get_children():
                    hx,hy=heading.translate_coordinates(self,0,0)
                    if wx+hx<=px<wx+hx+heading.get_allocated_width()and wy+hy<=py<wy+hy+heading.get_allocated_height():return False
                for popup in self.popup_menus:popup.popdown()
                bar.cancel();return True
            def content(item,label,width,height,draw,paint_item=False):
                # Keep GtkMenuItem's original GtkAccelLabel as its sole child.
                # The native Cairo pass must not insert an event-owning overlay.
                hidden=item.get_child();item.win95_hidden_label=hidden
                if hidden is not None:hidden.set_opacity(0);hidden.set_mnemonic_widget(item)
                item.set_size_request(width,height);item.connect_after('draw',draw)
                item.win95_label=label;item.get_accessible().set_name(parse_label(label)[0])
            for title,rows,width in MENU_PROFILES:
                top=Gtk.MenuItem.new_with_mnemonic(title.replace('&','_'))
                text,mnemonic=parse_label(title)
                def top_draw(area,cr,text=text,mnemonic=mnemonic,item=top):
                    p=Painter(cr,self.font);selected=bool(item.get_state_flags()&Gtk.StateFlags.PRELIGHT)
                    p.fill(0,0,area.get_allocated_width(),19,FACE)
                    if selected:p.fill(1,0,area.get_allocated_width()-1,18,NAVY)
                    p.menu_text(text,6,2,LIGHT if selected else BLACK,mnemonic)
                    return False
                content(top,title,self.font.width(text)+12,19,top_draw)
                menu=Gtk.Menu();menu.get_style_context().add_class('win95-mine-menu');menu.set_reserve_toggle_size(False)
                menu.set_property('rect-anchor-dy',-1);menu.set_property('rect-anchor-dx',0)
                menu.set_border_width(3);menu.set_size_request(width,-1);menu.win95_profile_rows=rows;menu.win95_profile_title=title
                self.popup_menus.append(menu);menu.add_events(Gdk.EventMask.BUTTON_RELEASE_MASK);menu.connect('button-release-event',outside_release);top.set_submenu(menu);bar.append(top)
                # Native framing is painted after child rows, outside their3px inset.
                def frame_draw(widget,cr):
                    p=Painter(cr,self.font);w=widget.get_allocated_width();h=widget.get_allocated_height()
                    p.fill(0,0,w,1,FACE);p.fill(0,0,1,h,FACE)
                    p.fill(1,1,w-2,1,LIGHT);p.fill(1,1,1,h-2,LIGHT)
                    p.fill(w-2,1,1,h-2,SHADOW);p.fill(1,h-2,w-2,1,SHADOW)
                    p.fill(w-1,0,1,h,BLACK);p.fill(0,h-1,w,1,BLACK)
                    return False
                menu.connect_after('draw',frame_draw)
                for row in rows:
                    if row is None:
                        item=Gtk.SeparatorMenuItem();area=Gtk.DrawingArea();area.set_size_request(width-6,9);item.add(area)
                        def separator_draw(area,cr):
                            p=Painter(cr,self.font);w=area.get_allocated_width();p.fill(0,0,w,9,FACE);p.fill(0,3,w,1,SHADOW);p.fill(0,4,w,1,LIGHT);return False
                        area.connect('draw',separator_draw);menu.append(item);continue
                    label,action,command,shortcut=row
                    checked=action in (*DIFFICULTIES,'custom','marks','color')
                    item=FlatCheckMenuItem(label=label.replace('&','_'),use_underline=True)if checked else Gtk.MenuItem.new_with_mnemonic(label.replace('&','_'))
                    item.win95_command=command;self.menu_entries[action]=item
                    def row_draw(area,cr,item=item,label=label,action=action,shortcut=shortcut):
                        p=Painter(cr,self.font);selected=bool(item.get_state_flags()&Gtk.StateFlags.PRELIGHT)
                        color=LIGHT if selected else BLACK;p.fill(0,0,area.get_allocated_width(),17,NAVY if selected else FACE)
                        text,mnemonic=parse_label(label);p.menu_text(text,21,1,color,mnemonic)
                        if shortcut:p.text(shortcut,90,1,color)
                        if self.menu_checked(action):
                            cr.save();cr.set_source_rgb(*(v/255 for v in color));cr.mask_surface(self.menu_check,6,5);cr.restore()
                        return False
                    content(item,label,width-6,17,row_draw,True)
                    item.connect('activate',lambda _,action=action:self.perform(action));menu.append(item)
                    if shortcut:
                        key,modifiers=Gtk.accelerator_parse(shortcut);item.add_accelerator('activate',self.accels,key,modifiers,Gtk.AccelFlags(0))
                        if isinstance(item.win95_hidden_label,Gtk.AccelLabel):item.win95_hidden_label.set_accel_widget(None)
            self.sync_menu_checks()
            return bar

        def sync_menu_checks(self):
            self.syncing_checks=True
            for action,item in self.menu_entries.items():
                if isinstance(item,Gtk.CheckMenuItem):item.set_active(self.menu_checked(action))
                item.queue_draw()
            self.syncing_checks=False

        def persist(self):
            from pathlib import Path
            import json
            path=Path.home()/'.config/win95lx/minesweeper.json'
            value={'difficulty':self.difficulty,'custom':list(self.custom),'questions':self.questions,'color':self.color,'times':self.times}
            try:
                path.parent.mkdir(parents=True,exist_ok=True);temp=path.with_suffix('.json.next');temp.write_text(json.dumps(value,indent=2)+'\n');temp.replace(path);return True
            except OSError as error:
                from win95lx.apps.dialogs import message_box
                message_box(self,'Minesweeper',str(error),Gtk.MessageType.ERROR);return False

        def perform(self,action):
            if getattr(self,'syncing_checks',False):return
            for menu in self.popup_menus:menu.popdown()
            self.menu.cancel()
            if action=='new':self.new_game()
            elif action in DIFFICULTIES:
                old=self.difficulty;self.difficulty=action
                if self.persist():self.new_game()
                else:self.difficulty=old
            elif action=='custom':self.custom_dialog()
            elif action in ('marks','color'):
                attr='questions'if action=='marks'else'color';old=getattr(self,attr);setattr(self,attr,not old)
                if not self.persist():setattr(self,attr,old)
                elif action=='marks'and not self.questions:self.field.questions.clear()
                self.render_board()
            elif action=='times':self.best_times_dialog()
            elif action=='exit':self.destroy()
            elif action=='help':self.help(None)
            elif action=='about':
                from win95lx.apps.dialogs import about_dialog
                about_dialog(self,'Minesweeper')
            self.sync_menu_checks()

        def help(self,_):
            from win95lx.apps.dialogs import message_box
            message_box(self,'Minesweeper Help','Uncover every square that has no mine. Numbers count adjacent mines. '
                'Left-click to uncover, right-click to mark, and middle-click or both buttons on a number to uncover its neighbors when its flags match. '
                'F2 starts a new game. Arrow keys move the selection; Space uncovers, F marks, and Enter chords.',Gtk.MessageType.INFO)

        def new_game(self,*_):
            dimensions=self.custom if self.difficulty=='Custom'else DIFFICULTIES[self.difficulty]
            self.field=Minefield(*dimensions);self.started=None;self.elapsed=0;self.pressed=None;self.selected=(0,0);self.keyboard=False;self.recorded=False
            self.render_board();width=self.field.width*16+24;height=self.field.height*16+67
            wrapped=hasattr(self,'win95_key_controller')
            self.resize(max(160,width+(6 if wrapped else 0)),height+(44 if wrapped else 19))

        def custom_dialog(self):
            value=self.game_dialog('custom')
            if value is None:return
            old=(self.difficulty,self.custom);self.custom=custom_dimensions(value['width'],value['height'],value['mines']);self.difficulty='Custom'
            if self.persist():self.new_game()
            else:self.difficulty,self.custom=old

        def reset_times(self):
            old=self.times;self.times={name:{'seconds':999,'name':'Anonymous'}for name in DIFFICULTIES}
            if not self.persist():self.times=old;return False
            return True

        def best_times_dialog(self):self.game_dialog('times')

        def game_dialog(self,kind):
            from win95lx.shell.text_entry import TextEntry
            from win95lx.shell.widgets import Painter,FACE,BLACK,LIGHT,NAVY,SHADOW
            from win95lx.shell.command_button import draw_command_button,parse_label
            # win95lx-theme-allow[gtk]: because this modal hosts a shared role-painted canvas while GTK retains modal responses and input ownership.
            dialog=Gtk.Dialog(title='Custom Field'if kind=='custom'else'Best Times',transient_for=self,modal=True)
            dialog.set_decorated(False);dialog.set_resizable(False);dialog.set_skip_taskbar_hint(True)
            width,height=(237,135)if kind=='custom'else(330,178);dialog.set_default_size(width,height)
            fields={name:TextEntry(str(value))for name,value in zip(('height','width','mines'),(self.custom[1],self.custom[0],self.custom[2]))}if kind=='custom'else{}
            rects={name:(78,32+35*i,60,20)for i,name in enumerate(fields)}
            buttons=[('ok',(149,32,75,23),'OK'),('cancel',(149,60,75,23),'Cancel')]if kind=='custom'else[('reset',(143,143,84,23),'&Reset Scores'),('ok',(233,143,84,23),'OK')]
            order=[*fields,*[key for key,_,_ in buttons]];focus=[order[0]if fields else'ok'];pressed=[None]
            if fields:fields[focus[0]].select_all()
            content=dialog.get_content_area();content.set_border_width(0);content.set_spacing(0);dialog.get_action_area().set_no_show_all(True);dialog.get_action_area().hide()
            area=Gtk.DrawingArea();area.set_size_request(width,height);area.set_can_focus(True);content.pack_start(area,True,True,0)
            def draw(_,cr):
                p=Painter(cr,self.font);p.window_frame(0,0,width,height);p.fill(3,3,width-6,18,'ActiveTitle');p.text(dialog.get_title(),5,3,'TitleText',bold=True);p.caption_button('close',width-20,4)
                if fields:
                    for name,entry in fields.items():
                        x,y,w,h=rects[name];p.menu_text(name.capitalize()+':',13,y+4,'ButtonText',0);p.bevel(x,y,w,h,True)
                        p.fill(x+1,y+1,w-2,1,'ButtonDkShadow');p.fill(x+1,y+1,1,h-2,'ButtonDkShadow');p.fill(x+2,y+2,w-4,h-4,'Window')
                        cr.save();cr.rectangle(x+3,y+2,w-6,h-4);cr.clip();a,b=entry.selection
                        if focus[0]==name and a!=b:p.fill(x+3+self.font.width(entry.text[:a]),y+3,self.font.width(entry.text[a:b]),13,'Hilight')
                        p.text(entry.text[:a],x+3,y+3,'WindowText');p.text(entry.text[a:b],x+3+self.font.width(entry.text[:a]),y+3,'HilightText'if focus[0]==name and a!=b else'WindowText');p.text(entry.text[b:],x+3+self.font.width(entry.text[:b]),y+3,'WindowText')
                        if focus[0]==name and a==b:p.fill(x+3+self.font.width(entry.text[:entry.cursor]),y+3,1,13,'WindowText')
                        cr.restore()
                else:
                    p.bevel(14,37,302,98,True);p.fill(20,34,112,13,'ButtonFace');p.text('Fastest Mine Sweepers',22,34,'ButtonText')
                    for i,name in enumerate(DIFFICULTIES):
                        value=self.times[name];p.text(name+':',24,54+26*i,'ButtonText');p.text(str(value['seconds'])+' seconds',119,54+26*i,'ButtonText')
                        cr.save();cr.rectangle(215,54+26*i,98,13);cr.clip();p.text(value['name'],215,54+26*i,'ButtonText');cr.restore()
                for key,rect,label in buttons:draw_command_button(p,label,rect,default=key=='ok',focused=focus[0]==key,pressed=pressed[0]==key)
                return False
            def activate(action):
                if action=='reset':self.reset_times();area.queue_draw()
                else:dialog.response(Gtk.ResponseType.OK if action=='ok'else Gtk.ResponseType.CANCEL)
            def press(_,event):
                if event.button!=1:return False
                if width-20<=event.x<width-4 and 4<=event.y<18:pressed[0]='cancel'
                for name,(x,y,w,h)in rects.items():
                    if x<=event.x<x+w and y<=event.y<y+h:focus[0]=name;fields[name].select_all()
                for key,(x,y,w,h),_ in buttons:
                    if x<=event.x<x+w and y<=event.y<y+h:focus[0]=pressed[0]=key
                area.queue_draw();return True
            def release(_,event):
                action=pressed[0];pressed[0]=None
                if action=='cancel'and width-20<=event.x<width-4 and 4<=event.y<18:activate('cancel')
                elif action:
                    rect=next((r for key,r,_ in buttons if key==action),None)
                    if rect and rect[0]<=event.x<rect[0]+rect[2]and rect[1]<=event.y<rect[1]+rect[3]:activate(action)
                area.queue_draw();return True
            def key(_,event):
                name=Gdk.keyval_name(event.keyval);ctrl=bool(event.state&Gdk.ModifierType.CONTROL_MASK)
                if name=='Escape':activate('cancel')
                elif name in('Return','KP_Enter'):activate('ok')
                elif name in('Tab','ISO_Left_Tab'):
                    step=-1 if name=='ISO_Left_Tab'or event.state&Gdk.ModifierType.SHIFT_MASK else 1;focus[0]=order[(order.index(focus[0])+step)%len(order)]
                    if focus[0]in fields:fields[focus[0]].select_all()
                elif name=='space'and focus[0]not in fields:activate(focus[0])
                elif event.state&Gdk.ModifierType.MOD1_MASK:
                    target={'h':'height','w':'width','m':'mines'}.get((name or'').lower())
                    if target in fields:focus[0]=target;fields[target].select_all()
                    elif(name or'').lower()=='r'and kind=='times':activate('reset')
                elif focus[0]in fields:
                    entry=fields[focus[0]]
                    if ctrl and(name or'').lower()in('c','x','v'):
                        clipboard=Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD);a,b=entry.selection
                        if name.lower()in('c','x'):clipboard.set_text(entry.text[a:b],-1)
                        if name.lower()=='x':entry.replace('')
                        if name.lower()=='v':entry.replace((clipboard.wait_for_text()or'')[:64])
                    elif ctrl or len(entry.text)<64 or entry.selection[0]!=entry.selection[1] or name in('BackSpace','Delete','Home','End','Left','Right'):entry.key(name,event.string,ctrl,bool(event.state&Gdk.ModifierType.SHIFT_MASK))
                area.queue_draw();return True
            area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK|Gdk.EventMask.BUTTON_RELEASE_MASK);area.connect('draw',draw);area.connect('button-press-event',press);area.connect('button-release-event',release);dialog.connect('key-press-event',key)
            from win95lx.apps.gtk_controls import watch_system_appearance
            watch_system_appearance(area)
            dialog.connect('delete-event',lambda *_:(dialog.response(Gtk.ResponseType.CANCEL),True)[1])
            x,y=self.get_position();dialog.move(max(0,min(x+27,self.get_screen().get_width()-width)),max(0,min(y+68,self.get_screen().get_height()-height-28)))
            dialog.show_all();area.grab_focus()
            try:return {name:entry.text for name,entry in fields.items()}if run_dialog(dialog)==Gtk.ResponseType.OK and fields else None
            finally:dialog.destroy()

        def stop_timer(self, *_):
            GLib.source_remove(self.timer)

        def tick(self):
            if self.field.state == 'playing' and self.started is not None:
                elapsed = min(999, int(time.monotonic() - self.started) + 1)
                if elapsed != self.elapsed:
                    self.elapsed = elapsed
                    self.render_board()
            return True

        def play_move(self, cell, action):
            if action == 'reveal':
                self.field.reveal(cell)
                if self.field.state != 'ready' and self.started is None:
                    self.started = time.monotonic()
                    self.elapsed = 1
            elif action == 'mark':
                self.field.mark(cell, self.questions)
            elif action == 'chord':
                self.field.chord(cell)
            if self.field.state=='won'and not self.recorded:
                self.recorded=True;self.render_board()
                if self.difficulty in DIFFICULTIES:GLib.idle_add(self.record_result)

        def record_result(self):
            if self.difficulty not in DIFFICULTIES or not self.get_visible():return False
            if self.elapsed>=self.times[self.difficulty]['seconds']:return False
            from win95lx.apps.dialogs import name_dialog
            name=name_dialog(self,'Minesweeper','Anonymous')
            if name is None:return False
            old=self.times;self.times={key:dict(value)for key,value in old.items()}
            self.times[self.difficulty]={'seconds':self.elapsed,'name':' '.join(name.split())[:32]or'Anonymous'}
            if not self.persist():self.times=old
            return False

        def event_cell(self, event):
            x = event.x - self.image_left()
            if x < MARGIN or event.y < BOARD_Y:
                return None
            cell = int((x - MARGIN) // CELL), int((event.y - BOARD_Y) // CELL)
            return cell if cell in self.field.cells else None

        def on_face(self, event):
            left = self.image_left() + self.face_x()
            return left <= event.x < left + 24 and 16 <= event.y < 40

        def press_button(self, _, event):
            if event.type != Gdk.EventType.BUTTON_PRESS:
                return False
            cell = self.event_cell(event)
            self.keyboard = False
            if cell is not None and event.button in (1, 3) and self.pressed == (cell, 1 if event.button == 3 else 3):
                self.pressed = (cell, 2)
            elif cell is not None or self.on_face(event):
                self.pressed = cell, event.button
            else:
                self.pressed = None
            self.render_board()
            return True

        def release_button(self, _, event):
            cell = self.event_cell(event)
            pressed = self.pressed
            self.pressed = None
            if pressed == (None, 1) and event.button == 1 and self.on_face(event):
                self.new_game()
                return True
            elif cell is not None and pressed and cell == pressed[0]:
                self.play_move(cell, {1: 'reveal', 2: 'chord', 3: 'mark'}.get(pressed[1]))
            self.render_board()
            return True

        def press_key(self, _, event):
            # Gtk.Window receives keys before its focused child.  Once the
            # menu owns navigation, do not turn its arrows/Enter into board
            # moves, or consume Alt mnemonics as the F marking shortcut.
            if (self.menu.get_selected_item() is not None or
                    event.state & (Gdk.ModifierType.MOD1_MASK |
                                   Gdk.ModifierType.CONTROL_MASK)):
                return False
            key = Gdk.keyval_name(event.keyval)
            if key == 'F2':
                self.new_game()
                return True
            directions = {'Left': (-1, 0), 'Right': (1, 0), 'Up': (0, -1), 'Down': (0, 1)}
            actions = {'space': 'reveal', 'f': 'mark', 'F': 'mark', 'Return': 'chord', 'KP_Enter': 'chord'}
            if key in directions:
                x, y = self.selected
                dx, dy = directions[key]
                cell = x + dx, y + dy
                if cell in self.field.cells:
                    self.selected = cell
            elif key in actions:
                self.play_move(self.selected, actions[key])
            else:
                return False
            self.keyboard = True
            self.render_board()
            return True

        def face_x(self):
            return (self.field.width*CELL+24-24)//2

        def image_left(self):
            return 0

        def render_board(self):
            surface=render_field(self.field,self.sprites,self.elapsed,self.pressed,self.keyboard,self.selected,self.color)
            self.last_surface=surface;self.image.set_from_surface(surface)

    return MinesweeperWindow()


def main():
    window = build_window()
    from gi.repository import Gtk
    window.connect('destroy', Gtk.main_quit)
    window.show_all()
    Gtk.main()


if __name__ == '__main__':
    main()
