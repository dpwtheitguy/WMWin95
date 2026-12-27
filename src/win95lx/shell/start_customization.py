"""Start-menu customization without deleting application binaries.

Built-in placement stays in ShortcutFolders' existing file. Added shortcuts,
folders and hidden built-ins are a separate atomic user document. Commands are
stored as validated strings and parsed into argument vectors at launch; they
are never interpreted by a shell.
"""
import json, shlex, uuid, os, shutil
from pathlib import Path
from win95lx.shell.shortcut_folders import ShortcutFolders, SHORTCUTS, FOLDER_TITLES
from win95lx.shell.desktop_icons import write_positions


def command_arguments(command):
    if not isinstance(command,str) or not command.strip() or any(c in command for c in '\0\r\n'):
        raise ValueError('Type the location and name of a program.')
    try: argv=shlex.split(command)
    except ValueError as error:raise ValueError('The command line contains an unmatched quotation mark.') from error
    if not argv or not argv[0]:raise ValueError('Type the location and name of a program.')
    return tuple(argv)


def valid_name(value):
    value=value.strip()
    if not value or value in ('.','..') or any(c in value for c in '\0\r\n/\\'):
        raise ValueError('Type a name without slashes or line breaks.')
    return value


class StartMenuEntries(ShortcutFolders):
    """Drop-in folder provider plus explicit Add/Remove operations."""
    def __init__(self,path=None,custom_path=None,*,builtin_visible=None,installed_entries=None):
        path=path or Path.home()/'.config'/'win95lx'/'shortcut-folders.json'
        self.installed_entries=installed_entries or (lambda _folder:())
        self.builtin_visible=builtin_visible or (lambda _kind:True)
        self.custom_path=custom_path or path.with_name('start-menu-customization.json')
        self.document={'version':1,'folders':{},'shortcuts':{},'hidden':[],'hidden_folders':[]};self.read_error=None
        try: data=json.loads(self.custom_path.read_text())
        except FileNotFoundError:pass
        except (OSError,ValueError) as error:self.read_error='The saved Start menu could not be read. Your file has been kept. Repair it before changing shortcuts.'
        else:
            try:self._validate(data)
            except ValueError as error:self.read_error='The saved Start menu contains an invalid entry. Your file has been kept. Repair it before changing shortcuts.'
            else:self.document=data
        super().__init__(path)

    @staticmethod
    def _validate(data):
        try:StartMenuEntries._validate_document(data)
        except (KeyError,TypeError,AttributeError) as error:raise ValueError('The saved Start menu contains an invalid entry.') from error

    @staticmethod
    def _validate_document(data):
        if not isinstance(data,dict) or data.get('version')!=1 or not isinstance(data.get('folders'),dict) or not isinstance(data.get('shortcuts'),dict) or not isinstance(data.get('hidden'),list):
            raise ValueError('The saved Start menu has an unsupported format.')
        folders=data['folders']
        for ident,row in folders.items():
            if not isinstance(ident,str) or not ident.startswith('custom-folder:') or not isinstance(row,dict):raise ValueError('Invalid Start menu folder.')
            valid_name(row['name']); parent=row['parent']
            if type(parent)not in (str,int):raise ValueError('Invalid parent folder.')
            seen={ident}
            while parent in folders:
                if parent in seen:raise ValueError('A Start menu folder cannot contain itself.')
                seen.add(parent);parent=folders[parent]['parent']
            if parent not in (0,'accessories','games'):raise ValueError('Unknown Start menu folder.')
        for ident,row in data['shortcuts'].items():
            if not isinstance(ident,str) or not ident.startswith('custom-shortcut:') or not isinstance(row,dict):raise ValueError('Invalid Start menu shortcut.')
            valid_name(row['name']);command_arguments(row['command'])
            if type(row['folder'])not in (str,int) or type(row.get('icon',2))not in (str,int):raise ValueError('Invalid shortcut folder or icon.')
            if row['folder'] not in (0,'accessories','games') and row['folder'] not in folders:raise ValueError('Unknown shortcut folder.')
        if any(x not in SHORTCUTS for x in data['hidden']):raise ValueError('Unknown built-in shortcut.')
        if not isinstance(data.get('hidden_folders',[]),list)or any(x not in ('accessories','games')for x in data.get('hidden_folders',[])):raise ValueError('Unknown built-in folder.')

    def accepts(self,folder):
        return (ShortcutFolders.accepts(folder)and folder not in self.document.get('hidden_folders',[]))or isinstance(folder,str)and folder in self.document['folders']

    def folder_parent(self,folder):
        from win95lx.shell.browser_integration import FOLDER_ID
        if folder == FOLDER_ID:return 0
        if folder in self.document['folders']:return self.document['folders'][folder]['parent']
        if folder in (None,0):return None
        if folder=='accessories':return 0
        if folder=='games':return 'accessories'
        raise ValueError('The program folder no longer exists.')

    def folder_title(self,folder):
        from win95lx.shell.browser_integration import FOLDER_ID
        if folder == FOLDER_ID:return 'Internet Explorer'
        return FOLDER_TITLES.get(folder) or self.document['folders'][folder]['name']

    def folders(self):
        result=[]
        def visit(ident,name,depth):
            result.append((ident,name,depth))
            children=[]
            if ident==0 and'accessories'not in self.document.get('hidden_folders',[]):children.append(('accessories','Accessories'))
            if ident=='accessories'and'games'not in self.document.get('hidden_folders',[]):children.append(('games','Games'))
            children +=[(key,row['name'])for key,row in self.document['folders'].items()if row['parent']==ident]
            for key,label in sorted(children,key=lambda row:row[1].casefold()):visit(key,label,depth+1)
        visit(0,'Programs',0)
        return tuple(result)

    def entries(self,folder):
        from win95lx.shell.browser_integration import FOLDER_ID, menu_entries
        if folder == FOLDER_ID:return menu_entries(folder, self.document)
        if folder not in self.document['folders']:
            rows=super().entries(folder)
        else:rows=tuple(row for key,(default,row) in SHORTCUTS.items()if self.locations.get(key,default)==folder)
        hidden=set(self.document['hidden'])
        rows=tuple(row for row in rows if not(row[2][0]=='submenu'and row[2][1]in self.document.get('hidden_folders',[])))
        rows=tuple(row for row in rows if not(row[2][0]=='accessory' and row[2][1] in hidden))
        rows=tuple(row for row in rows if row[2][0]!='accessory' or self.builtin_visible(row[2][1]))
        added=[(row['name'],4,('submenu',ident)) for ident,row in self.document['folders'].items() if row['parent']==folder]
        added +=[(row['name'],row.get('icon',2),('start-command',row['command'])) for row in self.document['shortcuts'].values() if row['folder']==folder]
        return rows+menu_entries(folder, self.document)+tuple(sorted(added,key=lambda row:row[0].casefold()))+self.installed_entries(folder)

    def _commit(self,data):
        if self.read_error:raise ValueError(self.read_error)
        self._validate(data);write_positions(self.custom_path,data);self.document=data
    def move(self,shortcut,destination):
        if self.read_error:raise ValueError(self.read_error)
        return super().move(shortcut,destination)
    def _copy(self):return json.loads(json.dumps(self.document))
    def _unique(self,name,folder):
        if any(row[0].casefold()==name.casefold() for row in self.entries(folder)):
            raise FileExistsError('An item with that name already exists in this folder.')
    def add(self,command,name,folder=0,icon=None):
        argv=command_arguments(command);name=valid_name(name)
        if icon is None:
            alias=Path(argv[0]).name.casefold().removesuffix('.exe')
            icon=SHORTCUTS[alias][1][1] if alias in SHORTCUTS else 2
        if not self.accepts(folder):raise ValueError('Select a program folder.')
        self._unique(name,folder);data=self._copy();ident='custom-shortcut:'+uuid.uuid4().hex
        data['shortcuts'][ident]={'command':command,'name':name,'folder':folder,'icon':icon}
        self._commit(data);return ident
    def add_folder(self,name,parent=0):
        name=valid_name(name)
        if not self.accepts(parent):raise ValueError('Select a program folder.')
        self._unique(name,parent);data=self._copy();ident='custom-folder:'+uuid.uuid4().hex
        data['folders'][ident]={'name':name,'parent':parent};self._commit(data);return ident
    def new_folder(self,parent=0):
        index=1;names={row[0].casefold()for row in self.entries(parent)}
        while f'Program Group ({index})'.casefold()in names:index+=1
        return self.add_folder(f'Program Group ({index})',parent)
    def rename_folder(self,ident,name):
        if self.read_error:raise ValueError(self.read_error)
        if ident not in self.document['folders']:raise ValueError('The program folder no longer exists.')
        name=valid_name(name);row=self.document['folders'][ident]
        if row['name'].casefold()!=name.casefold():self._unique(name,row['parent'])
        data=self._copy();data['folders'][ident]['name']=name;self._commit(data)
    def removable(self):
        rows=[('builtin:'+key,row[1][0],self.locations.get(key,row[0]),False) for key,row in SHORTCUTS.items() if key not in self.document['hidden']]
        rows +=[(ident,row['name'],row['folder'],False)for ident,row in self.document['shortcuts'].items()]
        rows +=[(ident,row['name'],row['parent'],True)for ident,row in self.document['folders'].items()]
        rows +=[('builtin-folder:'+key,FOLDER_TITLES[key],0 if key=='accessories'else'accessories',True)for key in ('accessories','games')if key not in self.document.get('hidden_folders',[])]
        return tuple(sorted(rows,key=lambda row:(str(row[2]),row[1].casefold())))
    def remove(self,ident):
        data=self._copy()
        if ident.startswith('builtin-folder:'):
            key=ident[15:]
            if key not in ('accessories','games'):raise ValueError('The folder no longer exists.')
            descendants={key}|({'games'}if key=='accessories'else set())
            while True:
                extra={folder for folder,row in data['folders'].items()if row['parent']in descendants}
                if extra<=descendants:break
                descendants|=extra
            data['hidden_folders']=list(dict.fromkeys(data.get('hidden_folders',[])+[x for x in descendants if x in ('accessories','games')]))
            data['hidden']=list(dict.fromkeys(data['hidden']+[name for name,(default,row)in SHORTCUTS.items()if self.locations.get(name,default)in descendants]))
            data['folders']={name:row for name,row in data['folders'].items()if name not in descendants}
            data['shortcuts']={name:row for name,row in data['shortcuts'].items()if row['folder']not in descendants}
        elif ident.startswith('builtin:'):
            key=ident[8:]
            if key not in SHORTCUTS:raise ValueError('The shortcut no longer exists.')
            if key not in data['hidden']:data['hidden'].append(key)
        elif ident in data['shortcuts']:del data['shortcuts'][ident]
        elif ident in data['folders']:
            descendants={ident}
            while True:
                extra={key for key,row in data['folders'].items()if row['parent'] in descendants}
                if extra<=descendants:break
                descendants|=extra
            data['folders']={key:row for key,row in data['folders'].items()if key not in descendants}
            data['shortcuts']={key:row for key,row in data['shortcuts'].items()if row['folder']not in descendants}
            data['hidden']=list(dict.fromkeys(data['hidden']+[key for key,(default,row)in SHORTCUTS.items()if self.locations.get(key,default)in descendants]))
        else:raise ValueError('The shortcut no longer exists.')
        self._commit(data)


