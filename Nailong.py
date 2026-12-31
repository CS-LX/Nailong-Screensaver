"""Nailong / Turntable.  Python 3.12, pygame-ce, moderngl. Windows OpenGL 3.3+."""
import os, sys, math, time, ctypes, argparse
from pathlib import Path
from math import sin, cos, pi
from functools import lru_cache
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"]="1"
import pygame as pg
import moderngl as gl

ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/"assets"
DURATION=5.6
MODES=[
    "Wireframe", "Solid", "Material Preview", "Rendered",
    "View Normal", "Linear Depth", "Stencil Mask", "Ambient Occlusion",
    "UV Grid", "World Position", "Iridescent", "Hologram",
]
ORANGE=(255,159,70)
TEXT=(240,243,248)
DIM=(192,198,210)
BLUE=(63,125,197)
FONTS=Path(os.environ.get("WINDIR", "/usr/share"))/"Fonts"
def source(name):return (ASSETS/name).read_text(encoding='utf-8-sig')
@lru_cache(maxsize=36)
def font(size,name):
    file=FONTS/name
    return pg.font.Font(str(file) if file.exists() else None,size)

def checker():
    im=pg.Surface((2048,2048))
    for i in range(16):
        for j in range(16):
            x,y=i*128,j*128
            c=pg.Color(0);c.hsva=((i*17+j*8+170)%360,55,86 if (i+j)%2 else 57,100)
            im.fill(c,(x,y,128,128))
            for a in range(0,128,32):
                pg.draw.line(im,(42,52,64),(x+a,y),(x+a,y+127),2)
                pg.draw.line(im,(42,52,64),(x,y+a),(x+127,y+a),2)
            pg.draw.rect(im,(245,248,251),(x,y,128,128),3)
            txt=font(42,"consolab.ttf").render(f"{chr(65+j)}{i+1}",True,TEXT)
            rect=txt.get_rect(center=(x+64,y+64))
            pg.draw.rect(im,(29,36,48),rect.inflate(10,4),border_radius=6);im.blit(txt,rect)
    return im

QUAD="""#version 330
out vec2 st;
void main(){
    vec2 p=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);
    st=vec2(p.x,1.-p.y);gl_Position=vec4(p*2.-1.,0,1);
}"""
MASK="""out vec4 color;
void main(){float f=mix(passA==6?1.:0.,passB==6?1.:0.,sweep());color=vec4(vec3(f),1.);}
"""
HUD="""#version 330
in vec2 st;
uniform sampler2D overlay;
out vec4 color;
void main(){
    vec4 c=texture(overlay,st);
    color=vec4(c.rgb*c.a,c.a);
}"""

