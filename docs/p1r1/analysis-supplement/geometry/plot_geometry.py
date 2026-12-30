"""Plot the paired subgroup estimates. Use the verified Figure 5 CSV.

Usage: python plot_geometry.py figure5.csv paired-displacement.pdf
The optional plot step needs Matplotlib 3.8.4 and ReportLab 4.4.0.
"""
import csv
from pathlib import Path
import sys
import matplotlib
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

with open(sys.argv[1], newline='', encoding='utf-8') as fh:
    rows = list(csv.DictReader(fh))
data = {(row['group'], row['outcome']): row for row in rows}
assert len(data) == 6

for name, filename in [('R','DejaVuSans'), ('B','DejaVuSans-Bold')]:
    path = Path(matplotlib.get_data_path()) / 'fonts' / 'ttf' / (filename + '.ttf')
    pdfmetrics.registerFont(TTFont(name, str(path)))

width, height = 396, 90
c = Canvas(sys.argv[2], pagesize=(width, height), invariant=1, pageCompression=1)
c.setTitle('Paired CEM comparisons grouped by initial block distance to the demonstration target')
ink, muted, grid = '#122F4B', '#405E77', '#CBD8E2'
teal, orange = '#00746E', '#BB4517'
def label(x, y, s, size=8.4, bold=False, color=ink, align='left'):
    c.setFillColor(HexColor(color))
    c.setFont('B' if bold else 'R', size)
    fn = {'center':c.drawCentredString,'left':c.drawString,'right':c.drawRightString}[align]
    fn(x, height-y, s)
def line(x1, y1, x2, y2, color, weight):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(weight)
    c.line(x1,height-y1,x2,height-y2)
def sign(x):
    return f'{float(x):+.1f}'.replace('-','−')
def axis(v):
    return 183 + float(v)*3.63
for pos,title in [(1,'F distance'),(65,'Goal'),(103,'Le-WM ahead'),(186,'DINO-WM ahead'),(274,'Diff.'),(316,'Shift [95% CI]')]:
    label(pos,8,title,size=8.25,bold=True)
for t in range(-20,21,10):
    line(axis(t),13,axis(t),77,muted if t==0 else grid,.85 if t==0 else .45)
    label(axis(t),87,str(t).replace('-','−'),size=8,align='center',color=muted)
line(1,45,width-1,45,grid,.55)
for group, name, y in [('near','< 20 px',23),('far','≥ 20 px',57)]:
    change=data[group,'M16-F']
    label(1,y+3,name,size=8.6,bold=True)
    label(1,y+16,change['n']+' starts',size=8.1,color=muted)
    label(352,y+3,sign(change['point']),size=9.4,bold=True,align='center')
    ci = '[{:.1f}, {:.1f}]'.format(float(change['low']),float(change['high']))
    label(352,y+16,ci,size=8.2,color=muted,align='center')
    for goal, yy, color in [('F',y,teal),('M16',y+13,orange)]:
        row=data[group,goal]
        assert row['n'] == change['n']
        label(65,yy+3,goal,size=8.4,bold=True,color=color)
        x=axis(row['point'])
        line(axis(row['low']),yy,axis(row['high']),yy,color,1.8)
        c.setFillColor(HexColor(color))
        c.setStrokeColor(HexColor('#FFFFFF'))
        c.setLineWidth(.7)
        if goal=='F':
            c.circle(x,height-yy,3.05,stroke=1,fill=1)
        else:
            c.rect(x-2.85,height-yy-2.85,5.7,5.7,stroke=1,fill=1)
        label(293,yy+3,sign(row['point']),size=8.7,bold=True,color=color,align='right')
c.showPage()
c.save()
