# "Cartografa": Uncial Antiqua com t e g legiveis (o t original se le "c", o g se le "s")
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
import glob
f=TTFont('/home/claude/minhacampanha/ferramentas/uncial-antiqua-latin-400-normal.woff2');print(f.keys());cm=f.getBestCmap();gs=f.getGlyphSet()
def h(ch):
    p=BoundsPen(gs);gs[cm[ord(ch)]].draw(p);return p.bounds
print({c:h(c) for c in 'xotTgGcrR'},{c:gs[cm[ord(c)]].width for c in 'tTgGo'})
xh=h('x')[3]
def troca(dst,src,sx,peso,alt=None):
    b=h(src);s=(alt or xh)/(b[3]) ;g=cm[ord(dst)]
    pens=[]
    if 'glyf' in f:
        p=TTGlyphPen(None)
        for dx in (0,peso): gs[cm[ord(src)]].draw(TransformPen(p,(s*sx,0,0,s,dx,0)))
        ng=p.glyph();f['glyf'][g]=ng;ng.recalcBounds(f['glyf']);f['hmtx'][g]=(round(gs[cm[ord(src)]].width*s*sx+peso),ng.xMin)
    else:
        p=T2CharStringPen(round(gs[cm[ord(src)]].width*s*sx+peso),None)
        for dx in (0,peso): gs[cm[ord(src)]].draw(TransformPen(p,(s*sx,0,0,s,dx,0)))
        cs=p.getCharString();top=f['CFF '].cff.topDictIndex[0];old=top.CharStrings[g];cs.private=old.private;cs.globalSubrs=old.globalSubrs;top.CharStrings[g]=cs;f['hmtx'][g]=(round(gs[cm[ord(src)]].width*s*sx+peso),0)
troca('t','T',1.0,14);troca('k','K',.98,16,1490);troca('P','p',.97,6,1400);troca('g','G',.96,12)
for r in f['name'].names:
    if r.nameID in(1,3,4,6,16): r.string='Cartografa' if r.nameID!=3 else 'Cartografa 1.0'
for t in('GSUB',): 
    if t in f: del f[t]
f.flavor='woff2';f.save('/home/claude/minhacampanha/assets/fontes/cartografa.woff2')
