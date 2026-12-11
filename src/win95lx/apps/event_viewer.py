"""Windows 2000-inspired event console; native pixel acceptance is pending."""
from datetime import datetime
from pathlib import Path
from threading import Thread
from gi.repository import Gtk,Gdk,GLib,GdkPixbuf
from win95lx.logging.events import read_events,DEFAULT_PATH,ReadResult
from win95lx.logging.model import EventIndex
from win95lx.logging.service import LogClient
from win95lx.logging.sources import SOURCES
from win95lx.shell.accessories import SCROLLBAR_STYLE,MENU_STYLE,style_menus,style_scrollbars

STYLE=b'''
.win95-event {background:#c0c0c0;color:black;font:11px "MS Sans Serif",sans-serif;}
.win95-event entry,.win95-event treeview {background:white;color:black; border-radius:0;box-shadow:none;}
.win95-event entry {min-height:18px;padding:0 3px;border:1px solid #808080;}
.win95-event button {background:#c0c0c0;color:black;border-radius:0;box-shadow:none;min-height:20px;padding:0 7px;border:1px solid;border-color:white black black white;}
.win95-event combobox button {min-height:18px;min-width:0;padding:0 4px;border-radius:0;background-image:none;}
.win95-event combobox box {min-height:0;padding:0;}
.win95-event combobox arrow {min-width:12px;min-height:12px;}
.win95-event notebook,.win95-event notebook header {background:#c0c0c0;border:0;border-radius:0;}
.win95-event notebook tab {background:#c0c0c0;border:1px solid;border-color:white black black white;border-radius:0;padding:2px 6px;}
.win95-event treeview:selected {background:#000080;color:white;}
.win95-event treeview header button {background:#c0c0c0;padding:2px 4px;}
.win95-event scrollbar,.win95-event scrollbar contents,.win95-event scrollbar trough {background-image:none;background-color:#c0c0c0;}
''' + SCROLLBAR_STYLE

