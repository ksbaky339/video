import numpy as np, subprocess, math, textwrap, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H,FPS=1280,720,12
FN='/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'
F=ImageFont.truetype(FN%'',30); B=ImageFont.truetype(FN%'-Bold',54)
Y=(255,196,90); INK=(8,10,24); SKIN=(224,172,130)
SC=[(25,'street',"Rumah itu sudah kosong tiga tahun. Listriknya sudah diputus. Tapi setiap jam dua belas malam, lampunya menyala."),
(35,'peek',"Raka sudah mencatatnya selama sebelas malam. Tidak pernah terlambat, tidak pernah terlewat. Ibunya bilang itu cuma pantulan lampu jalan. Masalahnya, lampu jalan di sana sudah lama mati."),
(35,'shadow',"Di malam kedua belas, ada yang baru. Sebuah bayangan. Bungkuk, pelan, dan berhenti tepat di tengah jendela. Lalu bayangan itu melambaikan tangan. Kepada Raka."),
(40,'cross',"Besoknya, Raka tidak menunggu di kamar. Kakinya gemetar, tapi rasa penasarannya lebih besar. Pintu depan tidak terkunci. Dari dalam tercium bau yang aneh untuk rumah kosong: teh hangat."),
(45,'old',"Di sana duduk seorang kakek. Namanya Pak Wiryo, pemilik lama rumah ini. Setiap malam ia datang diam-diam dari panti di ujung kota. | Kakek: “Dulu istri saya selalu menyalakan lampu kalau saya pulang larut. Sekarang giliran saya. Siapa tahu dia mencari jalan pulang.”"),
(35,'tea',"Raka tidak tahu harus berkata apa. Jadi ia duduk saja. Malam itu, untuk pertama kalinya dalam tiga tahun, cangkir kedua tidak dibiarkan dingin."),
(35,'end',"Sekarang, setiap jam dua belas, bukan hanya satu lampu yang menyala. Sebab kadang, orang yang kesepian tidak butuh dikasihani. Ia hanya butuh tahu ada yang melihat cahayanya.")]
def person(d,x,y,s,shirt,old=False,sit=False,wave_=None,step=0):
    def E(a,b,c,e,f): d.ellipse([x+a*s,y+b*s,x+c*s,y+e*s],fill=f)
    def L(p,f,w): d.line([(x+a*s,y+b*s) for a,b in p],fill=f,width=max(1,int(w*s)),joint='curve')
    leg=math.sin(step)*18
    if sit: L([(0,-55),(45,-50),(48,0)],INK,20)
    else: L([(-10,-60),(-12-leg,0)],INK,18); L([(10,-60),(12+leg,0)],INK,18)
    d.rounded_rectangle([x-28*s,y-135*s,x+28*s,y-50*s],int(20*s),fill=shirt)
    if wave_ is None: L([(-24,-120),(-36,-75)],shirt,14)
    else: L([(-24,-120),(-55,-135),(-62+wave_*18,-175)],shirt,14)
    L([(24,-120),(36,-75)],shirt,14)
    E(-32,-200,32,-132,(215,215,220) if old else (40,28,25)); E(-27,-190,27,-134,SKIN)
    for k in (-10,10): E(k-4,-166,k+4,-158,INK)
    if old: L([(-12,-147),(12,-147)],(225,225,230),6)
def sky():
    g=np.linspace(0,1,H)[:,None,None]
    im=Image.fromarray(np.repeat((np.array([8,12,38])*(1-g)+np.array([40,52,100])*g),W,1).astype(np.uint8))
    d=ImageDraw.Draw(im); r=np.random.default_rng(3)
    for a,b in r.uniform([0,0],[W,330],(180,2)): d.point((a,b),fill=(200,210,240))
    d.ellipse([1080,60,1170,150],fill=(235,238,220)); d.rectangle([0,560,W,H],fill=(16,20,40))
    return im
