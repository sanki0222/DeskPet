import sys, math, random, time, json, ctypes, os, uuid
from pathlib import Path
from PyQt5.QtCore import Qt, QTimer, QRectF, QPointF, QPoint
from PyQt5.QtGui import QPainter, QPixmap, QColor, QImageReader, QCursor, QTransform, QPainterPath, QPolygonF, QIcon
from PyQt5.QtWidgets import (QApplication, QWidget, QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSlider, QFileDialog, QMenu, QComboBox, QCheckBox, QProgressBar, QMessageBox)

if sys.platform == 'win32':
    ROOT=Path(os.environ.get('LOCALAPPDATA') or (Path.home()/'AppData'/'Local'))/'DeskPetGlitch'
else:
    ROOT=Path.home()/'Library'/'Application Support'/'DeskPetGlitch'
LIB=ROOT/'characters'; LIB.mkdir(parents=True, exist_ok=True)
CONF=ROOT/'settings.json'
DEFAULT=dict(profile='',size=180,head=36,strength=65,sleep=30,language='zh',top=True,x=None,y=None)
try: cfg={**DEFAULT,**json.loads(CONF.read_text())}
except Exception: cfg=DEFAULT.copy()
if sys.platform == 'win32':
    user32=ctypes.WinDLL('user32', use_last_error=True)
    user32.GetAsyncKeyState.argtypes=[ctypes.c_int]
    user32.GetAsyncKeyState.restype=ctypes.c_short
    def button_down():
        return bool(user32.GetAsyncKeyState(0x01) & 0x8000)
elif sys.platform == 'darwin':
    try:
        cg=ctypes.CDLL('/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics')
        cg.CGEventSourceButtonState.argtypes=[ctypes.c_int32,ctypes.c_uint32]
        cg.CGEventSourceButtonState.restype=ctypes.c_bool
        def button_down(): return bool(cg.CGEventSourceButtonState(0,0)) or bool(QApplication.mouseButtons() & Qt.LeftButton)
    except OSError:
        def button_down(): return bool(QApplication.mouseButtons() & Qt.LeftButton)
else:
    def button_down(): return bool(QApplication.mouseButtons() & Qt.LeftButton)

def clamp(x,a,b): return max(a,min(b,x))
def point(x,y): return QPointF(float(x),float(y))
def clear(p,rect):
    p.setCompositionMode(QPainter.CompositionMode_Source)
    p.fillRect(rect,Qt.transparent)
    p.setCompositionMode(QPainter.CompositionMode_SourceOver)

def mesh(p,pix,src,dst,warp,nx=10,ny=12):
    # Inverse-free affine texture mapping, two triangles per cell.
    # All vertices share coordinates to keep the skin continuous.
    verts=[[warp(dst.x()+dst.width()*i/nx,dst.y()+dst.height()*j/ny) for i in range(nx+1)] for j in range(ny+1)]
    p.save(); p.setRenderHint(QPainter.Antialiasing,False)
    for j in range(ny):
        for i in range(nx):
            x=src.x()+src.width()*i/nx; y=src.y()+src.height()*j/ny
            w=src.width()/nx; h=src.height()/ny
            a,b,c,d=verts[j][i],verts[j][i+1],verts[j+1][i],verts[j+1][i+1]
            for v0,v1,v2,s0,s1,s2 in ((a,b,c,(x,y),(x+w,y),(x,y+h)),(d,c,b,(x+w,y+h),(x,y+h),(x+w,y))):
                dx=s1[0]-s0[0]; dy=s2[1]-s0[1]
                m11=(v1.x()-v0.x())/dx; m12=(v1.y()-v0.y())/dx
                m21=(v2.x()-v0.x())/dy; m22=(v2.y()-v0.y())/dy
                tx=v0.x()-m11*s0[0]-m21*s0[1]; ty=v0.y()-m12*s0[0]-m22*s0[1]
                p.save(); path=QPainterPath(); path.addPolygon(QPolygonF([v0,v1,v2])); path.closeSubpath(); p.setClipPath(path,Qt.IntersectClip)
                p.setWorldTransform(QTransform(m11,m12,m21,m22,tx,ty),True)
                p.drawPixmap(QRectF(x,y,w,h),pix,QRectF(x,y,w,h)); p.restore()
    p.restore()