class EventViewer(Gtk.Window):
 def __init__(self,shell,path=DEFAULT_PATH):
  super().__init__(title='Event Viewer');self.shell=shell;self.assets=self.dialog_assets=shell.assets;self.path=Path(path);self.alive=True;self.reading=False;self.generation=0;self.index=EventIndex.build(());self.channel=None;self.source='own';self.catalogue_loaded=False;self.timer=None
  icon=shell.assets/'cpl-system-32.png'
  if icon.is_file():self.set_icon(GdkPixbuf.Pixbuf.new_from_file(str(icon)))
  if 'cpl-system'in shell.small_images:shell.small_images['eventvwr']=shell.small_images['cpl-system']
  self.set_transient_for(shell);self.set_decorated(False);self.set_default_size(740,440);self.set_position(Gtk.WindowPosition.CENTER_ON_PARENT);self.get_style_context().add_class('win95-event')
  provider=Gtk.CssProvider();provider.load_from_data(STYLE+MENU_STYLE);self.get_style_context().add_provider(provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
  # Apply scoped rules to descendants without installing a screen-wide provider.
  box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=0);self.add(box)
  bar=Gtk.MenuBar();menus=[]
  for label,items in [('_File',[('Event _Properties',self.properties),('_Close',self.destroy)]),('_View',[('_Refresh',self.refresh),('_Find',lambda:self.query.grab_focus())]),('_Help',[('_About Event Viewer',self.about)])]:
   item=Gtk.MenuItem.new_with_mnemonic(label);menu=Gtk.Menu()
   for name,callback in items:
    child=Gtk.MenuItem.new_with_mnemonic(name);child.connect('activate',lambda _,fn=callback:fn());menu.append(child)
   item.set_submenu(menu);bar.append(item);menus.append(menu)
  box.pack_start(bar,False,False,0)
  toolbar=Gtk.Box(spacing=5,margin=4);toolbar.pack_start(Gtk.Label(label='Find:'),False,False,0);self.query=Gtk.Entry();self.query.set_max_length(512);self.query.set_tooltip_text('Search descriptions and structured event fields.');self.query.connect('changed',lambda *_:self.schedule_filter());toolbar.pack_start(self.query,True,True,0)
  self.severity=Gtk.ComboBoxText()
  for label in ('All events','Warnings and errors','Errors only'):self.severity.append_text(label)
  self.severity.set_active(0);self.severity.set_tooltip_text('Filter the loaded records by severity.');self.severity.connect('changed',lambda *_:self.schedule_filter());toolbar.pack_start(self.severity,False,False,0)
  refresh=Gtk.Button.new_with_mnemonic('_Refresh');refresh.connect('clicked',lambda *_:self.refresh());toolbar.pack_start(refresh,False,False,0);box.pack_start(toolbar,False,False,0)
  panes=Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL);panes.set_position(150);box.pack_start(panes,True,True,0)
  self.channels=Gtk.TreeStore(str,str,bool,str);root=self.channels.append(None,['Event Viewer (Local)','own:',True,''])
  self.channels.append(root,['Application','own:Application',True,'']);self.channels.append(root,['System','own:System',True,''])
  tree=Gtk.TreeView(model=self.channels);tree.set_headers_visible(False);tree.get_selection().set_select_function(self.can_select,None);source_cell=Gtk.CellRendererText();source_column=Gtk.TreeViewColumn('Logs',source_cell,text=0,sensitive=2);tree.append_column(source_column);source_column.set_cell_data_func(source_cell,self.source_style);tree.set_tooltip_column(3);self.tree=tree;tree.expand_all();tree.get_selection().connect('changed',self.channel_changed);left=Gtk.ScrolledWindow();left.set_policy(Gtk.PolicyType.AUTOMATIC,Gtk.PolicyType.AUTOMATIC);left.add(tree);panes.pack1(left,False,False)
  self.store=Gtk.ListStore(str,str,str,str,str,str,int);self.table=Gtk.TreeView(model=self.store);self.table.set_rules_hint(False)
  for n,(label,width)in enumerate([('Type',90),('Date',85),('Time',75),('Source',150),('Event',90),('Description',300)]):
   column=Gtk.TreeViewColumn(label,Gtk.CellRendererText(),text=n);column.set_resizable(True);column.set_min_width(45);column.set_fixed_width(width);column.set_sizing(Gtk.TreeViewColumnSizing.FIXED);column.set_sort_column_id(n);self.table.append_column(column);self.store.set_sort_func(n,self.sort_rows,n)
  self.table.connect('row-activated',lambda *_:self.properties());right=Gtk.ScrolledWindow();right.set_policy(Gtk.PolicyType.AUTOMATIC,Gtk.PolicyType.AUTOMATIC);right.add(self.table);panes.pack2(right,True,False)
  self.status=Gtk.Label(label='Reading events...',xalign=0,margin=3);box.pack_start(self.status,False,False,0)
  def style(widget):
   widget.get_style_context().add_class('win95-event');widget.get_style_context().add_provider(provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
   if isinstance(widget,Gtk.Container):
    for child in widget.get_children():style(child)
  self.style_widget=style;style_menus(bar);style(box)
  for menu in menus:style(menu)
  for column in self.table.get_columns():
   button=column.get_button()
   if button:style(button)
  for scroller in (left,right):
   style_scrollbars(scroller)
   for bar in (scroller.get_hscrollbar(),scroller.get_vscrollbar()):style(bar)
  self.connect('destroy',self.closed);self.connect('key-press-event',self.key);self.connect('map-event',lambda *_:self.get_window().focus(Gdk.CURRENT_TIME));self.refresh()
 def closed(self,*_):
  self.alive=False;self.generation+=1
  if self.timer:GLib.source_remove(self.timer);self.timer=None
 def key(self,window,event):
  if event.keyval==Gdk.KEY_F5:self.refresh();return True
  if event.keyval in (Gdk.KEY_Return,Gdk.KEY_KP_Enter) and self.table.has_focus():self.properties();return True
  if event.keyval==Gdk.KEY_Escape and self.query.has_focus():self.query.set_text('');return True
  if event.state&Gdk.ModifierType.CONTROL_MASK and event.keyval in (Gdk.KEY_f,Gdk.KEY_F):self.query.grab_focus();return True
  if event.state&Gdk.ModifierType.MOD1_MASK and event.keyval==Gdk.KEY_F4:self.destroy();return True
  return False
 def source_style(self,column,cell,model,it,data=None):
  if not model[it][2]:cell.set_property('foreground','#808080')
  else:cell.set_property('foreground-set',False)
 def sort_rows(self,model,a,b,column):
  if column in (1,2):
   left=self.index.events[model[a][6]]['time'];right=self.index.events[model[b][6]]['time']
  elif column==4:
   def key(value):return (0,int(value))if value.isdigit()else(1,value.casefold())
   left=key(model[a][4]);right=key(model[b][4])
  else:left=(model[a][column]or'').casefold();right=(model[b][column]or'').casefold()
  return (left>right)-(left<right)
 def can_select(self,selection,model,path,selected,data=None):
  if not model[path][2]:self.status.set_text(model[path][3]);return False
  return True
 def channel_changed(self,selection):
  model,it=selection.get_selected()
  if it is None:return
  if not model[it][2]:self.status.set_text(model[it][3]);return
  key=model[it][1];source,channel=('own',key[4:]or None)if key.startswith('own:')else(key,None)
  changed=source!=self.source;self.source=source;self.channel=channel
  if changed:self.generation+=1;self.store.clear();self.refresh()
  else:self.schedule_filter()
 def refresh(self):
  if self.reading or not self.alive:return
  self.reading=True;self.status.set_text('Reading events...');source=self.source
  def worker():
   client=LogClient();capabilities=None
   try:capabilities=client.catalogue()
   except OSError:capabilities=[]
   try:
    result=read_events(self.path)if source=='own'else client.read(source);index=EventIndex.build(result.events)
   except Exception:
    # A failed adapter must release the refresh latch and leave a retryable UI.
    result=ReadResult((),error='The selected event source could not be read. Refresh to try again.');index=EventIndex.build(())
   def done():
    if not self.alive:return False
    self.reading=False
    if capabilities is not None:self.populate_sources(capabilities);self.catalogue_loaded=True
    if source!=self.source:self.refresh();return False
    self.index=index;self.read_result=result;self.apply_filter();return False
   GLib.idle_add(done)
  Thread(target=worker,daemon=True).start()
 def populate_sources(self,capabilities):
  if getattr(self,'last_capabilities',None)==capabilities:return
  self.last_capabilities=capabilities
  selected_key='own:'+(self.channel or'')if self.source=='own'else self.source
  known={c['id']:c for c in capabilities};self.channels.clear();root=self.channels.append(None,['Event Viewer (Local)','own:',True,''])
  app=self.channels.append(root,['Application','own:Application',True,'']);system=self.channels.append(root,['System','own:System',True,'']);security=self.channels.append(root,['Security','auth',bool(known.get('auth',{}).get('available')),'Authentication logging requires the system log reader.'])
  for item in SOURCES:
   if item.id=='auth':continue
   cap=known.get(item.id,{'available':False,'reason':'The system log reader service is not configured.'})
   parent=security if item.channel=='Security'else app if item.id in ('apt','dpkg')else system
   self.channels.append(parent,[item.label,item.id,cap['available'],cap['reason']])
  self.tree.expand_all()
  def select_current(model,path,it,data):
   if model[it][1]==selected_key:self.tree.get_selection().select_path(path);return True
   return False
  self.channels.foreach(select_current,None)
 def schedule_filter(self):
  if self.timer:GLib.source_remove(self.timer)
  self.timer=GLib.timeout_add(100,self.apply_filter)
 def apply_filter(self):
  self.timer=None
  if not self.alive:return False
  self.generation+=1;generation=self.generation;indices=self.index.find(self.query.get_text(),self.channel,minimum=(0,2,4)[self.severity.get_active()]);self.store.clear();position=0
  def batch():
   nonlocal position
   if not self.alive or generation!=self.generation:return False
   for i in indices[position:position+100]:
    e=self.index.events[i];when=datetime.fromtimestamp(e['time']/1000).astimezone();kind='Error'if e['severity_id']>=4 else'Warning'if e['severity_id']>=2 else'Information';meta=e['metadata'];self.store.append((kind,when.strftime('%m/%d/%Y')if e['time']else'Unknown',when.strftime('%H:%M:%S')if e['time']else'',meta['log_provider'],meta['event_code'],e['message'].replace('\n',' '),i))
   position+=100
   if position<len(indices):return True
   r=getattr(self,'read_result',None);extra=f'; {r.malformed} malformed records skipped'if r and r.malformed else'';extra+='; retained records limited'if r and r.truncated else'';self.status.set_text(r.error if r and r.error else f'{len(indices)} event(s)'+extra);return False
  GLib.idle_add(batch);return False
 def properties(self):
  import json
  from win95lx.shell.widgets import Painter,FACE,LIGHT,NAVY
  model,it=self.table.get_selection().get_selected()
  if it is None:return
  e=self.index.events[model[it][6]];meta=e['metadata'];dialog=Gtk.Dialog(title='Event Properties',transient_for=self,modal=True);dialog.set_destroy_with_parent(True);dialog.set_decorated(False);dialog.set_default_size(440,380);dialog.set_position(Gtk.WindowPosition.CENTER_ON_PARENT)
  content=dialog.get_content_area();content.set_border_width(3);caption=Gtk.DrawingArea();caption.set_size_request(-1,20);caption.add_events(Gdk.EventMask.BUTTON_PRESS_MASK|Gdk.EventMask.BUTTON_RELEASE_MASK|Gdk.EventMask.BUTTON_MOTION_MASK);drag=[None]
  def draw(area,cr):
   width=area.get_allocated_width();p=Painter(cr,self.shell.font);p.fill(0,0,width,20,FACE);p.fill(0,0,width,18,NAVY);p.text('Event Properties',4,2,LIGHT,bold=True);p.caption_button('close',width-18,2);return False
  def press(area,event):
   if event.button!=1:return False
   if event.x>=area.get_allocated_width()-20:dialog.response(Gtk.ResponseType.CLOSE)
   else:
    x,y=dialog.get_position();drag[0]=(event.x_root-x,event.y_root-y)
   return True
  def motion(area,event):
   if drag[0]:dialog.move(max(0,int(event.x_root-drag[0][0])),max(0,int(event.y_root-drag[0][1])))
   return True
  caption.connect('draw',draw);caption.connect('button-press-event',press);caption.connect('motion-notify-event',motion);caption.connect('button-release-event',lambda *_:drag.__setitem__(0,None));content.pack_start(caption,False,False,0)
  when=datetime.fromtimestamp(e['time']/1000).astimezone().isoformat(sep=' ',timespec='seconds')if e['time']else'Unknown'
  summary=Gtk.Label(label=f"Date: {when}\nSource: {meta['log_provider']}\nEvent: {meta['event_code']}    Log: {meta['log_name']}",xalign=0,margin=6);summary.set_line_wrap(True);content.pack_start(summary,False,False,0)
  notebook=Gtk.Notebook();content.pack_start(notebook,True,True,3)
  for name,value in [('Description',e['message']),('Data',json.dumps(e,indent=2,ensure_ascii=False))]:
   view=Gtk.TextView();view.connect('populate-popup',lambda _,menu:(style_menus(menu),self.style_widget(menu)));view.set_editable(False);view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR);view.get_buffer().set_text(value);scroller=Gtk.ScrolledWindow();scroller.set_policy(Gtk.PolicyType.AUTOMATIC,Gtk.PolicyType.AUTOMATIC);scroller.add(view);notebook.append_page(scroller,Gtk.Label(label=name));style_scrollbars(scroller)
   for bar in (scroller.get_hscrollbar(),scroller.get_vscrollbar()):self.style_widget(bar)
  button=dialog.add_button('Close',Gtk.ResponseType.CLOSE);button.set_size_request(75,23);dialog.set_default_response(Gtk.ResponseType.CLOSE);self.style_widget(dialog);dialog.connect('key-press-event',lambda _,event:dialog.response(Gtk.ResponseType.CLOSE)or True if event.keyval==Gdk.KEY_Escape else False);dialog.show_all()
  try:dialog.run()
  finally:dialog.destroy()
 def about(self):
  from win95lx.apps.dialogs import message_box
  message_box(self,'Event Viewer','Win95LX Event Viewer\nWindows 2000-inspired diagnostics.\nOCSF 1.3 event records.',Gtk.MessageType.INFO)