class Overlay:
    def __init__(self,ctx,w,h):
        self.w,self.h=w,h
        self.s=h/900
        self.W=w/self.s
        self.canvas=pg.Surface((w,h),pg.SRCALPHA)
        self.tex=ctx.texture((w,h),4)
        self.tex.filter=(gl.NEAREST,gl.NEAREST)
        program=ctx.program(vertex_shader=QUAD,fragment_shader=HUD)
        program['overlay']=5
        self.program=program
        self.vao=ctx.vertex_array(program,[])
        self.last=None
    def pt(self,x,y):return round(x*self.s),round(y*self.s)
    def label(self,x,y,text,size=15,col=TEXT,f="segoeui.ttf",anchor="midleft",shadow=False):
        img=font(max(9,round(size*self.s)),f).render(text,True,col)
        rect=img.get_rect(**{anchor:self.pt(x,y)})
        if shadow:
            dark=img.copy();dark.fill((0,0,0,92),special_flags=pg.BLEND_RGBA_MULT)
            self.canvas.blit(dark,rect.move(1,1))
        self.canvas.blit(img,rect)
        return img.get_width()/self.s
    def box(self,x,y,w,h,c,r=0,l=0):
        pg.draw.rect(self.canvas,c,(*self.pt(x,y),*self.pt(w,h)),max(1,round(l*self.s)) if l else 0,border_radius=round(r*self.s))
    def line(self,a,b,c=TEXT,width=1.5):
        pg.draw.line(self.canvas,c,self.pt(*a),self.pt(*b),max(1,round(self.s*width)))
    def circle(self,x,y,r,c=TEXT,l=0):
        pg.draw.circle(self.canvas,c,self.pt(x,y),round(r*self.s),max(1,round(l*self.s)) if l else 0)
    def poly(self,pts,c):pg.draw.polygon(self.canvas,c,[self.pt(*pt) for pt in pts])
    def static(self,i):
        self.canvas.fill((0,0,0,0))
        w=self.W
        # A single pass label keeps the lower viewport completely clear.
        fg=TEXT if i!=7 else (43,46,52)
        self.label(48,27,MODES[i],16,fg,"segoeui.ttf",shadow=i!=7)
        c=ORANGE if i!=7 else (183,85,13)
        outline=[(27,17),(36,22),(36,32),(27,37),(18,32),(18,22)]
        for a,b in zip(outline,outline[1:]+outline[:1]):self.line(a,b,c,1.6)
        for pt in (outline[1],outline[3],outline[5]):self.line(pt,(27,27),c,1.6)
        for j in range(6):
            x,y=27,73+j*42
            self.box(7,y-19,40,39,BLUE if not j else (41,43,48,201),5)
            if j==0:
                self.box(x-10,y-10,17,17,TEXT,0,1.5)
                self.poly([(x-2,y-3),(x+12,y+3),(x+6,y+5),(x+10,y+11),(x+7,y+13),(x+3,y+7),(x,y+11)],TEXT)
            elif j==1:
                self.circle(x,y,9,TEXT,2);self.circle(x,y,6,(221,79,84),1)
                self.line((x-13,y),(x+13,y));self.line((x,y-13),(x,y+13))
            elif j==2:
                for a in range(4):
                    c,s=cos(a*pi/2),sin(a*pi/2)
                    self.line((x,y),(x+11*c,y+11*s))
                    self.poly([(x+13*c,y+13*s),(x+7*c-3*s,y+7*s+3*c),(x+7*c+3*s,y+7*s-3*c)],TEXT)
            elif j==3:
                self.circle(x,y,10,TEXT,1.8)
                self.poly([(x-3,y-14),(x+5,y-10),(x-3,y-6)],TEXT)
            elif j==4:
                self.box(x-10,y-1,11,11,TEXT,0,2);self.box(x+3,y-10,8,8,TEXT)
                self.line((x-4,y+5),(x+7,y-6))
            else:
                self.circle(x,y,10,TEXT,1);self.circle(x,y,3,TEXT);self.line((x,y),(x+10,y-10))
        self.tex.write(pg.image.tobytes(self.canvas,"RGBA"))
    def draw(self,i,axes):
        if self.last!=i:self.static(i);self.last=i
        w=self.W;x,y=w-72,71
        area=pg.Rect(self.pt(w-138,3),self.pt(134,134)).clip(self.canvas.get_rect())
        self.canvas.fill((0,0,0,0),area)
        items=[]
        for k,col in enumerate([(247,82,111),(151,208,68),(84,145,247)]):
            for sign in [-1,1]:
                dx,dy,dz=[a[k]*sign for a in axes]
                items.append((-dz,x+dx*43,y-dy*43,col,"XYZ"[k] if sign==1 else ""))
        for _,xx,yy,col,tag in sorted(items):
            if tag:self.line((x,y),(xx,yy),col,2.4)
        for _,xx,yy,col,tag in sorted(items):
            if tag:
                self.circle(xx,yy,11,col)
                self.label(xx,yy-.5,tag,14,(24,30,40),"segoeuib.ttf","center")
            else:
                self.circle(xx,yy,7,tuple(int(c*.5) for c in col));self.circle(xx,yy,7,col,1.35)
        self.tex.write(pg.image.tobytes(self.canvas.subsurface(area),"RGBA"),viewport=tuple(area))
        self.tex.use(5)
        self.vao.render(vertices=3)