class Overlay(QWidget):
    def __init__(self,pet):
        super().__init__(None,Qt.Window|Qt.FramelessWindowHint|Qt.WindowStaysOnTopHint|Qt.WindowDoesNotAcceptFocus|Qt.WindowTransparentForInput|Qt.NoDropShadowWindowHint)
        self.pet=pet
        self.setAttribute(Qt.WA_TranslucentBackground); self.setAttribute(Qt.WA_ShowWithoutActivating); self.setAttribute(Qt.WA_TransparentForMouseEvents)
    def paintEvent(self,event):
        p=QPainter(self); clear(p,self.rect()); p.setRenderHint(QPainter.SmoothPixmapTransform,True)
        p.translate(-self.x(),-self.y()); self.pet.draw_extended(p)

class Pet(QWidget):
    def __init__(self):
        super().__init__(); self.c=cfg; self.pix=QPixmap(); self.dialog=None; self.overlay=None
        self.drag=False; self.pressed=False; self.extended=False; self.returning=False; self.hover=False
        self.headpos=QPointF(); self.velocity=QPointF(); self.was_down=button_down(); self.last=time.monotonic(); self.t=self.last
        self.kick=0.; self.kx=0.; self.ky=0.; self.nextkick=self.t+1; self.flash=0; self.angle=0.; self.spin=0.; self.phase=0.; self.pinch=0.; self.pinch_point=QPointF(); self.sleeping=False
        self.setAttribute(Qt.WA_TranslucentBackground); self.setAttribute(Qt.WA_ShowWithoutActivating); self.setMouseTracking(True); self.setCursor(Qt.OpenHandCursor)
        self.apply(); self.load(self.c['profile']); area=QApplication.primaryScreen().availableGeometry(); self.move(self.c['x'] if isinstance(self.c['x'],int) else area.right()-self.width()-20,self.c['y'] if isinstance(self.c['y'],int) else area.bottom()-self.height()-20)
        self.timer=QTimer(self); self.timer.setTimerType(Qt.PreciseTimer); self.timer.timeout.connect(self.tick); self.timer.start(16)
    def tr(self,zh,en): return en if self.c['language']=='en' else zh
    def save(self):
        self.c.update(x=self.x(),y=self.y()); tmp=CONF.with_suffix('.tmp'); tmp.write_text(json.dumps(self.c,ensure_ascii=False,indent=2)); os.replace(tmp,CONF)
    def apply(self):
        pos=self.pos(); visible=self.isVisible(); flags=Qt.Window|Qt.FramelessWindowHint|Qt.WindowDoesNotAcceptFocus|Qt.NoDropShadowWindowHint
        if self.c['top']: flags|=Qt.WindowStaysOnTopHint
        self.setWindowFlags(flags); side=int(self.c['size']*1.85)+20; self.resize(side,side); self.move(pos)
        if visible: self.show()
    def load(self,name):
        self.reset_extension(); self.c['profile']=name; self.pix=QPixmap(str(LIB/name/'original.png')) if name else QPixmap(); self.last=time.monotonic(); self.update()
    def reset_extension(self):
        self.extended=self.returning=False
        if self.overlay: self.overlay.hide(); self.overlay.deleteLater(); self.overlay=None
        self.update()
    def rect_image(self):
        size=self.c['size']; w,h=(self.pix.width(),self.pix.height()) if not self.pix.isNull() else (1,1); k=size/max(w,h); w*=k; h*=k
        return QRectF((self.width()-w)/2,(self.height()-h)/2,w,h)
    def global_rect(self): return self.rect_image().translated(self.x(),self.y())
    def split(self): return clamp(self.c['head']/100,.15,.75)
    def anchor(self):
        r=self.global_rect(); return point(r.center().x(),r.top()+r.height()*self.split()/2)
    def extend(self):
        if self.pix.isNull(): return
        self.was_down=button_down(); self.headpos=self.anchor(); self.velocity=QPointF(); self.extended=True; self.returning=False; self.overlay=Overlay(self); self.update_overlay(); self.overlay.show(); self.update()
    def update_overlay(self):
        if not self.overlay: return
        r=self.global_rect(); h=r.height()*self.split(); w=r.width(); bounds=r.united(QRectF(self.headpos.x()-w/2,self.headpos.y()-h/2,w,h)).adjusted(-20,-20,20,20)
        self.overlay.setGeometry(bounds.toAlignedRect()); self.overlay.update()
    def draw_extended(self,p):
        if self.pix.isNull(): return
        r=self.global_rect(); W,H=self.pix.width(),self.pix.height(); f=self.split(); sh=H*f; h=r.height()*f; w=r.width(); base=point(r.center().x(),r.top()+h); tip=point(self.headpos.x(),self.headpos.y()+h/2)
        # Body is fixed. A textured band connects the head to the body, curved with a smoothstep path.
        p.drawPixmap(QRectF(r.x(),r.y()+h,w,r.height()-h),self.pix,QRectF(0,sh,W,H-sh))
        dist=math.hypot(tip.x()-base.x(),tip.y()-base.y()); band=max(2,min(H*.10,H-sh)); neckw=w*.48
        if dist>2:
            steps=min(64,max(10,int(dist/8)))
            path=[]
            for i in range(steps+1):
                u=i/steps; smooth=u*u*(3-2*u); path.append(point(base.x()+(tip.x()-base.x())*smooth,base.y()+(tip.y()-base.y())*u))
            for i in range(steps):
                a,b=path[i],path[i+1]; dx=b.x()-a.x(); dy=b.y()-a.y(); length=math.hypot(dx,dy)
                if length<.01: continue
                # Ribbon uses existing neck pixels, not invented facial content.
                p.save(); p.translate(a); p.rotate(math.degrees(math.atan2(dy,dx))-90)
                p.drawPixmap(QRectF(-neckw/2,-1,neckw,length+2),self.pix,QRectF(W*.26,max(0,sh-band/2),W*.48,band)); p.restore()
        p.drawPixmap(QRectF(self.headpos.x()-w/2,self.headpos.y()-h/2,w,h),self.pix,QRectF(0,0,W,sh))
    def tick(self):
        now=time.monotonic(); dt=clamp(now-self.t,.001,.05); self.t=now; self.phase+=dt; down=button_down(); cur=QCursor.pos()
        if self.extended:
            if down and not self.was_down: self.extended=False; self.returning=True
        self.was_down=down
        if self.extended or self.returning:
            target=point(cur.x(),cur.y()) if self.extended else self.anchor()
            # Stable damped spring, substeps avoid overshoot on a slow frame.
            for _ in range(3):
                step=dt/3; delta=target-self.headpos; self.velocity=self.velocity+(delta*115-self.velocity*17)*step; self.headpos=self.headpos+self.velocity*step
            if self.returning and (self.headpos-target).manhattanLength()<1.5 and self.velocity.manhattanLength()<12: self.reset_extension(); self.last=now
            else: self.update_overlay()
            return
        self.sleeping=bool(self.c['sleep'] and now-self.last>self.c['sleep'] and not self.pressed and not self.hover)
        strength=self.c['strength']/100
        if now>=self.nextkick:
            self.kick=random.uniform(.4,1); self.kx=random.uniform(-1,1); self.ky=random.uniform(-1,1); self.flash=1 if not self.sleeping and random.random()<.35 else 0; self.nextkick=now+random.uniform(1.5,5 if not self.sleeping else 10)
        self.kick*=math.exp(-dt*15); self.pinch+=(float(self.hover and not self.pressed)-self.pinch)*(1-math.exp(-dt*14))
        if self.hover and not self.pressed:
            self.last=now; q=self.mapFromGlobal(cur); self.pinch_point=point(q.x(),q.y())
        targetspin=780*strength+180 if self.drag else 0
        self.spin+=(targetspin-self.spin)*(1-math.exp(-dt*10)); self.angle+=self.spin*dt
        if not self.drag and abs(self.spin)<25:
            nearest=round(self.angle/360)*360; self.angle+=(nearest-self.angle)*(1-math.exp(-dt*12))
        self.update()
    def paintEvent(self,event):
        p=QPainter(self); clear(p,self.rect()); p.setRenderHint(QPainter.SmoothPixmapTransform,True); p.setRenderHint(QPainter.Antialiasing,True)
        if self.extended or self.returning: return
        r=self.rect_image(); s=self.c['strength']/100; t=self.phase; quiet=.35 if self.sleeping else 1.; k=self.kick*s*quiet
        p.translate(math.sin(t*34)*.7*s*quiet+self.kx*k*13,math.sin(t*29)*.6*s*quiet+self.ky*k*10)
        p.translate(r.center()); p.rotate(self.angle+math.sin(t*18)*.6*s*quiet); p.scale(1+k*.13+math.sin(t*2)*.006*quiet,1-k*.10+math.sin(t*3)*.009*quiet); p.translate(-r.center().x(),-r.center().y())
        if self.flash:
            p.translate(r.center()); p.scale(1+.16*s,1-.12*s); p.translate(-r.center().x(),-r.center().y()); self.flash=0
        if self.pix.isNull():
            p.setBrush(QColor('#b5c99c')); p.setPen(Qt.NoPen); p.drawEllipse(r); p.setPen(QColor('#303830')); p.drawText(r,Qt.AlignCenter,'+'); return
        if self.pinch>.02 and not self.drag:
            center=self.pinch_point; radius=max(14,min(r.width(),r.height())*.37); amount=.40*s*self.pinch
            def warp(x,y):
                dx=x-center.x(); dy=y-center.y(); d2=(dx*dx+dy*dy)/(radius*radius); fall=math.exp(-d2*2); return point(x-dx*amount*fall,y-dy*amount*fall)
            mesh(p,self.pix,QRectF(self.pix.rect()),r,warp)
        else: p.drawPixmap(r,self.pix,QRectF(self.pix.rect()))
        if self.sleeping and k>.12:
            p.save(); p.setOpacity(min(.18,k*.2)); p.translate(k*4,0); p.drawPixmap(r,self.pix,QRectF(self.pix.rect())); p.restore()
    def mousePressEvent(self,e):
        if e.button()==Qt.LeftButton:
            if self.extended:
                self.extended=False; self.returning=True; return
            if self.returning: return
            self.pressed=True; self.drag=False; self.press=e.globalPos(); self.offset=e.globalPos()-self.pos(); self.last=time.monotonic(); self.setCursor(Qt.ClosedHandCursor)
    def mouseMoveEvent(self,e):
        if self.pressed and (e.globalPos()-self.press).manhattanLength()>5:
            self.drag=True; self.move(e.globalPos()-self.offset)
        self.hover=self.rect_image().contains(QPointF(e.pos()))
    def mouseReleaseEvent(self,e):
        if e.button()==Qt.LeftButton and self.pressed:
            dragged=self.drag; self.pressed=self.drag=False; self.setCursor(Qt.OpenHandCursor); self.last=time.monotonic()
            if not dragged and not self.extended and not self.returning: self.extend()
            elif dragged: self.save()
    def enterEvent(self,e): self.hover=self.rect_image().contains(QPointF(self.mapFromGlobal(QCursor.pos())))
    def leaveEvent(self,e): self.hover=False
    def contextMenuEvent(self,e):
        m=QMenu(self); a=m.addAction(self.tr('生成器 / 设置','Creator / Settings')); b=m.addAction(self.tr('收回头部','Retract head')); c=m.addAction(self.tr('退出','Quit')); v=m.exec_(e.globalPos())
        if v==a: self.open_settings()
        elif v==b: self.reset_extension()
        elif v==c: self.save(); QApplication.quit()
    def open_settings(self):
        self.reset_extension()
        if not self.dialog: self.dialog=Settings(self)
        self.dialog.show(); self.dialog.raise_(); self.dialog.activateWindow()