SKY=sky()
def house(d,x,y,lit,s=1,door=False):
    R=lambda a,b,c,e,f:d.rectangle([x+a*s,y+b*s,x+c*s,y+e*s],fill=f)
    d.polygon([(x-30*s,y),(x+210*s,y-150*s),(x+450*s,y)],fill=(12,14,30))
    R(0,0,420,260,(24,28,54)); R(60,60,190,170,Y if lit else (10,12,26))
    R(122,60,128,170,(24,28,54)); R(60,112,190,118,(24,28,54))
    R(280,90,360,260,(10,12,24))
    if door: R(345,92,358,258,Y)
def room(lamp=True,t=0):
    im=Image.new('RGB',(W,H),(62,42,40)); d=ImageDraw.Draw(im)
    d.rectangle([0,560,W,H],fill=(40,26,24))
    d.rectangle([90,90,400,330],fill=(14,20,50)); d.line([245,90,245,330],fill=(90,60,45),width=12)
    d.rectangle([520,110,720,290],fill=(150,110,70)); d.rectangle([534,124,706,276],fill=(214,190,150))
    for x,c in ((585,(90,70,60)),(655,(140,60,60))):
        d.ellipse([x-24,150,x+24,200],fill=SKIN); d.rounded_rectangle([x-35,200,x+35,276],20,fill=c)
    return im
def table(d,t,cups=True):
    d.rectangle([460,470,820,495],fill=(120,78,45))
    for x in (490,780): d.rectangle([x,495,x+20,600],fill=(90,58,34))
    f=math.sin(t*9)*3
    d.ellipse([620,370,660,470],fill=(150,105,50)); d.ellipse([627+f,335,653-f,400],fill=(255,225,140))
    for x in (530,740):
        d.rounded_rectangle([x-24,438,x+24,470],8,fill=(225,225,215))
        for k in range(14):
            h=k*5; d.ellipse([x+math.sin(h*.09+t*2)*9-3,425-h,x+math.sin(h*.09+t*2)*9+3,431-h],fill=(175,150,140))
