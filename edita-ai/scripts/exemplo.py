from PIL import Image, ImageDraw, ImageFont, ImageFilter
F="/home/user/Edi-o-de-v-deo-/edita-ai/fontes/"
W,H=1080,1920
import sys
GOLD=tuple(int(sys.argv[1][i:i+2],16) for i in (0,2,4)); OUT=sys.argv[2]; WHITE=(255,255,255); BROWN=(92,59,40)
# fundo neutro quente
bg=Image.new("RGB",(W,H))
d=ImageDraw.Draw(bg)
for y in range(H):
    t=y/H; c=tuple(int(a*(1-t)+b*t) for a,b in zip((74,46,30),(30,18,12)))
    d.line([(0,y),(W,y)],fill=c)
img=bg.convert("RGBA")
txt=Image.new("RGBA",(W,H),(0,0,0,0)); td=ImageDraw.Draw(txt)
pf=ImageFont.truetype(F+"pf3.ttf",104); pfi=ImageFont.truetype(F+"pf2.ttf",104)
cap=ImageFont.truetype(F+"pf3.ttf",64); capi=ImageFont.truetype(F+"pf1.ttf",66)
lab=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf",30)
def runs(draw,y,parts,center=True):
    w=sum(draw.textlength(s,font=f) for s,f,_ in parts)
    x=(W-w)/2
    for s,f,col in parts:
        draw.text((x,y),s,font=f,fill=col); x+=draw.textlength(s,font=f)
# etiqueta espaçada
label="•  D I C A   D E   C Í L I O S"
lw=td.textlength(label,font=lab); td.text(((W-lw)/2,300),label,font=lab,fill=GOLD+(255,))
runs(td,360,[("O erro que faz o",pf,WHITE+(255,))])
runs(td,480,[("cílio ",pf,WHITE+(255,)),("cair",pfi,GOLD+(255,)),(" rápido",pf,WHITE+(255,))])
runs(td,1180,[("a colagem é o ",cap,WHITE+(255,)),("segredo",capi,GOLD+(255,))])
# sombra suave
sh=Image.new("RGBA",(W,H),(0,0,0,0)); sh.paste((0,0,0,115),(0,3),txt.split()[3].point(lambda a:a))
sh=sh.filter(ImageFilter.GaussianBlur(6))
img=Image.alpha_composite(img,sh); img=Image.alpha_composite(img,txt)
# chamada final em mini cartão
cd=ImageDraw.Draw(img)
cd.rounded_rectangle((190,1500,890,1640),radius=28,fill=(20,20,20,235),outline=(255,255,255,200),width=2)
f2=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",40)
f3=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf",28)
t1="Garanta sua vaga no link da bio"; cd.text(((W-cd.textlength(t1,font=f2))/2,1530),t1,font=f2,fill=WHITE)
t2="@thaisalmeidaabeauty"; cd.text(((W-cd.textlength(t2,font=f3))/2,1588),t2,font=f3,fill=GOLD)
img.convert("RGB").save(OUT)