class Viewer:
    def __init__(self,res,hidden):
        pg.display.init();pg.font.init()
        pg.display.set_caption("Nailong  /  Technical Art Turntable")
        pg.display.gl_set_attribute(pg.GL_STENCIL_SIZE,8)
        pg.display.gl_set_attribute(pg.GL_DEPTH_SIZE,24)
        pg.display.gl_set_attribute(pg.GL_CONTEXT_MAJOR_VERSION,3)
        pg.display.gl_set_attribute(pg.GL_CONTEXT_MINOR_VERSION,3)
        pg.display.gl_set_attribute(pg.GL_CONTEXT_PROFILE_MASK,pg.GL_CONTEXT_PROFILE_CORE)
        flags=pg.OPENGL|pg.DOUBLEBUF|(pg.HIDDEN if hidden else pg.FULLSCREEN)
        for samples in [4,0]:
            pg.display.gl_set_attribute(pg.GL_MULTISAMPLEBUFFERS,int(samples>0))
            pg.display.gl_set_attribute(pg.GL_MULTISAMPLESAMPLES,samples)
            try:
                pg.display.set_mode(res,flags)
                break
            except pg.error:
                if samples==0:raise
        if not hidden:pg.mouse.set_visible(False)
        ctx=self.ctx=gl.create_context(require=330)
        self.w,self.h=ctx.screen.size
        self.hud=Overlay(ctx,self.w,self.h)
        self.api=ctypes.WinDLL("opengl32") if os.name=="nt" else ctypes.CDLL("libGL.so.1") if os.name=="nt" else ctypes.CDLL("libGL.so.1")
        self.tex=[]
        for number,name in enumerate(("bake.png","Color.jpg","Normal.jpg",None)):
            surf=pg.image.load(str(ASSETS/name)) if name else checker()
            t=ctx.texture(surf.get_size(),3,pg.image.tobytes(surf,"RGB",number!=0),alignment=1)
            t.repeat_x=t.repeat_y=False
            if number:
                t.build_mipmaps();t.anisotropy=min(8.,ctx.max_anisotropy)
            self.tex.append(t);t.use(number)
        common=source("common.glsl")
        self.progs=[]
        for vs,fs in [(QUAD,source("floor.glsl")),(source("model.vert"),source("model.glsl")),(QUAD,MASK)]:
            prog=ctx.program(vertex_shader=vs,fragment_shader=common+fs)
            self.progs.append(prog)
            for k,val in dict(size=(self.w,self.h),shadowMap=0,albedoMap=1,normalMap=2,checker=3).items():
                if k in prog:prog[k]=val
        self.floor=ctx.vertex_array(self.progs[0],[])
        self.mesh=ctx.vertex_array(self.progs[1],[(ctx.buffer((ASSETS/"mesh.bin").read_bytes()),
               "3f 3f 2f 2f","position","normal","uv","lighting")])
        self.mask=ctx.vertex_array(self.progs[2],[])
        self.visible=True
    def render(self,t,phaseTime=None,angle=None):
        # Continuous orbit and a separate pass clock keep the camera steady on manual cuts.
        frame=(t if phaseTime is None else phaseTime)/DURATION+3
        i=math.floor(frame)%len(MODES);j=(i+1)%len(MODES)
        phase=max(0.,(frame%1-.52)/.48)
        a=t*2*pi/29.8-.39 if angle is None else angle
        elev=.211+.122*sin(.195*t+.15)
        dist=4.58+.18*sin(t*.253)
        right=(cos(a),sin(a),0.)
        up=(-sin(a)*sin(elev),cos(a)*sin(elev),cos(elev))
        forward=(-sin(a)*cos(elev),cos(a)*cos(elev),-sin(elev))
        eye=tuple(target-dist*q for target,q in zip((0,0,1.034),forward))
        values=dict(eye=eye,rightDir=right,upDir=up,forwardDir=forward,seconds=t,
                    distanceToTarget=dist,zoom=.302*max(1.,1.06*self.h/self.w),passA=i,passB=j,phase=phase)
        for prog in self.progs:
            for name,val in values.items():
                if name in prog:prog[name]=val
        ctx=self.ctx;api=self.api
        ctx.disable(gl.DEPTH_TEST|gl.BLEND)
        ctx.clear()
        self.floor.render(vertices=3)
        useStencil=i==6 or j==6
        if useStencil:
            # Store the actual visible surface in the 8-bit OpenGL stencil attachment.
            api.glEnable(0x0B90);api.glStencilMask(255);api.glClear(0x0400)
            api.glStencilFunc(0x0207,1,255);api.glStencilOp(0x1E00,0x1E00,0x1E01)
        ctx.enable(gl.DEPTH_TEST)
        self.mesh.render()
        ctx.disable(gl.DEPTH_TEST)
        if useStencil:
            api.glStencilFunc(0x0202,1,255);api.glStencilOp(0x1E00,0x1E00,0x1E00)
            ctx.enable(gl.BLEND);ctx.blend_func=gl.ONE,gl.ONE
            self.mask.render(vertices=3)
            api.glDisable(0x0B90);ctx.disable(gl.BLEND)
        if self.visible:
            ctx.enable(gl.BLEND);ctx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
            self.hud.draw(j if phase>=.5 else i,(right,up,forward))
            ctx.disable(gl.BLEND)
    def save(self,path):
        data=self.ctx.screen.read(components=3,alignment=1)
        pg.image.save(pg.image.frombytes(data,(self.w,self.h),"RGB",True),str(path))

