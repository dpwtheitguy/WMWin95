"""Immutable event search index prepared outside the GTK input/draw path."""
from dataclasses import dataclass
import json
@dataclass(frozen=True)
class EventIndex:
 events:tuple
 haystacks:tuple
 @classmethod
 def build(cls,events):
  rows=tuple(events)
  return cls(rows,tuple(json.dumps(e,ensure_ascii=False,sort_keys=True).casefold()for e in rows))
 def find(self,query='',channel=None,minimum=1):
  needle=query.strip().casefold()
  return tuple(i for i,(e,h)in enumerate(zip(self.events,self.haystacks))if (channel is None or e['metadata']['log_name']==channel)and e['severity_id']>=minimum and (not needle or needle in h))
