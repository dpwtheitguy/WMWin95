"""Selection and caret model for shared single-line classic edit controls."""
from dataclasses import dataclass

@dataclass
class TextEntry:
    text: str=''
    cursor: int=0
    anchor: int=0

    @property
    def selection(self):return sorted((self.cursor,self.anchor))

    def select_all(self):self.anchor=0;self.cursor=len(self.text)

    def replace(self,value):
        left,right=self.selection
        self.text=self.text[:left]+value+self.text[right:]
        self.cursor=left+len(value);self.anchor=self.cursor

    def key(self,name,text='',ctrl=False,shift=False):
        if ctrl and name.lower()=='a':self.select_all();return True
        if name in ('Left','Right','Home','End'):
            left,right=self.selection
            if name=='Home':cursor=0
            elif name=='End':cursor=len(self.text)
            elif left!=right and not shift:cursor=left if name=='Left' else right
            else:cursor=max(0,min(len(self.text),self.cursor+(-1 if name=='Left' else 1)))
            self.cursor=cursor
            if not shift:self.anchor=cursor
            return True
        if name in ('BackSpace','Delete'):
            if self.cursor==self.anchor:
                if name=='BackSpace':self.anchor=max(0,self.cursor-1)
                else:self.anchor=min(len(self.text),self.cursor+1)
            self.replace('');return True
        if not ctrl and text and text.isprintable():self.replace(text);return True
        return False


@dataclass
class ClassicEdit(TextEntry):
    """Opt in only for single-line edits measured with classic caret movement."""
    read_only: bool=False
    limit: int=80

    def word_boundary(self,direction):
        i=self.cursor
        if direction<0:
            while i and self.text[i-1].isspace():i-=1
            while i and not self.text[i-1].isspace():i-=1
        else:
            while i<len(self.text) and not self.text[i].isspace():i+=1
            while i<len(self.text) and self.text[i].isspace():i+=1
        return i

    def replace(self,value):
        left,right=self.selection
        if not self.read_only and (not value or len(self.text)-(right-left)+len(value)<=self.limit):
            super().replace(value)

    def copy(self,write,*,cut=False):
        left,right=self.selection
        if left==right or cut and self.read_only:return False
        if write(self.text[left:right]) is False:return False
        if cut:self.replace('')
        return True

    def paste(self,value):
        if self.read_only or not value:return False
        left,right=self.selection
        if len(self.text)-(right-left)+len(value)>self.limit:
            raise ValueError(f'Enter no more than {self.limit} characters.')
        if any(ord(c)<32 or 127<=ord(c)<160 or c in ('\u2028','\u2029') for c in value):
            raise ValueError('Paste a single line of text without control characters.')
        self.replace(value)
        return True

    @staticmethod
    def clipboard_command(name,ctrl,shift):
        if not name:return None
        if ctrl and not shift:
            return {'c':'copy','insert':'copy','x':'cut','v':'paste'}.get(name.casefold())
        if shift and not ctrl:
            return {'Insert':'paste','Delete':'cut'}.get(name)
        return None

    def key(self,name,text='',ctrl=False,shift=False):
        if not name or self.clipboard_command(name,ctrl,shift):return False
        if ctrl and name.casefold()=='a':return True
        if name in ('Left','Right'):
            direction=1 if name=='Right' else -1
            # Advance from the active endpoint, even when a range is selected.
            self.cursor=self.word_boundary(direction) if ctrl else max(0,min(len(self.text),self.cursor+direction))
            if not shift:self.anchor=self.cursor
            return True
        if self.read_only and name not in ('Home','End'):
            return name in ('BackSpace','Delete') or bool(text and text.isprintable())
        return super().key(name,text,ctrl,shift)


@dataclass
class SingleLineEdit(ClassicEdit):
    """Plain classic Edit paste policy; strict symbol fields use ClassicEdit."""
    def paste(self,value):
        if self.read_only or not value:return False
        for separator in ('\0','\r'):
            value=value.split(separator,1)[0]
        left,right=self.selection
        available=max(0,self.limit-(len(self.text)-(right-left)))
        value=value[:available]
        if not value and left==right:return False
        self.replace(value)
        return True
