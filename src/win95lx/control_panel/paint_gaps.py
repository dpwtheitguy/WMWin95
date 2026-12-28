"""Conservative integer rectangles for explicit background paint operations.

Excluded ink, selection, icons and child rectangles are never repainted/tagged.
No source-pixel inspection or RGB classification is used.
"""
def subtract(bounds, exclusions):
    x,y,w,h=bounds
    if w<=0 or h<=0:return ()
    parts=[bounds]
    for ex,ey,ew,eh in exclusions:
        if ew<=0 or eh<=0:continue
        remaining=[]
        for x,y,w,h in parts:
            l=max(x,ex);t=max(y,ey);r=min(x+w,ex+ew);b=min(y+h,ey+eh)
            if l>=r or t>=b:
                remaining.append((x,y,w,h));continue
            for rect in ((x,y,w,t-y),(x,b,w,y+h-b),(x,t,l-x,b-t),(r,t,x+w-r,b-t)):
                if rect[2]>0 and rect[3]>0:remaining.append(rect)
        parts=remaining
    return tuple(parts)
