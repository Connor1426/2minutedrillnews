import re, os, sys
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
F="/usr/share/fonts/truetype/liberation/"
pdfmetrics.registerFont(TTFont("Arial", F+"LiberationSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", F+"LiberationSans-Bold.ttf"))
addMapping("Arial",0,0,"Arial"); addMapping("Arial",1,0,"Arial-Bold")
title=ParagraphStyle("t",fontName="Arial-Bold",fontSize=16,leading=20,alignment=1,spaceAfter=4)
by=ParagraphStyle("b",fontName="Arial",fontSize=11,leading=14,alignment=1,spaceAfter=14)
body=ParagraphStyle("p",fontName="Arial",fontSize=11,leading=16,firstLineIndent=36,spaceAfter=10)
flat=ParagraphStyle("f",parent=body,firstLineIndent=0,spaceAfter=2)
head=ParagraphStyle("h",parent=flat,fontName="Arial-Bold",spaceBefore=6,spaceAfter=4)
def fmt(s):
    s=s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    return re.sub(r"\*\*(.+?)\*\*",r"<b>\1</b>",s)
text=open(sys.argv[1]).read()
for chunk in text.split("=== ")[1:]:
    lines=chunk.strip("\n").split("\n")
    path=os.path.join(sys.argv[2],lines[0].strip()); os.makedirs(os.path.dirname(path),exist_ok=True)
    story=[Paragraph(fmt(lines[1]),title),Paragraph("By Connor Stern",by)]
    in_stats=False
    for ln in lines[2:]:
        if not ln.strip():
            if in_stats: story.append(Spacer(1,8)); in_stats=False
            continue
        if ln.startswith("#"): story.append(Paragraph(fmt(ln[1:]),head)); in_stats=True; continue
        if ln.startswith("- "): story.append(Paragraph(fmt(ln[2:]),flat)); continue
        if ln.startswith("Final score"): story.append(Paragraph(fmt(ln),flat)); continue
        story.append(Paragraph(fmt(ln),body))
    SimpleDocTemplate(path,pagesize=letter,leftMargin=72,rightMargin=72,topMargin=72,bottomMargin=72,title=lines[1]).build(story)
    print(path)
