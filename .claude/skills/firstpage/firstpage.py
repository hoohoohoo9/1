#!/usr/bin/env python3
"""Put a photo on the GFX100RF screen of the fixed cover picture.
usage: firstpage.py PHOTO OUT.jpg [--camera CAMERA_PHOTO] [--ui] [--place "DOLOMITES"] [--focus X Y]   (X Y 0..1: centre of the crop, default .5 .5)
Portrait photos are turned 90 degrees clockwise so they fill the landscape screen."""
import sys,os,cv2,numpy as np
from PIL import Image,ImageOps,ImageDraw,ImageFont
args=sys.argv[1:];fx=fy=.5
if '--focus' in args:
    i=args.index('--focus');fx,fy=float(args[i+1]),float(args[i+2]);del args[i:i+3]
blend='--plain' not in args   # chosen look: blended
if not blend: args.remove('--plain')
ui='--ui' in args
if ui: args.remove('--ui')
camera=''
if '--camera' in args:
    i=args.index('--camera');camera=args[i+1];del args[i:i+2]
GAIN=.95;REF=1.0
if '--ref' in args:
    i=args.index('--ref');REF=float(args[i+1]);del args[i:i+2]
place=''
if '--place' in args:
    i=args.index('--place');place=args[i+1].upper();del args[i:i+2]
photo,out=args[:2]
HERE=os.path.dirname(os.path.abspath(__file__));CLEAN=os.path.join(HERE,'clean.png')
def make_clean(path):
    """The user's camera photo with its printed text removed (text is redrawn centred later)."""
    t=np.asarray(ImageOps.exif_transpose(Image.open(path)).convert('RGB'))
    if t.shape[:2]!=(4080,3060): sys.exit(f'camera photo must be the original 3060x4080, got {t.shape[1]}x{t.shape[0]}')
    f=t.astype('f4');g=t.max(2);m=np.zeros(g.shape,'u1');m[1100:1320,1300:1800]=g[1100:1320,1300:1800]<135
    m=cv2.dilate(m,np.ones((13,13)));ok=(1-m).astype('f4');Y,X=slice(1000,1420),slice(1200,1900)
    b=cv2.GaussianBlur(f[Y,X]*ok[Y,X][...,None],(0,0),16)/cv2.GaussianBlur(ok[Y,X],(0,0),16)[...,None]
    q=f[560:980,1200:1900];k=np.maximum(cv2.GaussianBlur(m[Y,X].astype('f4'),(0,0),2),m[Y,X])[...,None]
    f[Y,X]=f[Y,X]*(1-k)+(b+q-cv2.GaussianBlur(q,(0,0),16))*k
    Image.fromarray(f.clip(0,255).astype('u1')).save(CLEAN)
if camera: make_clean(camera)
if not os.path.exists(CLEAN): sys.exit('No camera photo here yet: ask the user for it, then add --camera FILE')
tpl=Image.open(CLEAN).convert('RGB')
def red_rf(T,col=(166,36,31)):
    """The camera's own red RF is nearly black in the photo: redraw it in the lettering of GFX100, brighter red. T: RGB float, full-size camera photo."""
    X0,Y0,W,H=1260,2660,80,40;S=16
    q=lambda pts:(np.array([((1070+x/5-X0)*S,(2655+y/5-Y0)*S) for x,y in pts])).round().astype('i4')
    m=np.zeros((H*S,W*S),'u1');fill=lambda p,c=255:cv2.fillPoly(m,[q(p)],c)
    # R: closed bowl, open lower left like the logo
    fill([(1016,73),(1113,73),(1130,77),(1138,86),(1138,111),(1130,123),(1116,128),(1144,168),(1115,168),(1087,128),(1041,128),(1041,168),(1016,168)])
    fill([(1041,90),(1105,90),(1113,94),(1113,107),(1105,111),(1041,111)],0)
    # F: same proportions as the F of GFX
    fill([(1162,73),(1284,73),(1281,90),(1188,90),(1188,111),(1273,111),(1270,128),(1188,128),(1188,168),(1162,168)])
    k=cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255,(0,0),.55)[...,None]
    R=T[Y0:Y0+H,X0:X0+W];was=R.copy();base=np.median(T[2695:2710,1270:1330].reshape(-1,3),0)
    old=np.zeros((H,W),'f4');old[8:32,7:72]=1;old=cv2.GaussianBlur(old,(0,0),1.2)[...,None]   # clear the muddy remains first
    n=np.random.default_rng(2).normal(0,1.2,(H,W,1));R[:]=R*(1-old)+(base+n)*old
    shade=np.linspace(1.06,.94,H)[:,None,None]
    R[:]=R*(1-k)+np.array(col)*shade*k
    R[:]=was+(R-was)*.6                          # full strength was too much for the user
