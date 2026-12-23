from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus import Paragraph
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "pdf" / "naarisakhi-project-overview.pdf"
MOCK = ROOT / "docs" / "mockups"
W, H = landscape(letter)
BG = colors.HexColor("#FAF7F4")
PAPER = colors.HexColor("#FFFEFD")
INK = colors.HexColor("#38343A")
MUTED = colors.HexColor("#777174")
PLUM = colors.HexColor("#79566B")
ACCENT = colors.HexColor("#A7778D")
TINT = colors.HexColor("#F2E8ED")
RULE = colors.HexColor("#E8E0E2")
GREEN = colors.HexColor("#50786A")
FONT = "Helvetica"
FONT_B = "Helvetica-Bold"

OUT.parent.mkdir(parents=True, exist_ok=True)
c = canvas.Canvas(str(OUT), pagesize=(W, H), pageCompression=1)
c.setTitle("NaariSakhi Project Overview")
c.setAuthor("NaariSakhi project team")
c.setSubject("Product overview, mockups, workflow, architecture and libraries")

def para(text, x, top, width, style, max_height=250):
    p = Paragraph(text, style)
    _, h = p.wrap(width, max_height)
    p.drawOn(c, x, top-h)
    return h

body = ParagraphStyle("body", fontName=FONT, fontSize=10, leading=14, textColor=INK, spaceAfter=0)
small = ParagraphStyle("small", parent=body, fontSize=8.5, leading=12, textColor=MUTED)
white_body = ParagraphStyle("white", parent=body, textColor=colors.white)
cardtitle = ParagraphStyle("cardtitle", parent=body, fontName=FONT_B, fontSize=11, leading=14, textColor=INK)
center = ParagraphStyle("center", parent=body, alignment=TA_CENTER, fontSize=9, leading=12, textColor=MUTED)

def page_base(section, num):
    c.setFillColor(BG); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(PLUM); c.setFont(FONT_B, 8); c.drawString(40, H-28, "NAARISAKHI  /  PROJECT OVERVIEW")
    c.setFillColor(MUTED); c.setFont(FONT, 8); c.drawRightString(W-40, H-28, section.upper())
    c.setStrokeColor(RULE); c.setLineWidth(.6); c.line(40, 34, W-40, 34)
    c.setFillColor(MUTED); c.setFont(FONT, 8); c.drawString(40, 21, "Women's health education chat  |  Six fixed questions")
    c.drawRightString(W-40, 21, f"{num:02d}")

def title(text, subtitle=None):
    c.setFillColor(INK); c.setFont("Times-Bold", 25); c.drawString(40, H-75, text)
    if subtitle:
        para(subtitle,41,H-94,W-82,ParagraphStyle("subtitle",parent=body,fontSize=9.5,leading=12,textColor=MUTED))

def rounded(x,y,w,h,fill=PAPER,stroke=RULE,r=12):
    c.setFillColor(fill); c.setStrokeColor(stroke); c.setLineWidth(.8); c.roundRect(x,y,w,h,r,fill=1,stroke=1)

def image_fit(path, x, y, w, h, border=True):
    img = ImageReader(str(path)); iw, ih = img.getSize(); scale=min(w/iw,h/ih)
    dw,dh=iw*scale,ih*scale; dx=x+(w-dw)/2; dy=y+(h-dh)/2
    if border:
        c.setFillColor(PAPER); c.setStrokeColor(RULE); c.roundRect(x-5,y-5,w+10,h+10,8,fill=1,stroke=1)
    c.drawImage(img,dx,dy,dw,dh,mask="auto",preserveAspectRatio=True)

def bullet(text, x, y, width, color=PLUM, fs=9.5):
    c.setFillColor(color); c.circle(x+3,y-4,2.2,fill=1,stroke=0)
    return para(text,x+13,y+2,width-13,ParagraphStyle("b",parent=body,fontSize=fs,leading=13))

