"""Shared-control Start menu shortcut workflows.

The page inventory/text comes from authorized APPWIZ.CPL dialogs200–203/400.
Native full-window visual acceptance is still required before release.
"""
from pathlib import Path
import shlex
import cairo
from gi.repository import Gdk, Gtk
from win95lx.apps.property_sheet import PropertySheet
from win95lx.shell.widgets import Painter,FACE,BLACK,LIGHT,NAVY,SHADOW
from win95lx.shell.command_button import draw_command_button,parse_label,resolve_default
from win95lx.shell.icon_labels import wrap_label
from win95lx.shell.text_entry import TextEntry
from win95lx.shell.scrollbar import VerticalScrollbar
from win95lx.shell.start_customization import command_arguments,validate_command_target,ShortcutTargetError

class StartMenuWizard(PropertySheet):
    size=(442,323);title='Create Shortcut';tabs=('command','folder','name');buttons=()
    def __init__(self,shell,owner=None,removing=False):
        self.size=(324,350)if removing else(442,323)
        self.owner=owner;self.removing=removing;self.store=shell.shortcut_folders
        self.command=TextEntry();self.name=TextEntry();self.folder=0;self.selected=0 if removing else None;self.offsets={};self.scroll=0;self.rows=[];self.tree_page=10;self.tree_bar=None;self.tree_scroll_drag=None;self.editing_folder=None;self.folder_name=TextEntry()
        super().__init__(shell)
        self.tree_icons={key:cairo.ImageSurface.create_from_png(str(self.assets/f'start-customization-icon-{key}.png'))for key in ('desktop','start-root','programs','folder','remove-folder')}
        self.expanded={'start-root',0}
        self.set_destroy_with_parent(True);self.set_skip_taskbar_hint(True);self.set_transient_for(owner or shell);self.set_modal(True)
        self.focus_action=('list',)if removing else('entry','command')
        self.area.connect('scroll-event',self.scroll_event)
    def load_frames(self):return [cairo.ImageSurface.create_from_png(str(self.assets/f'start-customization-{state}.png'))for state in (('remove',)if self.removing else('command','folder','name'))]
    def paragraph(self,p,text,x,y,width):
        for line in wrap_label(text,p.font,width,25):p.text(line,x,y);y+=13
    def draw(self,area,cr):
        self.hits=[];self.disabled=[];self.button_specs=[];self.command_mnemonics={};self.command_actions=set();p=Painter(cr,self.shell.font)
        w,h=self.size;p.image(self.frames[0 if self.removing else self.tab],0,0)
        title='Remove Shortcuts/Folders'if self.removing else ('Create Shortcut','Select Program Folder','Select a Title for the Program')[self.tab]
        self.set_title(title);self.hit((3,3,w-40,18),('caption',))
        if not self.caption_active:p.fill(3,3,w-6,18,SHADOW);p.text(title,5,5,LIGHT,bold=True)
        if self.removing:self.hit((w-20,4,16,14),('cancel',));self.hit((w-38,4,16,14),('help',))
        if self.removing:
            p.fill(145,305,164,29,FACE)
            self.rows=self.remove_tree_rows()
            self.tree(p,(18,74,288,224),self.rows,self.selected)
            self.button(p,'&Remove',(150,308,75,23),('remove',),self.selected not in (None,'start-root',0))
            self.button(p,'Close',(231,308,75,23),('cancel',))
        else:
            p.fill(192,285,239,28,FACE)
            if self.tab==0:
                
                self.entry(p,(153,95,276,23),self.command,('entry','command'))
                self.button(p,'B&rowse...',(153,124,75,23),('browse',))
            elif self.tab==1:
                
                self.rows=[('desktop','Desktop',0),('start-root','Start Menu',0)]+[(key,label,depth+1)for key,label,depth in self.store.folders()];self.tree(p,(153,53,276,176),self.rows,self.folder)
                self.button(p,'New &Folder...',(153,238,90,23),('new-folder',))
            else:
                
                self.entry(p,(153,55,276,23),self.name,('entry','name'))
            self.button(p,'< &Back',(194,287,75,23),('back',),self.tab>0)
            self.button(p,'&Finish'if self.tab==2 else'&Next >',(269,287,75,23),('finish',)if self.tab==2 else('next',))
            self.button(p,'Cancel',(354,287,75,23),('cancel',))
        
        enabled={action:active for _,_,action,active in self.button_specs}
        default=resolve_default(('remove',)if self.removing else('finish',)if self.tab==2 else('next',),self.focus_action,enabled)
        for label,rect,action,active in self.button_specs:
            draw_command_button(p,label,rect,enabled=active,default=action==default,focused=self.caption_active and self.focus_action==action,pressed=self.pressed==action and self.press_inside)
            text,index=parse_label(label)
            if active and index is not None:self.command_mnemonics[text[index].casefold()]=action
        return False
    def remove_tree_rows(self):
        self.remove_targets={};self.folder_nodes={'start-root',0};rows=[('start-root','Start Menu',0)]
        if'start-root'not in self.expanded:return rows
        rows.append((0,'Programs',1))
        def visit(folder,depth):
            for label,icon,action in self.store.entries(folder):
                if action[0]=='submenu':
                    ident=action[1];self.folder_nodes.add(ident);self.remove_targets[ident]='builtin-folder:'+ident if ident in ('accessories','games')else ident
                    rows.append((ident,label,depth))
                    if ident in self.expanded:visit(ident,depth+1)
                elif action[0]=='accessory':
                    ident='builtin:'+action[1];self.remove_targets[ident]=ident;rows.append((ident,label,depth))
                elif action[0]=='start-command':
                    ident=next((key for key,row in self.store.document['shortcuts'].items()if row['folder']==folder and row['name']==label),None)
                    if ident:self.remove_targets[ident]=ident;rows.append((ident,label,depth))
        if 0 in self.expanded:visit(0,2)
        return rows
    def tree(self,p,rect,rows,selected):
        x,y,w,h=rect;p.bevel(x,y,w,h,True);p.fill(x+1,y+1,w-3,1,BLACK);p.fill(x+1,y+1,1,h-3,BLACK);p.fill(x+2,y+2,w-4,h-4,LIGHT)
        count=max(1,(h-4)//16);self.scroll=max(0,min(self.scroll,max(0,len(rows)-count)))
        self.tree_page=count;self.tree_bar=None;self.hit(rect,('list',));p.cr.save();p.cr.rectangle(x+2,y+2,w-4-(16 if len(rows)>count else 0),h-4);p.cr.clip()
        for i,(ident,label,depth)in enumerate(rows[self.scroll:self.scroll+count]):
            yy=y+2+i*16;xx=x+2+depth*20;chosen=selected==ident
            key=ident if ident in ('desktop','start-root')else'programs'if ident==0 else'folder'
            image=self.tree_icons[key]
            if self.removing and isinstance(ident,str)and ident.startswith('builtin:'):
                from win95lx.shell.shortcut_folders import SHORTCUTS
                image=self.shell.small_images.get(SHORTCUTS[ident[8:]][1][1],image)
            elif ident in self.store.document['shortcuts']:image=self.shell.small_images.get(self.store.document['shortcuts'][ident].get('icon',2),image)
            if self.removing and ident in ('accessories','games'):image=self.tree_icons['remove-folder']
            p.image(image,xx-2 if image is self.tree_icons['remove-folder']else xx-1 if image in self.tree_icons.values()else xx,yy)
            if self.removing and depth:
                bx=xx-(1 if depth>=2 else 0)
                for dx in range(bx-12,xx-1,2):p.fill(dx,yy+8,1,1,SHADOW)
                previous=rows[self.scroll+i-1][2]if self.scroll+i else -1
                previous_id=rows[self.scroll+i-1][0]if self.scroll+i else None
                for dy in range(yy if previous<depth else yy-8,yy+8,2):
                    if previous==depth and previous_id in self.folder_nodes and dy<=yy-4:continue
                    p.fill(bx-12,dy,1,1,SHADOW)
                if ident in self.folder_nodes:
                    p.fill(bx-16,yy+4,9,9,LIGHT);p.fill(bx-16,yy+4,9,1,SHADOW);p.fill(bx-16,yy+12,9,1,SHADOW);p.fill(bx-16,yy+4,1,9,SHADOW);p.fill(bx-8,yy+4,1,9,SHADOW);p.fill(bx-14,yy+8,5,1,BLACK)
                    if ident not in self.expanded:p.fill(bx-12,yy+6,1,5,BLACK)
                    self.hit((xx-18,yy,12,16),('expand',ident))
            unavailable=not self.removing and ident in ('desktop','start-root')
            if chosen:
                p.fill(xx+18,yy,p.font.width(label)+4,16,BLACK);p.fill(xx+19,yy+1,p.font.width(label)+2,14,NAVY)
            if ident==self.editing_folder:
                ex=xx+18;ew=min(w-(ex-x)-3,max(104,p.font.width(self.folder_name.text)+8));p.fill(ex,yy,ew,16,BLACK);p.fill(ex+1,yy+1,ew-2,14,LIGHT)
                left,right=self.folder_name.selection
                if left!=right:p.fill(ex+2+p.font.width(self.folder_name.text[:left]),yy+1,p.font.width(self.folder_name.text[left:right]),13,NAVY)
                p.text(self.folder_name.text,ex+2,yy+1)
                if left!=right:
                    p.cr.save();p.cr.rectangle(ex+2+p.font.width(self.folder_name.text[:left]),yy+1,p.font.width(self.folder_name.text[left:right]),13);p.cr.clip();p.text(self.folder_name.text,ex+2,yy+1,LIGHT);p.cr.restore()
            else:p.text(label,xx+(20 if chosen else 21 if self.removing and ident=='start-root'else 19),yy+1,SHADOW if unavailable else LIGHT if chosen else BLACK)
            if unavailable:self.disabled.append(((x+2,yy,w-4,16),'Desktop and Start Menu root destinations are not implemented yet. Select Programs or a folder below it.'))
            else:self.hit((xx if self.removing else x+2,yy,w-4-(xx-x if self.removing else 0),16),('select',ident))
        p.cr.restore()
        maximum=max(0,len(rows)-count)
        if maximum:
            bar=VerticalScrollbar.for_page(h-4,maximum,count);self.tree_bar=(bar,x+w-18,y+2);bar.draw(p,x+w-18,y+2,self.scroll,track='window')
            self.hit((x+w-18,y+2,16,h-4),('tree-scroll',))
    def entry(self,p,rect,entry,action):
        x,y,w,h=rect;p.bevel(x,y,w,h,True);p.fill(x+1,y+1,w-3,1,BLACK);p.fill(x+1,y+1,1,h-3,BLACK);p.fill(x+2,y+2,w-4,h-4,LIGHT);self.hit(rect,action)
        cursor=p.font.width(entry.text[:entry.cursor]);offset=self.offsets.get(action[1],0)
        if cursor-offset>w-9:offset=cursor-w+9
        if cursor<offset:offset=cursor
        self.offsets[action[1]]=max(0,offset);left,right=entry.selection
        p.cr.save();p.cr.rectangle(x+3,y+3,w-6,h-6);p.cr.clip();p.text(entry.text,x+4-offset,y+4)
        if self.focus_action==action:
            if left!=right:
                sx=x+4-offset+p.font.width(entry.text[:left]);sw=p.font.width(entry.text[left:right]);p.fill(sx,y+4,sw,13,NAVY)
                p.cr.save();p.cr.rectangle(sx,y+4,sw,13);p.cr.clip();p.text(entry.text,x+4-offset,y+4,LIGHT);p.cr.restore()
            else:p.fill(x+6-offset+cursor,y+3,1,13,BLACK)
        p.cr.restore()
    def help(self):
        from win95lx.apps.dialogs import message_box
        message_box(self,self.get_title(),'Add creates a shortcut; it does not install a program. Remove deletes the Start menu entry, not the program. New Folder creates a folder immediately. Cancel leaves existing entries unchanged.\n\nDesktop and Start Menu root destinations are not implemented yet. Select Programs or a folder below it.',Gtk.MessageType.INFO)
    def entry_click(self,action,event):
        entry=self.command if action[1]=='command'else self.name
        rect=next(rect for rect,value in self.hits if value==action)
        px=event.x-rect[0]-6+self.offsets.get(action[1],0)
        entry.cursor=min(range(len(entry.text)+1),key=lambda n:abs(self.shell.font.width(entry.text[:n])-px));entry.anchor=entry.cursor
    def focus_order(self):return list(dict.fromkeys(action for rect,action in self.hits if action[0]not in ('caption','select','tree-scroll','expand')))
    def action(self,action):
        from win95lx.apps.dialogs import choose_file,name_dialog,message_box,YES_NO
        from win95lx.shell.run_dialog import resolve_command
        kind=action[0]
        try:
            if self.editing_folder and kind not in ('cancel','new-folder','folder-edit'):
                self.store.rename_folder(self.editing_folder,self.folder_name.text);self.editing_folder=None
            if kind=='entry':self.focus_action=action
            elif kind=='list':self.focus_action=action
            elif kind=='expand':
                self.expanded.symmetric_difference_update({action[1]});self.focus_action=('list',)
            elif kind=='select':
                if self.removing:self.selected=action[1]
                else:self.folder=action[1]
                self.focus_action=('list',)
            elif kind=='browse':
                path=choose_file(self,Path.home(),(('All Files (*.*)',('*',)),))
                if path:self.command.text=shlex.quote(str(path));self.command.select_all();self.focus_action=('entry','command')
            elif kind=='next':
                argv=validate_command_target(self.command.text,resolve_command)
                if not self.name.text:
                    from win95lx.shell.shortcut_folders import SHORTCUTS
                    alias=Path(argv[0]).name.casefold().removesuffix('.exe');self.name.text=SHORTCUTS[alias][1][0]if alias in SHORTCUTS else Path(argv[0]).stem
                self.tab=min(2,self.tab+1);self.focus_action=('list',)if self.tab==1 else('entry','name');self.name.select_all();self.scroll=0
            elif kind=='back':self.tab=max(0,self.tab-1);self.focus_action=('entry','command')if not self.tab else('list',);self.scroll=0
            elif kind=='new-folder':
                self.folder=self.store.new_folder(self.folder);self.editing_folder=self.folder;self.folder_name.text=self.store.folder_title(self.folder);self.folder_name.select_all();self.focus_action=('folder-edit',);self.scroll=max(0,len(self.store.folders())-self.tree_page+2);self.shell.area.queue_draw()
            elif kind=='finish':
                validate_command_target(self.command.text,resolve_command)
                self.store.add(self.command.text,self.name.text,self.folder);self.shell.area.queue_draw();self.destroy();return
            elif kind=='remove' and self.selected not in (None,'start-root',0):
                if message_box(self,'Remove Shortcuts/Folders','Are you sure you want to remove this item from the Start menu?',Gtk.MessageType.QUESTION,YES_NO,Gtk.ResponseType.NO)==Gtk.ResponseType.YES:
                    self.store.remove(self.remove_targets.get(self.selected,self.selected));self.selected=None;self.shell.area.queue_draw()
            elif kind in ('cancel','ok'):self.destroy();return
            else:super().action(action);return
        except ShortcutTargetError as error:message_box(self,'Create Shortcut',str(error),Gtk.MessageType.WARNING)
        except (OSError,ValueError)as error:self.error(error)
        self.area.queue_draw()
    def press(self,area,event):
        if event.button==1 and self.tree_bar:
            bar,x,y=self.tree_bar
            if self.contains((x,y,16,bar.height),event.x,event.y):
                py=event.y-y;top=bar.thumb_top(self.scroll)
                if py<16:self.scroll=max(0,self.scroll-1)
                elif py>=bar.height-16:self.scroll=min(bar.maximum,self.scroll+1)
                elif top<=py<top+bar.thumb:self.tree_scroll_drag=py-top
                else:self.scroll=max(0,min(bar.maximum,self.scroll+(-self.tree_page if py<top else self.tree_page)))
                self.area.queue_draw();return True
        return super().press(area,event)
    def motion(self,area,event):
        if self.tree_scroll_drag is not None and self.tree_bar:
            bar,x,y=self.tree_bar;self.scroll=bar.value_at(event.y-y-self.tree_scroll_drag);self.area.queue_draw();return True
        return super().motion(area,event)
    def release(self,area,event):
        if self.tree_scroll_drag is not None:self.tree_scroll_drag=None;self.area.queue_draw();return True
        return super().release(area,event)
    def scroll_event(self,area,event):
        if self.removing or self.tab==1:
            if event.direction in (Gdk.ScrollDirection.UP,Gdk.ScrollDirection.DOWN):
                self.scroll=max(0,self.scroll+(-3 if event.direction==Gdk.ScrollDirection.UP else 3));self.area.queue_draw();return True
        return False
    def key(self,window,event):
        name=Gdk.keyval_name(event.keyval);ctrl=bool(event.state&Gdk.ModifierType.CONTROL_MASK);shift=bool(event.state&Gdk.ModifierType.SHIFT_MASK);alt=bool(event.state&Gdk.ModifierType.MOD1_MASK)
        if self.removing and self.focus_action==('list',)and name in ('Left','Right'):
            if self.selected in self.folder_nodes:
                if name=='Right':self.expanded.add(self.selected)
                else:self.expanded.discard(self.selected)
                self.area.queue_draw()
            return True
        if self.editing_folder and not alt:
            if name in ('Return','KP_Enter'):self.action(('next',));return True
            if name=='Escape':self.action(('cancel',));return True
            if self.folder_name.key(name,event.string or'',ctrl,shift):self.area.queue_draw();return True
        if ctrl and name in ('Tab','ISO_Left_Tab'):return True # Wizard pages require Next validation.
        if self.focus_action and self.focus_action[0]=='entry'and not alt:
            entry=self.command if self.focus_action[1]=='command'else self.name
            if ctrl and name.casefold()in ('c','x','v'):
                clipboard=Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD);left,right=entry.selection
                if name.casefold()in ('c','x')and left!=right:
                    clipboard.set_text(entry.text[left:right],-1)
                    if name.casefold()=='x':entry.replace('')
                elif name.casefold()=='v':
                    text=clipboard.wait_for_text()
                    if text:entry.replace(text.replace('\r','').replace('\n',' '))
                self.area.queue_draw();return True
            if entry.key(name,event.string or'',ctrl,shift):self.area.queue_draw();return True
        if self.focus_action==('list',)and name in ('Up','Down','Home','End','Page_Up','Page_Down')and self.rows:
            selected=self.selected if self.removing else self.folder;ids=[row[0]for row in self.rows if self.removing or row[0]not in ('desktop','start-root')];index=ids.index(selected)if selected in ids else 0
            index=0 if name=='Home'else len(ids)-1 if name=='End'else max(0,min(len(ids)-1,index+(-8 if name=='Page_Up'else 8 if name=='Page_Down'else-1 if name=='Up'else 1)))
            self.action(('select',ids[index]))
            if index<self.scroll:self.scroll=index
            elif index>=self.scroll+self.tree_page:self.scroll=index-self.tree_page+1
            return True
        if name in ('Return','KP_Enter'):
            self.action(self.focus_action if self.focus_action in self.command_actions else('remove',)if self.removing else('finish',)if self.tab==2 else('next',));return True
        return super().key(window,event)


def show_start_customization(shell,owner=None,removing=False):
    window=StartMenuWizard(shell,owner,removing);window.show_all();window.present();return window
