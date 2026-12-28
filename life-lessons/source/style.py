import sys
from docx import Document
from docx.shared import Pt,RGBColor,Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
P=sys.argv[1]; d=Document(P); NAVY='1F3A5F'; BR='9A4A1B'; F='Garamond'
def el(n,**k):
    x=OxmlElement('w:'+n); [x.set(qn('w:'+a),v) for a,v in k.items()]; return x
for s in d.styles.element.findall(qn('w:style')):
    n=s.find(qn('w:name'))
    if n.get(qn('w:val')).startswith('Heading '): n.set(qn('w:val'),n.get(qn('w:val')).lower())
for s in d.sections:
    s.page_width,s.page_height=Cm(21),Cm(29.7); s.left_margin=s.right_margin=Cm(2.3); s.top_margin=s.bottom_margin=Cm(2.1)
    p=s.footer.paragraphs[0]; p.alignment=AL.CENTER; r=p.add_run('How to approach life in 2027, page '); r.font.size=Pt(9.5); r=p.add_run(); r.font.size=Pt(9.5)
    r._r.append(el('fldChar',fldCharType='begin')); i=el('instrText'); i.text='PAGE'; r._r.append(i); r._r.append(el('fldChar',fldCharType='end'))
for n,z,c in [('Normal',11.5,0),('Body Text',11.5,0),('First Paragraph',11.5,0),('Compact',11.5,0),('Heading 1',21,NAVY),('Heading 2',17,NAVY),('Heading 3',13.5,BR)]:
    st=d.styles[n]; st.font.name=F; st.font.size=Pt(z)
    rf=st.element.get_or_add_rPr().get_or_add_rFonts()
    for a in list(rf.attrib):
        if 'Theme' in a: del rf.attrib[a]
    for a in ('ascii','hAnsi','cs'): rf.set(qn('w:'+a),F)
    if c: st.font.color.rgb=RGBColor.from_string(c); st.font.bold=True; st.font.italic=False; st.paragraph_format.keep_with_next=True
d.styles['Heading 3'].paragraph_format.space_before=Pt(12); d.styles['Heading 3'].paragraph_format.space_after=Pt(3)
ps=d.paragraphs; first=True; prevh=None
for p in ps:
    n=p.style.name; t=p.text
    if n=='Heading 1':
        if first:
            p.alignment=AL.LEFT; [setattr(r.font,'size',Pt(25)) for r in p.runs]
        elif t.startswith(('Part 0','Part 1.','Part 2','Part 3','Part 4','Part 5','Part 6','Part 7')): p.paragraph_format.page_break_before=True
        b=el('pBdr'); b.append(el('bottom',val='single',sz='8',space='3',color=NAVY)); p._p.get_or_add_pPr().append(b); first=False
    if n=='Heading 2' and prevh!='Heading 1': p.paragraph_format.page_break_before=True
    if t.strip() or p._p.findall('.//'+qn('w:drawing')): prevh=n
    if p._p.findall('.//'+qn('w:drawing')): p.alignment=AL.CENTER; p.paragraph_format.keep_with_next=False
for sh in d.inline_shapes:
    w=Cm(14.6); sh.height=int(sh.height*w/sh.width); sh.width=w
def shade(c,f): c._tc.get_or_add_tcPr().append(el('shd',val='clear',color='auto',fill=f))
def color(c,rgb):
    for p in c.paragraphs:
        for r in p.runs: r.bold=True; r.font.color.rgb=RGBColor.from_string(rgb)
for t in d.tables:
    box=len(t.columns)==1; ttl=t.cell(0,0).text; real=ttl.startswith('The real'); bc=('C98A5B' if real else NAVY) if box else 'B8C0CA'
    pr=t._tbl.tblPr; b=el('tblBorders')
    for e in ('top','left','bottom','right')+(() if box else ('insideH','insideV')): b.append(el(e,val='single',sz='8' if box else '4',color=bc))
    pr.append(b); m=el('tblCellMar')
    for e in ('top','left','bottom','right'): m.append(el(e,w='100' if box else '60',type='dxa'))
    if not box or 1: m[1].set(qn('w:w'),'140' if box else '100'); m[3].set(qn('w:w'),'140' if box else '100')
    pr.append(m)
    for i,r in enumerate(t.rows):
        r._tr.get_or_add_trPr().append(el('cantSplit'))
        for j,c in enumerate(r.cells):
            for p in c.paragraphs:
                p.paragraph_format.space_before=p.paragraph_format.space_after=Pt(1)
                if box and i==0 or not box and i<1: p.paragraph_format.keep_with_next=True
            if box:
                shade(c,'FBF3EC' if real else 'EAF0F7')
                if i==0: color(c,BR if real else NAVY)
            elif i==0: shade(c,NAVY); color(c,'FFFFFF')
            elif j==0: shade(c,'F3F5F8')
    if box and t._tbl.getprevious() is not None and t._tbl.getprevious().find('.//'+qn('w:numPr')) is not None:
        for z in list(t._tbl.itersiblings(preceding=True))[:2]:
            if z.tag==qn('w:p'): z.get_or_add_pPr().get_or_add_keepNext()
        x=OxmlElement('w:p'); t._tbl.addprevious(x); q=x.get_or_add_pPr(); q.append(el('keepNext')); q.append(el('spacing',before='0',after='0',line='140',lineRule='exact'))
    n=t._tbl.getnext()
    if n is not None and n.tag==qn('w:tbl'): x=OxmlElement('w:p'); n.addprevious(x)
    if n is not None and n.tag==qn('w:p'):
        q=n.get_or_add_pPr()
        if q.find(qn('w:spacing')) is None and not (q.find(qn('w:pStyle')) is not None and 'eading' in q.find(qn('w:pStyle')).get(qn('w:val'))): q.append(el('spacing',before='160'))
ORD=dict(tblPr='tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption',
 tcPr='cnfStyle tcW gridSpan vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark',
 pPr='pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens ind contextualSpacing jc outlineLvl rPr sectPr'.replace(' ind ',' spacing ind '))
for k,o in ORD.items():  # Word wants these children in a fixed order
    o=o.split()
    for x in d.element.iter(qn('w:'+k)):
        x[:]=sorted(x,key=lambda c:o.index(c.tag.split('}')[1]) if c.tag.split('}')[1] in o else 99)
d.core_properties.title='How to Approach Life in 2027: What Vinh Says and What It Means'; d.core_properties.author='Billal'
d.save(P)