T=np.asarray(tpl).astype('f4').copy();red_rf(T)
im=ImageOps.exif_transpose(Image.open(photo))
if im.info.get('icc_profile'):
    from PIL import ImageCms;import io
    try: im=ImageCms.profileToProfile(im,ImageCms.ImageCmsProfile(io.BytesIO(im.info['icc_profile'])),ImageCms.createProfile('sRGB'),outputMode='RGB')
    except Exception: pass
try:
    e=im.getexif().get_ifd(0x8769);t=float(e[0x829a]);exif_line=('1/%d'%round(1/t) if t<.4 else '%g"'%round(t,1),'F%.1f'%float(e[0x829d]),'ISO %d'%int(np.ravel(e[0x8827])[0]))
except Exception: exif_line=('1/500','F8.0','ISO 200')   # decorative when the photo has no EXIF
im=im.convert('RGB');w,h=im.size;portrait=h>w
AR=1117/712
r=1/AR if portrait else AR                       # screen shape; crop, never stretch
cw,ch=(w,round(w/r)) if w/h<r else (round(h*r),h)
x=round((w-cw)*fx);y=round((h-ch)*fy);im=im.crop((x,y,x+cw,y+ch))
if portrait: im=im.transpose(Image.Transpose.ROTATE_270)
im=im.resize((2280,round(2280/AR)),Image.LANCZOS)
# coordinates measured on a zoomed view: full = origin + v*.51
O=np.array([1060,2774]);K=.51;S=4;X0,Y0,W,H=1180,2700,680,560
loc=lambda p:((np.array(p,'f8')*K+O-[X0,Y0])*S).astype('f4')
# straight top edge just below the dial; only the eyecup overlaps one corner
eyecup=loc([(0,100),(0,275),(320,275),(450,264),(540,247),(579,235),(585,165),(600,100)])
quad=loc([(321,164),(1437,164),(1441,876),(326,876)])
M=cv2.getPerspectiveTransform(np.array([(0,0),(im.width,0),im.size,(0,im.height)],'f4'),quad)
lay=cv2.warpPerspective(np.asarray(im),M,(W*S,H*S),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
lay=cv2.resize(lay,(W,H),interpolation=cv2.INTER_AREA).astype('f4')
m=np.zeros((H*S,W*S),'u1');cv2.fillConvexPoly(m,quad.astype(int),255);cv2.fillPoly(m,[eyecup.astype(int)],0)
m=cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255,(0,0),.45)[...,None]
lay=(lay-118)*.9625+118                          # contrast -3.75
if blend:                                       # sit in the dim room light: softer colour, light and edges
    g=lay.mean(2,keepdims=True);lay=(g+(lay-g)*.92)*GAIN*np.array([1.0,1,1.005])+1.5
    lay=cv2.GaussianBlur(lay.astype('f4'),(0,0),.8)
    yy,xx=np.mgrid[0:H,0:W];lay=lay+(9*np.clip(1-(xx/W*.6+yy/H*.7),0,1))[...,None]   # faint sheen on the glass
    lay=lay+np.random.default_rng(1).normal(0,1.6,(H,W))[...,None]
