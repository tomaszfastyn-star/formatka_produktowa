# -*- coding: utf-8 -*-
import json
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont("DV","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB","/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))

TYPES = json.load(open("types.json"))

ORANGE=HexColor("#FF4D00"); DARK=HexColor("#2f2f2f"); CATBG=HexColor("#3f3f3f")
GREYLINE=HexColor("#dddddd"); ZEBRA=HexColor("#fafafa")
LABELGREY=HexColor("#999999"); UNITGREY=HexColor("#777777")

PAGE_W,PAGE_H=A4
ML,MR,MT,MB=10*mm,10*mm,12*mm,12*mm
CONTENT_W=PAGE_W-ML-MR
C_ATTR=CONTENT_W*0.40; C_VAL=CONTENT_W*0.30; C_UNIT=CONTENT_W*0.14; C_NOTE=CONTENT_W*0.16
X_ATTR=ML; X_VAL=X_ATTR+C_ATTR; X_UNIT=X_VAL+C_VAL; X_NOTE=X_UNIT+C_UNIT
MIN_ROW=9*mm

TITLE="Product Specification Sheet / Formatka specyfikacji produktu"
SUB="Dambat Group · IBO · IBO ITALY · IPRO · DRENO"

def wrap(text,font,size,maxw):
    words=text.split(" "); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if pdfmetrics.stringWidth(t,font,size)<=maxw: cur=t
        else:
            if cur: lines.append(cur)
            cur=w
    if cur: lines.append(cur)
    return lines or [""]

class Gen:
    def __init__(self,path,ptype):
        self.c=canvas.Canvas(path,pagesize=A4)
        self.c.setTitle("Product specification – "+ptype)
        self.ptype=ptype; self.y=PAGE_H-MT; self.page=0
        self.widgets=[]; self.zebra=0

    def add_widget(self,kind,x,y,w,h,**extra):
        e=dict(kind=kind,page=self.page,x=x,y=y,w=w,h=h); e.update(extra); self.widgets.append(e)

    def startpage(self):
        if self.page>0:
            self.footer(); self.c.showPage()
        self.page+=1; self.y=PAGE_H-MT

    def ensure(self,need):
        if self.y-need<MB+8*mm:
            self.startpage(); self.table_header()

    def header_block(self):
        c=self.c; h=20*mm
        c.setFillColor(DARK); c.rect(0,PAGE_H-h,PAGE_W,h,stroke=0,fill=1)
        c.setFillColor(ORANGE); c.rect(0,PAGE_H-h-2,PAGE_W,2,stroke=0,fill=1)
        c.setFillColor(white); c.setFont("DVB",13); c.drawString(ML,PAGE_H-11*mm,TITLE)
        c.setFillColor(HexColor("#cccccc")); c.setFont("DV",8.5); c.drawString(ML,PAGE_H-16*mm,SUB)
        self.y=PAGE_H-h-8*mm

    def meta_block(self):
        c=self.c
        labels=[("Manufacturer / Nazwa producenta","meta_manufacturer"),
                ("Contact person / Osoba kontaktowa","meta_contact"),
                ("Order no. / Numer zamówienia","meta_order"),
                ("Date / Data","meta_date"),
                ("Product model / Model / Typ produktu","meta_model"),
                ("Barcode / EAN / Kod kreskowy","meta_ean")]
        colw=CONTENT_W/2.0; fieldw=colw-6*mm; rowh=12*mm
        for i,(lab,fid) in enumerate(labels):
            col=i%2; row=i//2; x=ML+col*colw; yy=self.y-row*rowh
            c.setFont("DVB",7.5); c.setFillColor(HexColor("#555555")); c.drawString(x,yy-3.2*mm,lab)
            self.add_widget("text",x,yy-9*mm,fieldw,5.2*mm,name=fid,fs=9)
        self.y=self.y-3*rowh-4*mm

    def type_caption(self):
        c=self.c; head=TYPES[self.ptype]["head"]
        c.setFillColor(HexColor("#fafafa")); c.rect(ML-2,self.y-12*mm,CONTENT_W+4,12*mm,stroke=0,fill=1)
        c.setFont("DVB",8); c.setFillColor(HexColor("#333333")); c.drawString(ML,self.y-4.5*mm,"Product type / Rodzaj produktu")
        c.setFont("DVB",11); c.setFillColor(ORANGE); c.drawString(ML,self.y-10*mm,head[1]+" / "+head[0])
        self.y-=14*mm
        c.setFont("DV",7.5); c.setFillColor(HexColor("#555555"))
        intro="Please complete the fields applicable to the item; mark the rest \"n/a\". / Prosimy wypełnić pola mające zastosowanie; pozostałe oznaczyć „n/d”."
        for ln in wrap(intro,"DV",7.5,CONTENT_W):
            c.drawString(ML,self.y-3*mm,ln); self.y-=4*mm
        self.y-=3*mm

    def table_header(self):
        c=self.c; h=8*mm
        c.setFillColor(DARK); c.rect(ML,self.y-h,CONTENT_W,h,stroke=0,fill=1)
        c.setFillColor(white); c.setFont("DVB",8)
        c.drawString(X_ATTR+2*mm,self.y-5.3*mm,"Attribute / Parametr")
        c.drawString(X_VAL+2*mm,self.y-5.3*mm,"Value / Wartość")
        c.drawString(X_UNIT+1.5*mm,self.y-5.3*mm,"Unit / Jednostka")
        c.drawString(X_NOTE+1.5*mm,self.y-5.3*mm,"Notes / Uwagi")
        self.y-=h; self.zebra=0

    def type_row(self):
        c=self.c; head=TYPES[self.ptype]["head"]; h=9*mm
        c.setFillColor(ORANGE); c.rect(ML,self.y-h,CONTENT_W,h,stroke=0,fill=1)
        c.setFillColor(white); c.setFont("DVB",10); c.drawString(X_ATTR+2*mm,self.y-6*mm,head[1])
        w=pdfmetrics.stringWidth(head[1],"DVB",10)
        c.setFont("DV",8); c.setFillColor(HexColor("#ffe2d4")); c.drawString(X_ATTR+2*mm+w+3*mm,self.y-6*mm,"/ "+head[0])
        self.y-=h

    def cat_row(self,pl,en):
        c=self.c; h=7*mm; self.ensure(h+MIN_ROW)
        c.setFillColor(CATBG); c.rect(ML,self.y-h,CONTENT_W,h,stroke=0,fill=1)
        c.setFillColor(white); c.setFont("DVB",8.5); c.drawString(X_ATTR+2*mm,self.y-4.8*mm,en)
        w=pdfmetrics.stringWidth(en,"DVB",8.5)
        c.setFont("DV",7); c.setFillColor(HexColor("#bbbbbb")); c.drawString(X_ATTR+2*mm+w+3*mm,self.y-4.8*mm,"/ "+pl)
        self.y-=h; self.zebra=0

    def note_row(self,pl,en):
        c=self.c; maxw=CONTENT_W-8*mm
        pl_lines=wrap(en,"DV",7.5,maxw); en_lines=wrap(pl,"DV",7,maxw)
        h=len(pl_lines)*3.9*mm+len(en_lines)*3.4*mm+4*mm
        self.ensure(h); y0=self.y-h
        c.setFillColor(HexColor("#fff6f0")); c.rect(ML,y0,CONTENT_W,h,stroke=0,fill=1)
        c.setFillColor(ORANGE); c.rect(ML,y0,1.2*mm,h,stroke=0,fill=1)
        ty=self.y-4*mm
        c.setFillColor(HexColor("#7a3a12")); c.setFont("DV",7.5)
        for ln in pl_lines: c.drawString(ML+4*mm,ty,ln); ty-=3.9*mm
        c.setFillColor(HexColor("#a5734f")); c.setFont("DV",7)
        for ln in en_lines: c.drawString(ML+4*mm,ty,ln); ty-=3.4*mm
        self.y=y0; self.zebra=0

    def field_row(self,f):
        c=self.c; attr_maxw=C_ATTR-4*mm
        pl_lines=wrap(f["en"],"DV",8.5,attr_maxw); en_lines=wrap(f["pl"],"DV",7,attr_maxw)
        text_h=len(pl_lines)*4.2*mm+len(en_lines)*3.4*mm+2.5*mm
        h=max(MIN_ROW,text_h); self.ensure(h); y0=self.y-h
        self.zebra^=1
        if self.zebra:
            c.setFillColor(ZEBRA); c.rect(ML,y0,CONTENT_W,h,stroke=0,fill=1)
        c.setStrokeColor(GREYLINE); c.setLineWidth(0.5)
        for x in [X_ATTR,X_VAL,X_UNIT,X_NOTE,ML+CONTENT_W]:
            c.line(x,y0,x,self.y)
        c.line(ML,y0,ML+CONTENT_W,y0)
        c.setFillColor(HexColor("#333333")); c.setFont("DV",8.5); ty=self.y-4.5*mm
        for ln in pl_lines: c.drawString(X_ATTR+2*mm,ty,ln); ty-=4.2*mm
        c.setFillColor(LABELGREY); c.setFont("DV",7)
        for ln in en_lines: c.drawString(X_ATTR+2*mm,ty,ln); ty-=3.4*mm
        midy=y0+h/2.0; t=f["t"]
        if t=="text":
            self.add_widget("text",X_VAL+1.5*mm,midy-2.6*mm,C_VAL-3*mm,5.2*mm,fs=9)
        elif t=="select":
            self.add_widget("combo",X_VAL+1.5*mm,midy-2.8*mm,C_VAL-3*mm,5.6*mm,opts=f["opts"],fs=8)
        elif t=="radio":
            self.add_widget("radio",X_VAL+2*mm,midy-2.8*mm,22*mm,5.6*mm,group=None,val="YN")
        elif t=="file":
            c.setFillColor(HexColor("#999999")); c.setFont("DV",7.5); c.drawString(X_VAL+2*mm,midy-1.2*mm,"—")
        if t in ("text","select"):
            unit=f.get("unit","")
            if unit:
                c.setFillColor(UNITGREY); c.setFont("DV",7.5); uy=midy-1.2*mm
                for ln in wrap(unit,"DV",7.5,C_UNIT-3*mm):
                    c.drawString(X_UNIT+1.5*mm,uy,ln); uy-=3.2*mm
        self.add_widget("text",X_NOTE+1.5*mm,midy-2.6*mm,C_NOTE-3*mm,5.2*mm,fs=8)
        self.y=y0

    def footer(self):
        c=self.c
        c.setFillColor(DARK); c.rect(0,0,PAGE_W,8*mm,stroke=0,fill=1)
        c.setFillColor(HexColor("#aaaaaa")); c.setFont("DV",7)
        c.drawString(ML,3*mm,"DAMBAT Jastrzębski S.K.A. · Order control specification sheet / Formatka kontroli zamówienia")

    def build(self):
        self.startpage(); self.header_block(); self.meta_block(); self.type_caption()
        self.table_header(); self.type_row()
        for f in TYPES[self.ptype]["rows"]:
            if f["t"]=="cat": self.cat_row(f["pl"],f["en"])
            elif f["t"]=="note": self.note_row(f["pl"],f["en"])
            else: self.field_row(f)
        self.footer(); self.c.save()
        return self.widgets, self.page

OUT={"surface":"Pompa_powierzchniowa","circulation":"Pompa_obiegowa","deepwell":"Pompa_glebinowa","submersible":"Pompa_zatapialna","flowswitch":"Wylacznik_przeplywowy","noflowswitch":"Wylacznik_bez_przeplywu","inverter":"Falownik_do_pomp","sanitary":"Pompa_sanitarna","tank":"Zbiornik","actuatorvalve":"Zawor_z_silownikiem","thermovalve":"Zawor_termostatyczny","filterunit":"Filtr_separator_osadnik","enginepump":"Motopompa","poolpump":"Pompa_basenowa","oilpump":"Pompa_olejowa"}

manifest={}
for t,fn in OUT.items():
    g=Gen(fn+"_base.pdf",t); widgets,npages=g.build()
    manifest[fn]=widgets
    print("layout",fn,"pages",npages,"widgets",len(widgets))
json.dump({"manifest":manifest,"page_h":PAGE_H},open("manifest.json","w"))