class Settings(QDialog):
    def __init__(self,pet):
        super().__init__(); self.pet=pet; self.setWindowTitle('DeskPet Glitch'); self.resize(420,520); self.layout=QVBoxLayout(self); self.build()
    def build(self):
        l=self.layout
        while l.count():
            item=l.takeAt(0); w=item.widget()
            if w: w.deleteLater()
        tr=self.pet.tr; lang=QPushButton('中文' if self.pet.c['language']=='en' else 'English'); lang.clicked.connect(self.language); l.addWidget(lang)
        self.preview=QLabel(); self.preview.setFixedHeight(140); self.preview.setAlignment(Qt.AlignCenter); l.addWidget(self.preview)
        l.addWidget(QLabel(tr('本地角色库','Local character library'))); self.combo=QComboBox(); l.addWidget(self.combo); self.refresh()
        self.combo.currentIndexChanged.connect(self.select)
        b=QPushButton(tr('导入图片 · 创建鬼畜角色','Import image · Create glitch pet')); b.clicked.connect(self.create); l.addWidget(b)
        self.progress=QProgressBar(); self.progress.setRange(0,100); l.addWidget(self.progress); self.status=QLabel(tr('本地实时变形 · 不需要 AI','Local real-time deformation · No AI quota')); self.status.setWordWrap(True); l.addWidget(self.status)
        for key,zh,en,lo,hi in [('size','大小','Size',80,360),('head','头部占图片高度 (%)','Head height (%)',15,75),('strength','变形强度 (%)','Intensity (%)',0,100),('sleep','睡眠时间 (0=关闭)','Sleep delay (0=off)',0,180)]:
            label=QLabel(f'{tr(zh,en)}: {self.pet.c[key]}'); l.addWidget(label); slider=QSlider(Qt.Horizontal); slider.setRange(lo,hi); slider.setValue(self.pet.c[key]); slider.valueChanged.connect(lambda v,k=key,a=label,n=tr(zh,en):self.change(k,v,a,n)); l.addWidget(slider)
        top=QCheckBox(tr('始终置顶','Always on top')); top.setChecked(self.pet.c['top']); top.toggled.connect(self.top); l.addWidget(top)
        hint=QLabel(tr('点击：头部跟随鼠标；再次点击任意位置：收回。拖动：旋转。悬停：局部挤压。透明 PNG 效果最佳。','Click: head follows cursor; click anywhere again to retract. Drag: spin. Hover: local pinch. Transparent PNG works best.')); hint.setWordWrap(True); l.addWidget(hint)
        b=QPushButton(tr('关闭设置','Close settings')); b.clicked.connect(self.close); l.addWidget(b); self.update_preview()
    def language(self): self.pet.c['language']='en' if self.pet.c['language']=='zh' else 'zh'; self.pet.save(); self.build()
    def refresh(self):
        self.combo.blockSignals(True); self.combo.clear(); self.combo.addItem(self.pet.tr('选择角色','Choose character'),'')
        for d in sorted(LIB.iterdir()):
            if (d/'original.png').is_file():
                try: name=(d/'name.txt').read_text()
                except OSError: name=d.name
                self.combo.addItem(name,d.name)
        self.combo.setCurrentIndex(max(0,self.combo.findData(self.pet.c['profile']))); self.combo.blockSignals(False)
    def select(self,i): self.pet.load(self.combo.itemData(i) or ''); self.pet.save(); self.update_preview()
    def update_preview(self):
        if self.pet.pix.isNull(): self.preview.setText(self.pet.tr('导入一张图片','Import an image'))
        else: self.preview.setPixmap(self.pet.pix.scaled(300,135,Qt.KeepAspectRatio,Qt.SmoothTransformation))
    def create(self):
        path,_=QFileDialog.getOpenFileName(self,self.pet.tr('选择角色图片','Choose image'),str(Path.home()),'Images (*.png *.jpg *.jpeg *.webp *.bmp)')
        if not path: return
        self.progress.setValue(10); self.status.setText(self.pet.tr('读取图片…','Reading image…')); QApplication.processEvents()
        folder=LIB/uuid.uuid4().hex
        try:
            reader=QImageReader(path); reader.setAutoTransform(True); size=reader.size()
            if size.isValid() and max(size.width(),size.height())>768: size.scale(768,768,Qt.KeepAspectRatio); reader.setScaledSize(size)
            image=reader.read()
            if image.isNull(): raise ValueError(reader.errorString())
            self.progress.setValue(45); self.status.setText(self.pet.tr('准备角色纹理…','Preparing texture…')); QApplication.processEvents()
            folder.mkdir();
            if not image.save(str(folder/'original.png')): raise OSError('Image save failed')
            (folder/'name.txt').write_text(Path(path).stem,encoding='utf-8'); self.progress.setValue(80)
            self.pet.load(folder.name); self.pet.save(); self.refresh(); self.update_preview(); self.progress.setValue(100); self.status.setText(self.pet.tr('创建完成 · 已加入角色库','Created · Added to library'))
        except Exception as e: QMessageBox.warning(self,'DeskPet Glitch',str(e)); self.progress.setValue(0)
    def change(self,k,v,label,name): self.pet.c[k]=v; label.setText(f'{name}: {v}'); self.pet.reset_extension(); self.pet.apply() if k=='size' else self.pet.update(); self.pet.save()
    def top(self,v): self.pet.c['top']=v; self.pet.apply(); self.pet.save()

if __name__=='__main__':
    app=QApplication(sys.argv); app.setApplicationName('DeskPet Glitch'); app.setQuitOnLastWindowClosed(False);
    icon=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parent))/'assets'/'AppIcon.ico'
    if icon.is_file(): app.setWindowIcon(QIcon(str(icon)))
    pet=Pet(); pet.show(); pet.raise_()
    if pet.pix.isNull(): QTimer.singleShot(150,pet.open_settings)
    sys.exit(app.exec_())