R=T[Y0:Y0+H,X0:X0+W].copy()
def area(pts,sg):                                # antialiased mask from zoom-view points
    k=np.zeros((H*S,W*S),'u1');cv2.fillPoly(k,[loc(pts).astype(int)],255)
    return cv2.GaussianBlur(cv2.resize(k,(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255,(0,0),sg)[...,None]
body=area([(0,0),(0,275),(320,275),(450,264),(540,247),(579,235),(585,165),(660,158),(738,141),(742,112),(890,108),(905,124),(972,131),(980,112),(1072,108),(1087,127),(1120,143),(1200,151),(1330,151),(1440,143),(1465,120),(1475,112),(1760,112),(1760,-200),(0,-200)],.7)
glass=area([(250,90),(1556,90),(1561,935),(1552,950),(268,945),(255,930)],.8)*(1-body)
yy,xx=np.mgrid[0:H,0:W].astype('f4');u=(xx/.51+(1180-1060)/.51);v=(yy/.51+(2700-2774)/.51)   # zoom-view coords
# backlit panel: falls off towards the edges, blacks glow a little
rr=((u-880)/640)**2+((v-540)/470)**2
emit=(lay*(1.06-.17*np.clip(rr,0,1.3))[...,None]+np.array([2.2,2.7,3.5]))
if ui:
    U=Image.new('RGBA',(2280,round(2280/AR)),(0,0,0,0));d=ImageDraw.Draw(U);hh=U.height
    f_=lambda z,b=True:ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf'%('Bold' if b else 'Regular'),z)
    for k in range(230): d.line([(0,hh-1-k),(2280,hh-1-k)],fill=(0,0,0,int(150*(1-k/230))))
    w_=(245,245,245,240);y=hh-62
    x=exif_line
    d.rounded_rectangle((70,y-52,146,y+22),10,outline=w_,width=6);d.text((108,y+8),'A',font=f_(64),fill=w_,anchor='ms')
    d.text((330,y+10),x[0],font=f_(74),fill=w_,anchor='ms');d.text((640,y+10),x[1],font=f_(74),fill=w_,anchor='ms')
    for k in range(-9,10):                       # exposure scale
        q=1130+k*27;d.line([(q,y-(38 if k%3==0 else 22)),(q,y)],fill=w_,width=6)
    d.polygon([(1130,y+8),(1114,y+30),(1146,y+30)],fill=(255,214,70,250))
    d.text((1640,y+10),x[2],font=f_(74),fill=w_,anchor='ms')
    d.rounded_rectangle((2050,y-46,2172,y+8),8,outline=w_,width=6);d.rectangle((2172,y-30,2184,y-8),fill=w_)
    for k in range(3): d.rectangle((2064+k*34,y-34,2090+k*34,y-4),fill=w_)
    cx,cy,a_,l_=1140,hh//2,120,46;gc=(120,255,130,240)
    for sx in(-1,1):
        for sy in(-1,1):
            px,py=cx+sx*a_,cy+sy*a_;d.line([(px-sx*l_,py),(px,py),(px,py-sy*l_)],fill=gc,width=9)
    d.text((2200,96),'4:3  L',font=f_(58),fill=w_,anchor='rs')
    U=np.asarray(U).astype('f4');al=U[...,3:]/255;pm=np.dstack([U[...,:3]*al,al])
    pm=cv2.resize(cv2.warpPerspective(pm,M,(W*S,H*S),flags=cv2.INTER_LINEAR),(W,H),interpolation=cv2.INTER_AREA)
    emit=emit*(1-pm[...,3:])+pm[...,:3]*.9
out_=R*(1-m)+emit*m                           # black border stays exactly as photographed
# picture lies under the glass: thin shade along its rim, deeper right below the camera body
hard=(m[...,0]>.5).astype('u1');dist=cv2.distanceTransform(cv2.copyMakeBorder(hard,1,1,1,1,cv2.BORDER_CONSTANT),cv2.DIST_L2,5)[1:-1,1:-1]
out_=out_*(1-m*(.22*np.exp(-dist/2.2))[...,None])
sh=cv2.GaussianBlur(cv2.warpAffine(body[...,0],np.float32([[1,0,0],[0,1,7]]),(W,H)),(0,0),7)[...,None]
out_=out_*(1-.38*sh*glass)
# window reflection: one broad, soft veil of light on the glass (hard streaks looked overdone)
t_=(u-880)*.86+(v-540)*.50
sg=lambda q:1/(1+np.exp(-np.clip(q,-60,60)))
fade=np.clip(1.12-.75*(v-100)/850,.3,1.1)
band=sg((t_-40)/75)*.105*fade+.018
band=(band*REF)[...,None]*glass*(.35+.65*m)      # weaker on the black border
out_=out_*(1-band*.75)+np.array([214,219,224])*band
T[Y0:Y0+H,X0:X0+W]=out_.clip(0,255)
# crop so the lens (hood centre x 1535) sits on the vertical centre line, back to 3:4 full size
C=Image.fromarray(T.clip(0,255).round().astype('u1')).crop((10,6,3060,6+4067)).resize((3060,4080),Image.LANCZOS)
D=np.asarray(C).astype('f4')
def line(txt,size,base):                         # centred on its visible ink
    F=ImageFont.truetype('/usr/share/fonts/X11/Type1/c0419bt_.pfb',size*4)
    t=Image.new('L',(3060*4,130*4),0);b=F.getbbox(txt,anchor='ls')
    ImageDraw.Draw(t).text((3060*2-(b[0]+b[2])/2,95*4),txt,font=F,fill=255,anchor='ls')
    D[base-95:base+35]*=1-np.asarray(t.resize((3060,130),Image.BOX)).astype('f4')[...,None]/255
line('FUJIFILM',89.75,1184);line('GFX100RF',89.75,1294)
if place: line(place,89.75*.85,1396)             # place name 15% smaller, same visual gap
T=D
Image.fromarray(T.clip(0,255).round().astype('u1')).save(out,quality=95,subsampling=0,icc_profile=tpl.info.get('icc_profile'))
print(out,'portrait, turned 90' if portrait else 'landscape')