def glow(im,x,y,r,a):
    g=Image.new('L',(W//8,H//8),0); ImageDraw.Draw(g).ellipse([(x-r)/8,(y-r)/8,(x+r)/8,(y+r)/8],fill=int(a))
    g=g.filter(ImageFilter.GaussianBlur(r/20)).resize((W,H))
    return ImageChops.add(im,Image.composite(Image.new('RGB',(W,H),Y),Image.new('RGB',(W,H)),g))
def frame(k,t,p):
    if k in('street','shadow','cross','end'):
        im=SKY.copy(); d=ImageDraw.Draw(im)
    if k=='street':
        house(d,430,300,p>.3); d.rectangle([180,260,192,600],fill=INK); d.ellipse([165,240,207,270],fill=(45,48,60))
        if p>.3: im=glow(im,555,415,190,110)
        ImageDraw.Draw(im).text((1000,200),"23.59" if p<=.3 else "00.00",font=B,fill=Y)
    elif k=='peek':
        im=Image.new('RGB',(W,H),(30,34,66)); d=ImageDraw.Draw(im)
        d.rectangle([600,80,1150,450],fill=(14,20,48)); house(d,700,250,True,.7); d.rectangle([600,450,1150,640],fill=(30,34,66))
        for a in (560,1110): d.polygon([(a,60),(a+90,60),(a+60+math.sin(t)*8,480),(a,480)],fill=(95,55,90))
        person(d,370,650,2.2,(70,130,170),sit=True)
        d.rectangle([420,500,560,590],fill=(235,230,210))
        for i in range(min(11,int(p*14))): d.line([435+i*10,520,435+i*10,550],fill=INK,width=3)
        d.line([470+p*60,560,500+p*60,510],fill=Y,width=8)
    elif k=='shadow':
        house(d,220,260,True,2)
        z=min(1,p/.45); x=300+z*170
        w=math.sin(t*5) if p>.65 else None
        lay=im.copy(); person(ImageDraw.Draw(lay),x,640,1.5,(45,28,20),wave_=w)
        ld=ImageDraw.Draw(lay)
        ld.ellipse([x-48,335,x+48,452],fill=(45,28,20))
        box=(340,380,600,600); im.paste(lay.crop(box),box[:2])
        d=ImageDraw.Draw(im); d.rectangle([464,380,476,600],fill=(24,28,54)); d.rectangle([340,484,600,496],fill=(24,28,54))
        im=glow(im,470,490,330,70)
    elif k=='cross':
        house(d,720,300,True,1,door=p>.55); x=120+min(1,p/.75)*870
        for i in range(12): d.rectangle([520+i*14,490,526+i*14,590],fill=(100,60,45))
        d.polygon([(x+30,510),(x+260,450),(x+260,600)],fill=(90,85,80))
        person(d,x,620,1,(70,130,170),step=t*6 if p<.75 else 0)
        if p>.75: im=glow(im,1070,480,150,120)
    elif k in('old','tea'):
        im=room(); d=ImageDraw.Draw(im)
        person(d,890,590,1.7,(120,95,70),old=True,sit=False)
        if k=='tea' or p>.6: person(d,330,600,1.45,(70,130,170),sit=False)
        else: person(d,100+min(1,p*4)*120,620,1.45,(70,130,170),step=t*5 if p<.25 else 0)
        table(d,t); im=glow(im,640,390,330,65)
    else:
        for i in range(5):
            x=30+i*255; on=p>.08+i*.13
            house(d,x,400,on or i==2,.5)
        for i in range(5):
            if p>.08+i*.13 or i==2: im=glow(im,92+i*255,458,90,120)
        d=ImageDraw.Draw(im); person(d,540,660,.8,(70,130,170),wave_=math.sin(t*4)); person(d,700,660,.95,(120,95,70),old=True,wave_=math.sin(t*4+1))
    return im
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(FPS),'-i','-','-r','24','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','v.mp4'],stdin=subprocess.PIPE)
for dur,k,text in SC:
    parts=[]
    for seg in text.split('|'):
        cur=''
        for w in seg.split():
            cur=(cur+' '+w).strip()
            if cur[-1] in '.?!:”' and len(cur)>25 or len(cur)>85: parts.append(cur); cur=''
        if cur: parts.append(cur)
    cum=np.cumsum([len(a)+15 for a in parts]); cum=cum/cum[-1]
    n=dur*FPS
    for i in range(n):
        q=i/n; im=frame(k,i/FPS,q)
        z=1+.06*q; cw,ch=W/z,H/z
        im=im.resize((W,H),Image.BILINEAR,box=((W-cw)/2,(H-ch)/2,(W+cw)/2,(H+ch)/2))
        d=ImageDraw.Draw(im)
        lines=textwrap.wrap(parts[int(np.searchsorted(cum,q,'right'))],60)
        for j,l in enumerate(lines):
            d.text((W/2,690-(len(lines)-1-j)*40),l,font=F,anchor='ms',fill='white',stroke_width=3,stroke_fill='black')
        f=min(1,i/10,(n-i)/10)
        if f<1: im=Image.eval(im,lambda v:int(v*f))
        p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait()==0
# musik
R=22050; out=[]
for dur,k,_ in SC:
    tense=k in('shadow','cross'); warm=k in('old','tea','end')
    notes=[220,233,330,311] if tense else [262,330,392,494,440,392] if warm else [220,262,330,262]
    a=np.zeros(dur*R); step=1.0 if tense else .8
    for i in range(int(dur/step)):
        s=int(i*step*R); t=np.arange(min(3*R,len(a)-s))/R
        fr=notes[i%len(notes)]
        a[s:s+len(t)]+=.2*(np.sin(2*np.pi*fr*t)+.3*np.sin(4*np.pi*fr*t))*np.exp(-2*t)*np.minimum(1,t*100)
    t=np.arange(len(a))/R; a+=.05*np.sin(2*np.pi*(55 if tense else 110)*t)
    a*=np.minimum(1,np.minimum(t,dur-t)); out.append(a)
a=(np.clip(np.concatenate(out),-1,1)*30000).astype(np.int16)
w=wave.open('m.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes(a.tobytes()); w.close()
subprocess.run('ffmpeg -y -loglevel error -i v.mp4 -i m.wav -c:v copy -c:a aac -movflags +faststart lampu_di_rumah_kosong_720p.mp4',shell=True,check=True)
