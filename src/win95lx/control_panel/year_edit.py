"""Measured Date/Time year buddy edit;not a universal numeric edit policy.

Builds on the shared classic single-line selection/clipboard model. Native
OSR2.5 evidence:year57/58/59. Kernel preview/commit belongs to the owner.
"""
from dataclasses import dataclass
from win95lx.shell.text_entry import SingleLineEdit

@dataclass
class YearEdit(SingleLineEdit):
    minimum:int=1980
    maximum:int=2099
    limit:int=30000
    sheet_modified:bool=False

    def __post_init__(self):
        if type(self.minimum)is not int or type(self.maximum)is not int or not 1<=self.minimum<=self.maximum<=9999:
            raise ValueError('Invalid year control range.')
        if not isinstance(self.text,str)or type(self.limit)is not int or not 1<=self.limit<=30000:raise ValueError('Invalid year edit.')

    def number(self,text=None):
        text=self.text if text is None else text
        if not text or not text.isascii()or not text.isdigit():return None
        # Bound parsing after stripping zeros;never change Python's global
        # integer conversion limit for a large but legal Edit paste.
        digits=text.lstrip('0')or'0'
        if len(digits)>len(str(self.maximum)):return None
        value=int(digits)
        return value if self.minimum<=value<=self.maximum else None

    def replace(self,value):
        left,right=self.selection
        candidate=self.text[:left]+value+self.text[right:]
        # Native permits clearing the whole edit. Rejecting a partial delete
        # retains the range selected by the underlying classic Edit key loop.
        if candidate and self.number(candidate)is None:return
        super().replace(value)

    def paste(self,value):
        before=(self.text,self.cursor,self.anchor)
        super().paste(value)
        return before!=(self.text,self.cursor,self.anchor)

    def resolved(self):
        value=self.number()
        return self.maximum if value is None else value

    def spin(self,delta):
        if type(delta)is not int:raise ValueError('Invalid year step.')
        value=self.minimum+(self.resolved()-self.minimum+delta)%(self.maximum-self.minimum+1)
        self.text=str(value);self.cursor=self.anchor=0;self.sheet_modified=True
        return value

    def normalize(self):
        value=self.resolved();self.text=str(value);self.cursor=self.anchor=0
        return value

    def accept(self,year):
        if type(year)is not int:raise ValueError('Invalid observed year.')
        self.text=str(year);self.cursor=self.anchor=0;self.sheet_modified=False