# Page 1: reader orientation and visual entry point
page_base("Overview", 1)
c.setFillColor(TINT); c.roundRect(40, H-205, 92, 22, 11, fill=1, stroke=0)
c.setFillColor(PLUM); c.setFont(FONT_B, 8); c.drawCentredString(86, H-198, "PROJECT BRIEF")
c.setFillColor(INK); c.setFont("Times-Bold", 36); c.drawString(40, H-254, "NaariSakhi")
c.setFillColor(PLUM); c.setFont(FONT, 15); c.drawString(42, H-278, "A gentle space to learn about women's health")
para("NaariSakhi is a focused educational chat experience. A visitor chooses one of six common questions and receives a concise, source-linked answer. The interface keeps the first step simple, while the service checks evidence and answer safety before displaying a response.", 42, H-304, 292, ParagraphStyle("intro",parent=body,fontSize=10.5,leading=15))
rounded(42, H-470, 292, 82, TINT, TINT, 10)
c.setFillColor(PLUM); c.setFont(FONT_B, 9); c.drawString(56,H-409,"THE EXPERIENCE IN THREE POINTS")
for i,(n,t) in enumerate([("01","Choose a topic"),("02","Read a sourced answer"),("03","Open the references")]):
    xx=56+i*89
    c.setFillColor(ACCENT); c.setFont(FONT_B,8); c.drawString(xx,H-432,n)
    para(t,xx,H-438,80,ParagraphStyle("tag",parent=body,fontName=FONT_B,fontSize=8.1,leading=10.5,textColor=INK))
c.setFillColor(MUTED); c.setFont(FONT_B,8); c.drawString(42, H-488, "WELCOME SCREEN MOCKUP")
image_fit(MOCK/"welcome-desktop.png",360,145,392,315)
c.setFillColor(MUTED); c.setFont(FONT,8); c.drawRightString(750,65,"Desktop concept mockup")
c.showPage()

# Page 2: desktop before and after
page_base("Screens: before and after", 2)
title("From question to answer", "The same six-topic menu remains available after a response, so the visitor can continue exploring.")
for x,label,path in [(40,"01  BEFORE RESPONSE  /  WELCOME","welcome-desktop.png"),(405,"02  AFTER RESPONSE  /  SOURCES","completed-chat-desktop.png")]:
    c.setFillColor(PLUM); c.setFont(FONT_B,9); c.drawString(x,H-129,label)
    image_fit(MOCK/path,x,H-432,345,275)
    desc=("A short introduction and six fixed question chips. No free-text field is shown." if "welcome" in path else "The chosen question, a sample educational reply, source links and the prompt menu.")
    para(desc,x,H-447,340,ParagraphStyle("desc",parent=small,fontSize=9,leading=12))
rounded(40,64,712,67,TINT,TINT,10)
para("<b>What changes:</b> the chosen question appears in the conversation; the answer and its citations follow. The sample answer in this concept mockup is placeholder copy. In the running app, answer text and citation links come from the configured service response.",54,119,684,ParagraphStyle("note",parent=body,fontSize=9,leading=13))
c.showPage()

# Page 3: mobile mockups
page_base("Screens: mobile", 3)
title("Designed for a narrow screen", "The mockups keep the same content and interaction model while allowing questions to wrap and stack vertically.")
for x,label,path in [(64,"WELCOME  /  BEFORE","welcome-mobile.png"),(280,"ANSWER  /  AFTER","completed-chat-mobile.png")]:
    c.setFillColor(PLUM); c.setFont(FONT_B,9); c.drawString(x,H-129,label)
    image_fit(MOCK/path,x,H-536,174,378)
rounded(500,185,250,235,PAPER,RULE,12)
c.setFillColor(PLUM); c.setFont(FONT_B,11); c.drawString(520,391,"Responsive behavior")
items=["Prompt cards use the available width and wrap long questions.","Answer text and source links stay readable in a single column.","Keyboard focus and button labels remain available to assistive technology.","Touch targets are sized for direct use on a phone."]
yy=366
for item in items:
    h=bullet(item,520,yy,210,fs=9)
    yy-=h+13
para("These images are design mockups. Their placeholder reply is illustrative; the live reply is generated from approved passages and validated before display.",500,168,244,small)
c.showPage()

