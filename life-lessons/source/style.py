from docx import Document
from docx.shared import Pt,RGBColor,Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
P='../How_to_Approach_Life_2027.docx'; d=Document(P)
for s in d.styles.element.findall(qn('w:style')):
    n=s.find(qn('w:name'))
    if n.get(qn('w:val')).startswith('Heading '): n.set(qn('w:val'),n.get(qn('w:val')).lower())
for s in d.sections: s.page_width,s.page_height=Cm(21),Cm(29.7); s.left_margin=s.right_margin=Cm(2.2); s.top_margin=s.bottom_margin=Cm(2)
for n,z in [('Normal',11.5),('Body Text',11.5),('First Paragraph',11.5),('Compact',11),('Heading 1',22),('Heading 2',17),('Heading 3',13)]:
    st=d.styles[n]; st.font.name='Calibri'; st.font.size=Pt(z)
    rf=st.element.get_or_add_rPr().get_or_add_rFonts()
    for a in list(rf.attrib):
        if 'Theme' in a: del rf.attrib[a]
    rf.set(qn('w:ascii'),'Calibri'); rf.set(qn('w:hAnsi'),'Calibri')
    if n.startswith('Head'): st.font.color.rgb=RGBColor(0x1f,0x3a,0x5f)
first=True
for p in d.paragraphs:
    t=p.text
    if p.style.name=='Heading 1' and not first or p.style.name=='Heading 2' and (t.startswith('Lesson') or t=='Your 12 months'): p.paragraph_format.page_break_before=True
    if p.style.name=='Heading 1': first=False; last=p
prev=None
for p in d.paragraphs:  # first lesson of a part stays on the part's page
    if prev is not None and prev.style.name=='Heading 1' and p.text.startswith('Lesson'): p.paragraph_format.page_break_before=False
    prev=p
for t in d.tables:
    pr=t._tbl.tblPr; b=OxmlElement('w:tblBorders')
    for e in ('top','left','bottom','right','insideH','insideV'):
        x=OxmlElement('w:'+e); [x.set(qn('w:'+k),v) for k,v in dict(val='single',sz='4',color='B8C0CA').items()]; b.append(x)
    pr.append(b)
    for c in t.rows[0].cells:
        s=OxmlElement('w:shd'); s.set(qn('w:val'),'clear'); s.set(qn('w:fill'),'E6EEF7'); c._tc.get_or_add_tcPr().append(s)
        for p in c.paragraphs:
            for r in p.runs: r.bold=True
    for r in t.rows:
        x=OxmlElement('w:cantSplit'); r._tr.get_or_add_trPr().append(x)
d.save(P)
