# -*- coding: utf-8 -*-
import json, pymupdf as fitz

data=json.load(open("manifest.json"))
manifest=data["manifest"]; PAGE_H=data["page_h"]

def to_rect(w):
    x0=w["x"]; yb=w["y"]
    return fitz.Rect(x0, PAGE_H-(yb+w["h"]), x0+w["w"], PAGE_H-yb)

for fn, widgets in manifest.items():
    doc=fitz.open(fn+"_base.pdf")
    n=0
    for w in widgets:
        page=doc[w["page"]-1]; kind=w["kind"]; rect=to_rect(w); n+=1
        wd=fitz.Widget(); wd.rect=rect
        wd.fill_color=(1,1,1); wd.border_color=(0.8,0.8,0.8); wd.border_width=0.5
        wd.text_font="DejaVuSans"
        if kind=="text":
            wd.field_type=fitz.PDF_WIDGET_TYPE_TEXT
            wd.field_name=w.get("name") or ("t_%d"%n)
            wd.text_fontsize=w.get("fs",9)
        elif kind=="combo":
            wd.field_type=fitz.PDF_WIDGET_TYPE_COMBOBOX
            wd.field_name="c_%d"%n
            wd.choice_values=list(w["opts"]); wd.field_flags=0
            wd.text_fontsize=w.get("fs",8)
        elif kind=="radio":
            wd.field_type=fitz.PDF_WIDGET_TYPE_COMBOBOX
            wd.field_name="yn_%d"%n
            wd.choice_values=["Yes / Tak","No / Nie"]; wd.field_flags=0
            wd.text_fontsize=8
        page.add_widget(wd)
    doc.save(fn+".pdf", deflate=True, garbage=3); doc.close()
    print("widgets added ->", fn+".pdf")