# Page 4: workflow
page_base("Workflow", 4)
title("How a chat request moves through the system", "The browser sends one prompt ID. The server finds evidence, requests a draft, validates it and resolves citations.")
steps=[("1","Choose a question","One of six fixed prompts"),("2","Send promptId","POST /api/chat"),("3","Validate input","Reject unknown IDs or extra fields"),("4","Retrieve evidence","BM25 selects up to three approved passages"),("5","Generate draft","Configured model receives the prompt and passages"),("6","Validate and resolve","Check schema, citations and safety"),("7","Show answer","Render answer with source links")]
xs=[42,145,248,351,454,557,660]
width=88; y=H-238; h=96
for i,(n,head,sub) in enumerate(steps):
    x=xs[i]
    rounded(x,y,width,h,PAPER,RULE,10)
    c.setFillColor(TINT); c.circle(x+16,y+h-17,10,fill=1,stroke=0)
    c.setFillColor(PLUM); c.setFont(FONT_B,8); c.drawCentredString(x+16,y+h-20,n)
    para(head,x+9,y+h-34,width-18,ParagraphStyle("st",parent=body,fontName=FONT_B,fontSize=8.2,leading=10.5))
    para(sub,x+9,y+h-59,width-18,ParagraphStyle("ss",parent=small,fontSize=7.2,leading=9))
    if i<6:
        c.setStrokeColor(ACCENT); c.setLineWidth(1.3); c.line(x+width+3,y+h/2,xs[i+1]-5,y+h/2)
        c.line(xs[i+1]-9,y+h/2+4,xs[i+1]-5,y+h/2); c.line(xs[i+1]-9,y+h/2-4,xs[i+1]-5,y+h/2)
rounded(42, H-404, 215, 87, TINT,TINT,10)
c.setFillColor(PLUM); c.setFont(FONT_B,9); c.drawString(56,H-341,"NO MATCHING EVIDENCE")
para("Return a standard 'not enough information' response. The model is not called.",56,H-350,185,small)
rounded(273, H-404, 215, 87, colors.HexColor("#F8ECEB"),colors.HexColor("#F0D8D6"),10)
c.setFillColor(colors.HexColor("#8A4D4A")); c.setFont(FONT_B,9); c.drawString(287,H-341,"PROVIDER OR CHECK FAILURE")
para("Discard the draft and return the same retryable 503 response.",287,H-350,185,small)
rounded(504, H-404, 246, 87, colors.HexColor("#EDF3EF"),colors.HexColor("#D8E7DE"),10)
c.setFillColor(GREEN); c.setFont(FONT_B,9); c.drawString(518,H-341,"PRIVACY-MINDED LOGS")
para("Logs record prompt IDs, outcomes, timings and token counts. They do not store personal chat text.",518,H-350,218,small)
para("The model cannot invent citation URLs. It returns citation IDs from the supplied passages; the server maps those IDs to approved titles and URLs.",42,H-433,700,ParagraphStyle("flowfoot",parent=body,fontSize=10,leading=14))
c.showPage()

# Page 5: architecture and libraries
page_base("Architecture and libraries", 5)
title("A small, two-part application", "The frontend presents fixed prompts; the Python API handles retrieval, model calls and checks. BM25 searches JSON catalogs, with no application database or vector store in this flow.")
# architecture bands
rounded(42, H-224, 210, 90, TINT,TINT,12)
c.setFillColor(PLUM); c.setFont(FONT_B,11); c.drawString(58,H-159,"Browser UI")
para("React components<br/>Prompt cards, conversation state, loading and retry states",58,H-171,178,small)
rounded(310, H-224, 210, 90, PAPER,RULE,12)
c.setFillColor(PLUM); c.setFont(FONT_B,11); c.drawString(326,H-159,"FastAPI service")
para("POST /api/chat<br/>Input validation, evidence retrieval, model adapter and draft checks",326,H-171,178,small)
rounded(578, H-224, 172, 90, PAPER,RULE,12)
c.setFillColor(PLUM); c.setFont(FONT_B,11); c.drawString(594,H-159,"Approved data")
para("Prompt catalog<br/>Sources and passages<br/>BM25 settings and synonyms",594,H-171,140,small)
for xa,xb in [(252,310),(520,578)]:
    c.setStrokeColor(ACCENT); c.setLineWidth(1.5); c.line(xa+5,H-179,xb-8,H-179)
    c.line(xb-12,H-175,xb-8,H-179); c.line(xb-12,H-183,xb-8,H-179)