def builtin_document_command(command):
    """Classify editor aliases with a document; reject other alias parameters.

    Return (accessory, filename) for the caller's normal open-document route,
    None for an external executable or parameterless alias. Never invoke a shell.
    """
    argv=command_arguments(command)
    alias=argv[0].casefold().removesuffix('.exe')
    if len(argv)==1:return None
    if alias in ('notepad','wordpad','write'):
        if len(argv)!=2:raise ValueError('This program accepts one document name. Put names containing spaces in quotation marks.')
        return ('wordpad'if alias=='write'else alias,argv[1])
    if alias in set(SHORTCUTS)|{'eventvwr','explorer','control'}:
        raise ValueError('These command-line options are not supported for this built-in program.')
    return None


class ShortcutTargetError(ValueError):
    """Creation target rejected without starting a process or writing a link."""


def validate_command_target(command,resolve_builtin):
    """Validate the current target using the caller's canonical Run registry.

    Existing saved shortcuts may become unavailable later, so target discovery
    belongs to wizard Next/Finish rather than preference loading.
    """
    argv=command_arguments(command)
    if resolve_builtin(command)is not None:return argv
    if builtin_document_command(command)is not None:return argv
    if resolve_builtin(argv[0])is not None:
        raise ShortcutTargetError('These command-line options are not supported for this built-in program.')
    target=Path(argv[0])
    if target.is_file()and os.access(target,os.X_OK):return argv
    if shutil.which(argv[0])is not None:return argv
    if target.exists():
        raise ShortcutTargetError(f'The file {argv[0]} cannot be run as a program. Choose an executable program; document shortcuts are not supported here.')
    raise ShortcutTargetError(f'The file {argv[0]} cannot be found.')
