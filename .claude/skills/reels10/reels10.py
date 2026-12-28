#!/usr/bin/env python3
"""릴스10: camera LCD shots 1 s each, then every photo whole and ungraded 1 s each, on its own blurred copy.
usage: reels10.py OUTPREFIX PHOTO1 PHOTO2 ... [--no-4k]     writes OUTPREFIX.mp4, OUTPREFIX_4K.mp4, OUTPREFIX_sheet.png
Needs the firstpage skill next to this one, with its clean.png (see its SKILL.md)."""
import sys,os,io,subprocess,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageOps,ImageCms
FP=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','firstpage','firstpage.py')
big='--no-4k' not in sys.argv
if not big: sys.argv.remove('--no-4k')
if not os.path.exists(os.path.join(os.path.dirname(FP),'clean.png')): sys.exit('firstpage/clean.png is missing: ask the user for the camera photo, run firstpage.py once with --camera FILE')
pre,ph=sys.argv[1],sys.argv[2:];tmp=pre+'_tmp';os.makedirs(tmp,exist_ok=True)
def load(p):
    im=ImageOps.exif_transpose(Image.open(p));icc=im.info.get('icc_profile')
    if icc: im=ImageCms.profileToProfile(im,ImageCms.ImageCmsProfile(io.BytesIO(icc)),ImageCms.createProfile('sRGB'),renderingIntent=1,outputMode='RGB')
    return im.convert('RGB')
def lcd(a):
    i,p=a;o=f'{tmp}/lcd{i}.png';subprocess.run([sys.executable,FP,p,o],check=True,capture_output=True);return o
with ThreadPoolExecutor(4) as e: L=list(e.map(lcd,enumerate(ph)))
def cover(im,W,H):                       # camera page fills the tall frame; lens stays centred, only plain wall is cut
    w=im.height*W/H;x=(im.width-w)/2;return im.resize((W,H),Image.LANCZOS,box=(x,0,x+w,im.height))
def backdrop(im,W,H):                    # the same photo, filling the frame, strongly blurred and a little darker
    w,h=W//4,H//4;b=np.asarray(ImageOps.fit(im,(w,h),Image.LANCZOS)).astype('f4')
    b=cv2.resize(cv2.GaussianBlur(b,(0,0),w*.055),(W,H),interpolation=cv2.INTER_CUBIC)*.82
    b+=np.random.default_rng(0).uniform(-.5,.5,(H,W,1))     # avoids colour steps in smooth areas
    return Image.fromarray(b.clip(0,255).round().astype('u1'))
def whole(im,W,H):                       # original: never cropped, never graded
    k=min(W/im.width,H/im.height);s=(round(im.width*k),round(im.height*k));o=backdrop(im,W,H)
    o.paste(im if s==im.size else im.resize(s,Image.LANCZOS),((W-s[0])//2,(H-s[1])//2));return o
def build(a):
    W,H,tag=a
    fr=[cover(Image.open(p).convert('RGB'),W,H) for p in L]+[whole(load(p),W,H) for p in ph]
    out=pre+tag+'.mp4'
    c=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-framerate','1','-i','-',
      '-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+lanczos,format=yuv420p,fps=30','-c:v','libx264','-preset','slow','-crf','8','-x264-params','keyint=30',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for f in fr:
        b=np.asarray(f).tobytes()
        c.stdin.write(b)
    c.stdin.close();assert c.wait()==0
    # check decoded frames against what went in
    worst=0
    for i,f in enumerate(fr):
        r=subprocess.run(['ffmpeg','-v','error','-ss',str(i+.5),'-i',out,'-frames:v','1','-vf','scale=in_color_matrix=bt709:in_range=tv,format=rgb24','-f','rawvideo','-'],capture_output=True).stdout
        worst=max(worst,float(np.abs(np.frombuffer(r,'u1').astype('i2')-np.asarray(f).reshape(-1)).mean()))
    print(out,f'{len(fr)} s, {os.path.getsize(out)/1e6:.1f} MB, worst mean pixel error {worst:.2f}/255')
    if not tag:
        n=len(fr);s=Image.new('RGB',((n+1)//2*220,2*392),'red')
        for i,f in enumerate(fr): s.paste(f.resize((216,384),Image.LANCZOS),(i%((n+1)//2)*220,i//((n+1)//2)*392))
        s.save(pre+'_sheet.png')
with ThreadPoolExecutor(2) as e: list(e.map(build,((1080,1920,''),(2160,3840,'_4K'))[:1+big]))
