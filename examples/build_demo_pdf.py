"""Regenerate the fictional two-page Chinese example; requires reportlab."""
from pathlib import Path
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen import canvas

pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
output=Path(__file__).resolve().parent/"chinese-demo.pdf"
c=canvas.Canvas(str(output),invariant=1)
c.setTitle("Doc Evidence Audit - fictional example")
c.setAuthor("Doc Evidence Audit contributors")
for text in ("虚构研究：合格率为85.5%，预算为12.5万元。",
             "虚构补充：合格率为80%，预算为20万元。"):
    c.setFont("STSong-Light",14)
    c.drawString(60,750,text)
    c.showPage()
c.save()
