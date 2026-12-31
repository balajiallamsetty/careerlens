"""Render directly to memory. No résumé, contact information or credentials."""
from datetime import date
from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, PageBreak

def build_pdf(p, rows, skills):
    stream = BytesIO()
    pdf = SimpleDocTemplate(stream, pagesize=A4, title='CareerLens assessment',
                            leftMargin=42,rightMargin=42,topMargin=58,bottomMargin=58)
    story = []
    def line(text,size=10,bold=False,colour='#183548'):
        style = ParagraphStyle('body',fontName='Helvetica-Bold' if bold else 'Helvetica',
                    fontSize=size,leading=size*1.34,spaceAfter=6,textColor=colour,keepWithNext=bold)
        story.append(Paragraph(escape(str(text)),style))
    def heading(text):
        line(text,14,True,'#00665B')
    def names(values):
        return ', '.join(values) or 'None'
    def frame(canvas,doc):
        canvas.setFillColor('#00665B')
        canvas.setFont('Helvetica-Bold',10)
        canvas.drawString(48,805,'CAREERLENS    /    CAREER ASSESSMENT')
        canvas.drawRightString(545,30,f'Profile revision {p["revision"]}    /    {doc.page}')
    line('Career assessment',24,True)
    line(f'{date.today()}   /   Revision {p["revision"]}   /   Catalogue v1.0   /   {p["mode"]}')
    line('Readiness measures weighted skill coverage. Compatibility includes educational subjects and interests when provided. Neither score predicts hiring outcomes.')
    heading('Your skills')
    line('Confirmed: '+names(p['skills']))
    line('Completed: '+names(p['done']))
    heading('Five leading roles')
    for i,r in enumerate(rows[:5],1):
        line(f'{i}. {r["name"]}  |  {r["compatibility"]:.1f}% compatible',12,True)
        line(f'{r["readiness"]:.1f}% ready ({r["earned"]}/{r["total"]} points). Matches: '+names(r['matched']))
        line('Essential gaps: '+names(r['gaps']['essential'])+'. Next: '+(r['plan'] or ['Practice project'])[0])
    story.append(PageBreak())
    r = next((r for r in rows if r['name']==p['target']),rows[0])
    line(r['name'],22,True)
    line(f'Rank {rows.index(r)+1}   /   {r["compatibility"]:.1f}% compatible   /   {r["readiness"]:.1f}% ready')
    line(r['description'])
    for k,weight in zip(('essential','recommended','optional'),(3,2,1)):
        line(f'{k.capitalize()} gaps ({weight} points each): '+names(r['gaps'][k]))
    heading('Learning plan')
    line(f'{r["progress"]:.1f}% covered. Known: {names(r["covered"])}. Waived: {names(r["waived"])}.')
    if not r['plan']:
        line('All target requirements are covered. Build a portfolio project to apply them.')
    for i,s in enumerate(r['plan'],1):
        item=skills[s]
        stage=['Beginner','Intermediate','Advanced'][item['stage']-1]
        line(f'{i}. {s}   /   {stage}   /   {item["low"]}–{item["high"]} hours',12,True)
        line(item['project'])
        line(item['url'],9,False,'#00665B')
    pdf.build(story,onFirstPage=frame,onLaterPages=frame)
    return stream.getvalue()
