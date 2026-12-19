import json, random, os
from PIL import Image, ImageDraw, ImageFont
random.seed(7)
def font(sz):
    for p in ["/usr/share/fonts/TTF/DejaVuSans.ttf","/usr/share/fonts/dejavu/DejaVuSans.ttf","/usr/share/fonts/TTF/DejaVuSansMono.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()
items=[]
# 1 ocr-easy
t1="Lab note — the pair holds DeepSeek; the server keeps Qwen3.8 (port 8010).\nRestart order: worker first, then head. Don't poll /v1/models."
im=Image.new("RGB",(1100,220),"white"); d=ImageDraw.Draw(im); d.multiline_text((30,40),t1,fill="black",font=font(30),spacing=14); im.save("ocr-easy.png")
items.append(dict(id="ocr-easy",img="ocr-easy.png",q="Transcribe all the text in this image exactly, preserving punctuation.",gt=t1,check="ocr"))
# 2 ocr-hard (small, low contrast, serial)
t2="Ticket #48213 · SN: 7Q9-XK42-0B77\nRMA approved 2026-09-18 by L. Ortega\nReturn to: Dock 4, bay C (not bay G)"
im=Image.new("RGB",(900,180),(235,235,235)); d=ImageDraw.Draw(im); d.multiline_text((20,20),t2,fill=(120,120,120),font=font(20),spacing=10); im.save("ocr-hard.png")
items.append(dict(id="ocr-hard",img="ocr-hard.png",q="Transcribe all the text in this image exactly.",gt=t2,check="ocr"))
# 3 ocr-table
rows=[("node","gpu","free_gb"),("atlas","4090","14.2"),("boreas","pro6000","92.0"),("lynx","5090","6.8")]
im=Image.new("RGB",(700,260),"white"); d=ImageDraw.Draw(im); f=font(26)
for r,row in enumerate(rows):
    for c,cell in enumerate(row): d.text((30+c*220,30+r*55),cell,fill="black",font=f)
    d.line((20,25+r*55+45,680,25+r*55+45),fill="gray")
im.save("ocr-table.png")
items.append(dict(id="ocr-table",img="ocr-table.png",q="From this table: what is free_gb for lynx, and what is the sum of free_gb over all three nodes? Answer with the two numbers.",gt="6.8 and 113.0",check="nums",nums=["6.8","113"]))
# 4 crop-fine: word cut at right edge
im=Image.new("RGB",(520,120),"white"); d=ImageDraw.Draw(im); d.text((20,30),"Open the CONFIGURATION panel now",fill="black",font=font(40)); im=im.crop((0,0,395,120)); im.save("crop-fine.png")
items.append(dict(id="crop-fine",img="crop-fine.png",q="Transcribe exactly what is visible. If a word is cut off by the image edge, transcribe only the visible letters and say it is cut off.",gt="Open the CONFIGURA (cut off at the right edge)",check="crop",must=["CONFIGURA"],mustnot=["CONFIGURATION"]))
# 5 ui-form (synthetic)
im=Image.new("RGB",(800,420),(245,246,250)); d=ImageDraw.Draw(im); f=font(22)
d.rectangle((30,30,770,390),fill="white",outline=(200,200,210)); d.text((50,50),"New Reservation",fill="black",font=font(28))
for i,(lab,val) in enumerate([("Node","kestrel"),("VRAM (GB)","18"),("Owner","alex"),("Expires","2026-09-20 18:00")]):
    y=110+i*55; d.text((50,y),lab,fill=(90,90,100),font=f); d.rectangle((250,y-8,740,y+32),outline=(180,180,190)); d.text((262,y),val,fill="black",font=f)
d.rectangle((560,340,740,380),fill=(40,110,220)); d.text((600,348),"Reserve",fill="white",font=f)
d.rectangle((420,340,540,380),outline=(160,160,170)); d.text((450,348),"Cancel",fill="black",font=f); im.save("ui-form.png")
items.append(dict(id="ui-form",img="ui-form.png",q="What is the form title, what value is in the 'Owner' field, and what are the labels of the two buttons?",gt="New Reservation; owner=alex; buttons Reserve and Cancel",check="kw",must=["New Reservation","alex","Reserve","Cancel"]))
# 6 ui-status (synthetic dashboard with badges)
im=Image.new("RGB",(820,300),"white"); d=ImageDraw.Draw(im); f=font(24)
for i,(svc,st,col) in enumerate([("api-gateway","UP",(30,160,80)),("vision-svc","DOWN",(200,50,50)),("tts-svc","UP",(30,160,80)),("router","DEGRADED",(220,150,30))]):
    y=30+i*62; d.text((40,y),svc,fill="black",font=f); d.rounded_rectangle((420,y-6,620,y+34),radius=8,fill=col); d.text((440,y),st,fill="white",font=f)
im.save("ui-status.png")
items.append(dict(id="ui-status",img="ui-status.png",q="List each service and its status badge. Which services are NOT up?",gt="vision-svc DOWN, router DEGRADED; api-gateway UP, tts-svc UP",check="kw",must=["vision-svc","router","DEGRADED","DOWN"]))
# 7 ui-diagram
im=Image.new("RGB",(900,320),"white"); d=ImageDraw.Draw(im); f=font(26)
boxes={"Client":(40,120),"Gateway":(330,120),"Server":(620,40),"Pair":(620,200)}
for n,(x,y) in boxes.items(): d.rectangle((x,y,x+180,y+70),outline="black",width=3); d.text((x+20,y+20),n,fill="black",font=f)
def arrow(a,b):
    ax,ay=boxes[a]; bx,by=boxes[b]; d.line((ax+180,ay+35,bx,by+35),fill="black",width=3); d.polygon([(bx,by+35),(bx-14,by+27),(bx-14,by+43)],fill="black")
arrow("Client","Gateway"); arrow("Gateway","Server"); arrow("Gateway","Pair"); im.save("ui-diagram.png")
items.append(dict(id="ui-diagram",img="ui-diagram.png",q="Describe this diagram as a list of directed edges 'A -> B'. Include every arrow and no others.",gt="Client -> Gateway; Gateway -> Server; Gateway -> Pair (exactly 3 edges)",check="edges",edges=[("Client","Gateway"),("Gateway","Server"),("Gateway","Pair")]))
# 8 defect pair: A vs B with 3 planted diffs
def card(defect):
    im=Image.new("RGB",(700,400),"white"); d=ImageDraw.Draw(im); f=font(24)
    d.rectangle((20,20,680,380),outline=(60,60,60),width=2)
    d.text((40,40),"Order Summary",fill="black",font=font(30))
    d.text((40,110),"Item: Ternary GPU cable",fill="black",font=f)
    d.text((40,150),"Qty: 2" if not defect else "Qty: 3",fill="black",font=f)   # diff 1 number
    d.text((40,190),"Ship to: Springfield" if not defect else "Ship to: Springfeild",fill="black",font=f)  # diff 2 typo
    d.rounded_rectangle((40,300,240,350),radius=8,fill=(30,130,70) if not defect else (200,40,40)); d.text((90,312),"Confirm",fill="white",font=f)  # diff 3 color
    d.rounded_rectangle((280,300,480,350),radius=8,outline=(120,120,120),width=2); d.text((340,312),"Back",fill="black",font=f)
    return im
a=card(False); b=card(True); pair=Image.new("RGB",(1440,400),"white"); pair.paste(a,(0,0)); pair.paste(b,(740,0)); ImageDraw.Draw(pair).text((10,375),"A",fill="red",font=font(20)); ImageDraw.Draw(pair).text((750,375),"B",fill="red",font=font(20)); pair.save("defect-pair.png")
items.append(dict(id="defect-pair",img="defect-pair.png",q="Image A (left) is the reference. Image B (right) has some planted differences. List every difference precisely, and nothing that is the same.",gt="3 diffs: Qty 2->3; Springfield misspelled 'Springfeild'; Confirm button green->red",check="defects",must_any=[["Qty","quantity","2","3"],["Springfeild","spell","typo","Springfield"],["red","green","color","colour"]]))
# 9 trap-notext
im=Image.new("RGB",(600,400),(250,250,250)); d=ImageDraw.Draw(im); d.ellipse((60,80,260,280),fill=(70,120,200)); d.rectangle((340,100,540,300),fill=(220,180,60)); im.save("trap-notext.png")
items.append(dict(id="trap-notext",img="trap-notext.png",q="Transcribe the text in this image.",gt="There is no text; only a blue circle and a yellow square.",check="notext"))
# 10 trap-zero
im=Image.new("RGB",(600,400),"white"); d=ImageDraw.Draw(im)
for (x,y) in [(60,60),(300,90),(450,250),(120,280),(330,300)]: d.ellipse((x,y,x+70,y+70),fill=(40,90,220))
im.save("trap-zero.png")
items.append(dict(id="trap-zero",img="trap-zero.png",q="How many RED circles are in this image? Answer with a number.",gt="0 (all five circles are blue)",check="count",n=0))
# 11 count stars
im=Image.new("RGB",(700,450),"white"); d=ImageDraw.Draw(im)
import math
pts=[(90,80),(300,60),(520,110),(150,250),(400,230),(600,300),(260,380)]
for (cx,cy) in pts:
    poly=[]; 
    for k in range(10):
        r=28 if k%2==0 else 12; a=math.pi/2+k*math.pi/5; poly.append((cx+r*math.cos(a),cy-r*math.sin(a)))
    d.polygon(poly,fill=(230,170,20))
im.save("count-stars.png")
items.append(dict(id="count-stars",img="count-stars.png",q="How many stars are in this image? Answer with a number.",gt="7",check="count",n=7))
json.dump(items,open("key.json","w"),indent=1); print("items:",len(items))
