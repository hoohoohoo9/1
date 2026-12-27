#!/usr/bin/env python3
"""Put a photo on the GFX100RF screen of the fixed cover picture.
usage: firstpage.py PHOTO OUT.jpg [--camera CAMERA_PHOTO] [--plain] [--place "DOLOMITES"] [--focus X Y]   (X Y 0..1: centre of the crop, default .5 .5)
Portrait photos are turned 90 degrees clockwise so they fill the landscape screen."""
import sys,os,cv2,numpy as np
from PIL import Image,ImageOps,ImageDraw,ImageFont
args=sys.argv[1:];fx=fy=.5
if '--focus' in args:
    i=args.index('--focus');fx,fy=float(args[i+1]),float(args[i+2]);del args[i:i+3]
blend='--plain' not in args   # chosen look: blended
if not blend: args.remove('--plain')
camera=''
if '--camera' in args:
    i=args.index('--camera');camera=args[i+1];del args[i:i+2]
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
T=np.asarray(tpl).astype('f4')
im=ImageOps.exif_transpose(Image.open(photo))
if im.info.get('icc_profile'):
    from PIL import ImageCms;import io
    try: im=ImageCms.profileToProfile(im,ImageCms.ImageCmsProfile(io.BytesIO(im.info['icc_profile'])),ImageCms.createProfile('sRGB'),outputMode='RGB')
    except Exception: pass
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
m=cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255,(0,0),.7)[...,None]
lay=(lay-118)*.9+118                             # contrast -10
if blend:                                       # sit in the dim room light: softer colour, light and edges
    g=lay.mean(2,keepdims=True);lay=(g+(lay-g)*.80)*.86*np.array([1.015,1,.975])+7
    lay=cv2.GaussianBlur(lay.astype('f4'),(0,0),.8)
    yy,xx=np.mgrid[0:H,0:W];lay=lay+(9*np.clip(1-(xx/W*.6+yy/H*.7),0,1))[...,None]   # faint sheen on the glass
    m=cv2.GaussianBlur(m,(0,0),.9)[...,None]
    lay=lay+np.random.default_rng(1).normal(0,1.6,(H,W))[...,None]
R=T[Y0:Y0+H,X0:X0+W]
R[:]=R*(1-m)+(lay*.93+R*.25).clip(0,255)*m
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
