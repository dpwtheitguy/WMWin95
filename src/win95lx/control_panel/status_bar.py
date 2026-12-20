"""Measured WordPad status-band primitives; control font stays MS Sans Serif.

Native pane indicators and resize-grip interaction remain separate workflows.
The drawing routine does not infer status text from document modification.
"""


def draw_wordpad_status(p, text, width, height=18):
    if type(width) is not int or width < 72 or height != 18:
        raise ValueError('Unqualified WordPad status geometry.')
    p.fill(0, 0, width, height, 'ButtonFace')
    p.fill(0, 0, width, 1, 'ButtonHilight')
    p.cr.save()
    p.cr.rectangle(4, 1, width - 79, height - 1)
    p.cr.clip()
    p.text(text, 4, 4, 'ButtonText')
    p.cr.restore()
    p.bevel(width - 71, 3, 25, 15, sunken=True)
    p.bevel(width - 44, 3, 29, 15, sunken=True)
    for role, phases in (('ButtonHilight', (0,)), ('ButtonShadow', (1, 2))):
        p.source(role, brush=True)
        for y in range(14):
            for x in range(14):
                if x + y >= 13 and (x + y - 13) % 4 in phases:
                    p.cr.rectangle(width - 14 + x, 4 + y, 1, 1)
        p.cr.fill()
