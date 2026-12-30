# shared pieces of the pnach documentation templates (see STYLE.txt)
BAR='// '+'='*117
READ=('// Reading it:   Each change below has a numbered heading and the fields Why (the problem), Change (what you see) '
      'and How (technical details). Lines ending in //XXXXXXXX show the original value at that address; %s')
TAGS='// Tags:         [3D] 3D rendering, [UI] menus and boot screens, [HUD] in-match overlay, [UI+HUD] code shared by both%s.'
def about(what,mem,typ=None,use=None,extra=(),tags=None):
    L=[BAR,'// ABOUT THIS FILE',BAR,'// What it does: '+what]
    if typ: L.append('// Type:         '+typ)
    if use: L.append('// Use with:     '+use)
    L+=list(extra)
    L.append(READ%mem)
    if tags is not None: L.append(TAGS%tags)
    return L+['//','// CONTENTS','']
def banner(t): return ['',BAR,'// SECTION 0 - '+t,BAR,'']
def change(title,why=None,change=None,how=None,more=()):
    L=['// ---- %s ----'%title]
    if why: L.append('// Why:    '+why)
    if change:
        if isinstance(change,str): L.append('// Change: '+change)
        else: L+=['// Change: '+change[0]]+['//         - '+x for x in change[1:]]
    if how: L.append('// How:    '+how)
    return L+list(more)
def P(a,b): return '@@ P %d-%d @@'%(a,b)