# library table
c.setFillColor(INK); c.setFont("Times-Bold",17); c.drawString(42,H-267,"Libraries and tools")
rows=[
 ("Frontend","React 19 + React DOM","Build interactive views and render the chat UI."),
 ("Language and build","TypeScript 7, Vite 8","Type-check and bundle the frontend; Vite serves local development."),
 ("Styling","Project CSS","Responsive layout, colors, typography, focus states and card styling."),
 ("Backend API","FastAPI, Uvicorn","Define and run the HTTP API."),
 ("Validation","Pydantic 2","Validate request and response shapes, including strict model drafts."),
 ("Model providers","Groq SDK, Anthropic SDK","Provider adapters for configured language models."),
 ("Config and tests","python-dotenv, pytest, HTTPX; Vitest + Testing Library","Load local environment settings and exercise backend/frontend behavior."),
]
colx=[42,155,340]; top=H-289; rh=31
c.setFillColor(PLUM); c.roundRect(42,top-rh,708,rh,5,fill=1,stroke=0)
for x,t in zip(colx,["AREA","LIBRARY","ROLE"]):
    c.setFillColor(colors.white); c.setFont(FONT_B,8); c.drawString(x,top-20,t)
for idx,row in enumerate(rows):
    y=top-rh*(idx+2)
    c.setFillColor(PAPER if idx%2==0 else colors.HexColor("#F6F1F0")); c.rect(42,y,708,rh,fill=1,stroke=0)
    for x,t in zip(colx,row):
        para(t,x,y+24, (103 if x==42 else 175 if x==155 else 398),ParagraphStyle("tbl",parent=body,fontName=FONT_B if x==42 else FONT,fontSize=8.2,leading=10,textColor=INK))
c.showPage()

# Page 6: capabilities, safeguards and start instructions
page_base("Use and boundaries", 6)
title("What the project does and where it draws the line", "A compact product view for reviewers, collaborators and first-time readers.")
rounded(42, H-310, 332, 182, PAPER,RULE,12)
c.setFillColor(PLUM); c.setFont(FONT_B,12); c.drawString(60,H-156,"Product behavior")
items=["Six fixed questions cover cycle tracking, reproductive health visits, prenatal visits, perimenopause, PCOS and cycle-related wellness.","Each tap starts an independent request; there is no free-text box.","Answers include links whose titles and URLs are resolved from the approved source catalog.","A retry control appears after a retryable provider or validation failure."]
yy=H-177
for item in items:
    h1=bullet(item,60,yy,295,fs=8.8); yy-=h1+8
rounded(394, H-310, 356, 182, TINT,TINT,12)
c.setFillColor(PLUM); c.setFont(FONT_B,12); c.drawString(412,H-156,"Evidence and safety")
items=["Retrieval is limited to approved passages for the selected topic.","If retrieval finds no relevant passage, the app declines to answer and does not call the model.","Drafts must match a strict schema, cite supplied passages and pass checks for personalized diagnosis, dosing and treatment advice.","Automatic checks are a backstop; they do not replace human review of health claims."]
yy=H-177
for item in items:
    h1=bullet(item,412,yy,320,fs=8.8); yy-=h1+8
c.setFillColor(INK); c.setFont("Times-Bold",17); c.drawString(42,H-344,"Run it locally")
rounded(42,83,440,125,colors.HexColor("#29252B"),colors.HexColor("#29252B"),12)
cmds=["# Terminal 1: backend",r"cd backend",r"..\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000","", "# Terminal 2: frontend",r"cd frontend","npm run dev"]
yy=H-422
for line in cmds:
    c.setFillColor(colors.HexColor("#EBDDE4") if line.startswith("#") else colors.HexColor("#F8F4F5"))
    c.setFont("Courier-Bold" if line.startswith("#") else "Courier",8.2); c.drawString(58,yy,line); yy-=15
rounded(504,83,246,125,PAPER,RULE,12)
c.setFillColor(PLUM); c.setFont(FONT_B,10); c.drawString(522,184,"Project map")
para("<b>UI:</b> frontend/src<br/><b>Prompt catalog:</b> backend/data/prompts.json<br/><b>Sources:</b> backend/data/sources.json and passages.json<br/><b>Mockups:</b> docs/mockups<br/><b>Setup and run:</b> README.md",522,169,210,ParagraphStyle("map",parent=small,fontSize=8.4,leading=13))
c.setFillColor(MUTED); c.setFont(FONT,7.5)
c.drawString(42,58,"Prepared from the project README, frontend package manifest, backend requirements and API/retrieval implementation; mockup images are from docs/mockups.")
c.save()
print(OUT)