def main():
    if sys.argv[1:] and sys.argv[1].lower().startswith(('/c','/p')):return
    if sys.argv[1:] and sys.argv[1].lower()=='/s':sys.argv.pop(1)
    parser=argparse.ArgumentParser()
    parser.add_argument("--test",action="store_true")
    parser.add_argument("--frames",type=Path)
    parser.add_argument("--size",default="1280x720")
    parser.add_argument("--clean",action="store_true")
    args=parser.parse_args()
    if os.name=="nt":ctypes.windll.user32.SetProcessDPIAware()
    hidden=args.test or args.frames is not None
    res=tuple(map(int,args.size.split("x"))) if hidden else (0,0)
    try:
        scene=Viewer(res,hidden)
        scene.visible=not args.clean
        if args.frames:
            args.frames.mkdir(parents=True,exist_ok=True)
            for i in range(12):
                scene.render(.84,(i-3)*DURATION+.1,-.36)
                scene.save(args.frames/f"pass{i:02d}.png")
            for t in [0,4.5,8.3,16,20.4,28.1,38.3,47.6]:
                scene.render(t);scene.save(args.frames/f"orbit{t}.png")
            return
        start=time.perf_counter();clock=pg.time.Clock();offset=0.
        count=0
        while True:
            t=time.perf_counter()-start
            if args.test and count==90:pg.event.post(pg.event.Event(pg.KEYDOWN,key=pg.K_ESCAPE))
            for e in pg.event.get():
                if e.type==pg.QUIT:return
                if e.type==pg.KEYDOWN:
                    if e.key==pg.K_ESCAPE:
                        if args.test:print("Escape OK",count,"frames",round(count/t,1),"fps",scene.ctx.info["GL_RENDERER"])
                        return
                    if e.key==pg.K_h:scene.visible=not scene.visible
                    if e.key==pg.K_SPACE:offset+=DURATION-(t+offset)%DURATION
            scene.render(t,(count/90*12*DURATION) if args.test else t+offset)
            pg.display.flip();count+=1
            if args.test and count>95:raise RuntimeError("Escape test failed")
            if not args.test:clock.tick(60)
    finally:pg.quit()
if __name__=="__main__":main()
