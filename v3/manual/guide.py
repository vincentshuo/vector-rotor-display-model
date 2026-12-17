from art import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4,landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from collections import Counter
import hashlib
for n,f in zip('rbmha',['msyh.ttc','msyhbd.ttc','consolab.ttf','arialbd.ttf','arial.ttf']):fm.registerFont(TTFont(n,'C:/Windows/Fonts/'+f))
W,Ht=landscape(A4)
out=home/'output/pdf/VR-QUAD-v3-Assembly.pdf'
cv=Canvas(str(out),pagesize=(W,Ht),pageCompression=1)
cv.setTitle('VR-QUAD v3   /   矢量旋翼展示模型组装手册')
ink='102437';orange='e84916';teal='007776';gray='465e73';paper='eaf0f5';white='ffffff';linecol='c8d6df';hi='19b5b4';light='97aabb'
def rect(x,y,w,h,c,r=0):
 cv.setFillColor(HexColor('#'+c));cv.roundRect(x,Ht-y-h,w,h,r,stroke=0,fill=1)
def txt(x,y,s,sz=12,c=ink,f='r',align=0,maxw=900):
 s=str(s);width=fm.stringWidth(s,f,sz)
 if width>maxw:sz*=maxw/width
 cv.setFillColor(HexColor('#'+c));cv.setFont(f,sz);cv.drawString(x-align*fm.stringWidth(s,f,sz),Ht-y,s)
def stroke(x,y,i,j,c=linecol,w=1,dash=[]):
 cv.setStrokeColor(HexColor('#'+c));cv.setLineWidth(w);cv.setDash(dash);cv.line(x,Ht-y,i,Ht-j);cv.setDash()
def circle(x,y,r,c):
 cv.setFillColor(HexColor('#'+c));cv.circle(x,Ht-y,r,stroke=0,fill=1)
def arrow(p,q,c=orange):
 p=a(p);q=a(q);v=unit(q-p);n=a([-v[1],v[0]]);d=min(9,np.linalg.norm(q-p)/3)
 for col,t in [(white,1.55),(c,1)]:
  stroke(*p,*(q-v*d*.6),col,2.25*t,[4,2] if t==1 and np.linalg.norm(p-q)>33 else [])
  pts=[q+v*(t-1)*2,q-v*d*t+n*.48*d*t,q-v*d*t-n*.48*d*t]
  poly=cv.beginPath();poly.moveTo(pts[0][0],Ht-pts[0][1])
  for i,j in pts[1:]:poly.lineTo(i,Ht-j)
  poly.close();cv.setFillColor(HexColor('#'+col));cv.drawPath(poly,stroke=0,fill=1)
def tag(x,y,s,col=ink,sz=10):
 w=fm.stringWidth(s,'b',sz)+16;rect(x-w/2,y-11,w,21,col,5);txt(x,y+3.5,s,sz,white,'b',.5)
def pointer(x,y,s,p,col=teal):
 stroke(x,y,*p,white,3);stroke(x,y,*p,col,1.3);circle(*p,4,white);circle(*p,2.4,col);tag(x,y,s,col)
def art(parts,view=(.54,.65,1),box=(245,90,579,402),up=Y,m=.91,res=3):
 x,y,w,h=box
 sig=hashlib.md5(str([(k,p.tolist(),r.tolist(),c) for k,p,r,c in parts]+[view,box[2:],list(up),m,res,'35pla']).encode()).hexdigest()
 fp=temp/(sig+'.png')
 if fp.exists():
  mat=np.load(str(fp)+'.npy');xy=lambda p:a([*p,1])@mat
 else:
  im,xy=render(parts,view,w,h,res,up,m);im.save(fp,compress_level=2)
  np.save(str(fp)+'.npy',np.vstack([xy(t)-xy(O) for t in I]+[xy(O)]))
 cv.drawImage(str(fp),x,Ht-y-h,w,h,mask='auto')
 return lambda p:xy(p)+[x,y]
def pic(k,b):
 view={15:(.48,.32,1),17:(1,.2,.35),16:(.23,.43,1),18:(.26,1,.5),19:(.55,.24,1),20:(.26,1,.4),14:(.4,1,.6),2:(.42,-1,.5),5:(.6,.43,1),6:(-.82,.6,1),'8A':Y,'8B':Y}.get(k,(.55,.8,1))
 if str(k).startswith('s'):art([item(k,O,U)],(.35,.49,1),b,m=.85)
 else:art(one(k),view,b,up=-Z if k in ('8A','8B') else Y,m=.85)
names={1:'中框',2:'底甲',3:'顶甲',4:'中央铭牌',5:'机臂',6:'短舱',7:'仿电机','8A':'顺时针桨','8B':'逆时针桨',9:'整流帽',12:'底板',13:'立柱',14:'涵道环',15:'偏心曲柄',16:'传动梁',17:'槽片',18:'滑架',19:'方导轨',20:'弹性拨片','n':'普通螺母','l':'防松螺母','w':'平垫片'}
def code(k):return 'P'+str(k).zfill(2 if type(k)==int else 3) if k in list(names)[:19] else ('M3×'+k[1:] if k.startswith('s') else names[k])
def head(section,title,key=None):
 pg=cv.getPageNumber()
 cv.bookmarkPage('p'+str(pg));cv.addOutlineEntry(str(pg).zfill(2)+'   '+title,'p'+str(pg))
 rect(0,0,W,Ht,white)
 rect(0,0,W,36,ink)
 rect(27,12,12,12,'ff632e',2);txt(48,24,'VR-QUAD   /   v3',13,white,'h');txt(199,23,section,10,'c4d6e2','b')
 txt(813,24,'%02d   /   26'%pg,11,white,'m',1)
 if key is None:txt(29,83,title,26,ink,'b')
def foot(s,title='检查'):
 if 6<=cv.getPageNumber()<=23:steps[-1]['note']=s
 rect(0,535,W,61,ink);rect(27,554,12,12,'20bfb6',3);txt(48,565,title,12,white,'b');txt(110,565,s,12,white,'r',maxw=700)
 cv.showPage()
def note(x,y,s):
 txt(x,y,s,11,gray,'b')
tot=Counter();steps=[]
def step(j,title,kit,lines,n=1,section=None):
 section=section or ('01    /    机身与四臂' if j<=5 else '02    /    悬臂与同步滑架' if j<=10 else '03    /    倾转关节与旋翼' if j<=16 else '04    /    四路联动')
 steps.append(dict(title=title,kit=[[code(k),names.get(k,''),qty] for k,qty in kit],repeat=n,lines=lines));head(section,title,j);rect(232,36,610,499,paper)
 txt(25,96,'%02d'%j,47,orange,'h');txt(94,83,title,18,ink,'b',maxw=128)
 stroke(25,111,207,111);txt(26,133,('本步取件' if n==1 else '每组取件') if kit else '沿用上步总成',11,gray,'b')
 txt(206,134,'× '+str(n)+' 组' if n!=1 else ('PARTS' if kit else ''),12,teal,'b' if n!=1 else 'm',1)
 for i,(k,q) in enumerate(kit):
  tot[k]+=n*q
  x=25+(i%2)*95;y=146+(i//2)*62
  rect(x,y,89,57,'f2f6f8',5);pic(k,(x+6,y+1,64,36))
  txt(x+45,y+50,code(k),10,ink,'b',.5);txt(x+83,y+16,'×'+str(q),10,teal,'h',1)
 yy=152+62*((len(kit)+1)//2)
 for i,l in enumerate(lines):
  yy+=16;circle(34,yy-4,7.3,ink);txt(34,yy-1,str(i+1),9,white,'h',.5)
  buf=''
  for char in l:
   if fm.stringWidth(buf+char,'r',11.2)>160 and char not in '。，、；）°':
    txt(48,yy,buf,11.2);yy+=17;buf=''
   buf+=char
  txt(48,yy,buf,11.2);yy+=12
 if yy>534:print('overflow',j,yy)
def topic(s,t=''):
 txt(254,65,s,13,ink,'b');txt(817,65,t,10,gray,'b',1)
def finish(parts,view,caption='装好后',x=683,y=404,w=137,h=112,up=Y):
 rect(x,y,w,h,white,9);txt(x+10,y+17,caption,9,teal,'b');art(parts,view,(x+4,y+19,w-8,h-21),up=up)
def panel(x,y,w,h,label):
 rect(x,y,w,h,white,9);txt(x+14,y+22,label,11,teal,'b')
def arr(fn,d,e):arrow(fn(d),fn(e))
def mark(fn,p,dx,dy,label,col=teal):
 x,y=fn(p);pointer(x+dx,y+dy,label,(x,y),col)
def tone(parts,c=hi):return move(parts,c=c)
def row(k,q=1):return (k,q)
# 01
rect(0,0,W,Ht,paper);rect(0,0,238,Ht,ink);rect(27,32,19,19,'ff602d',3)
txt(57,48,'VR    /    03',17,white,'h')
txt(25,137,'VR-QUAD',39,white,'h');txt(25,193,'v3',59,'ff6a36','h')
txt(27,246,'矢量旋翼展示模型',21,white,'b');txt(27,282,'组装手册',28,white,'b')
txt(28,308,'ASSEMBLY   MANUAL',13,'acbdcd','m')
for i,(v,l) in enumerate([('045','打印件'),('100','M3 五金'),('018','组装步骤')]):
 yy=411+39*i;stroke(27,yy-23,210,yy-23,'405265',.7);txt(27,yy,v,18,white,'m');txt(210,yy,l,12,white,'b',1)
txt(27,563,'原版 P05    /    M3×35    +    PLA',11,'bbccda','b')
txt(268,49,'K I N E T I C    S E R I E S      /      0 3',11,gray,'m')
art(full(47),(.37,.75,1),(240,58,599,468),m=.98,res=4)
txt(268,555,'四组倾转涵道   ×   一只三档滑架',14,ink,'b')
txt(811,554,'145   PCS',15,teal,'m',1);cv.showPage()
# 02
head('QUICK START     /     开始之前','先认机头，再给四条臂编号')
rect(28,104,470,402,paper,12)
v=art(full(),Y,(51,121,425,368),-Z,.92)
for i,name in enumerate(['右前   A','右后   B','左后   A','左前   B']):
 x,y=v(100*H(i)[0]);tag(x,y,name,teal if i%2==0 else ink)
pointer(262,466,'机头  +Z',v([0,17,47]),orange)
for i,(t,l,d) in enumerate([('01   俯视图中机头朝下','以尖头白甲和橙色拨片为前。','四角名称沿用图纸，按左图贴纸签。'),('02   先分两组对角线','A 组用 P08A，B 组用 P08B。曲柄朝向','请以第 19 页的外端视图为准。'),('03   橙箭头指装入方向','青色或橙色可高亮本步关注的部件。','实物颜色看第 3、4 页。小图各自缩放。'),('04   准备手边工具','2.5 mm 短边内六角、5.5 mm 扳手、','镊子、卡尺和分件盒。全程手拧。')]):
 yy=139+i*97;txt(524,yy,t,15,ink,'b');txt(524,yy+26,l,11.5);txt(524,yy+45,d,11.5);stroke(524,yy+62,811,yy+62)
foot('插销、定位键、挡块和弹片都要保留。只去除能辨认的支撑、加宽边和毛刺。','准备')
counts=Counter(k for k,*_ in full())
for i,group in enumerate([list(names)[:10],list(names)[10:19]]):
 head('INVENTORY     /     清点打印件','机身和旋翼   /   24 件' if not i else '底座、涵道和联动件   /   21 件')
 for j,k in enumerate(group):
  x=28+159*(j%5);y=109+(j//5)*202
  rect(x,y,149,190,paper,9);pic(k,(x+4,y+26,141,114))
  txt(x+10,y+21,code(k),13,ink,'m');txt(x+138,y+21,'× '+str(counts[k]),13,teal,'h',1)
  txt(x+74.5,y+156,names[k],14,ink,'b',.5)
  txt(x+74.5,y+177,('橙色 PLA' if k==20 else '橙色 PLA' if k in [4,9] else '白色 PLA' if k in [2,3,14] else '黑色 PLA'),10,gray,'r',.5)
 if i:
  rect(664,311,149,190,ink,9);txt(680,350,'45',32,white,'h');txt(680,377,'件打印件',16,white,'b')
  for j,s in enumerate(['黑色   33','白色     6','橙色     6']):txt(680,411+23*j,s,12,'d0e3eb','b')
 foot('P08A、P08B 均从带浅沉台的一面看。让一片桨尖对着你，按第 20 页分组。' if not i else 'P10、P11 已退出本版。P20 的两条细臂会弹性变形，保留根部和末端小凸头。','辨认')
# 05
head('HARDWARE     /     五金','把螺丝放在纸上，头下沿对齐基准线')
txt(29,110,'A4 横向按实际大小 100% 打印。先量右下方 50 mm 校准线。仅本页螺杆长度按 1∶1 绘制。',11,gray)
mm=72/25.4
rect(28,137,453,369,paper,9)
for x,s in [(43,'ISO 4762'),(158,'头下长度'),(304,'数量'),(356,'位置')]:txt(x,163,s,11,teal,'b')
stroke(157,175,157,486,orange,1)
for i,(length,usage) in enumerate(zip([8,10,12,16,20,30,35],['涵道单耳侧','铭牌、桥片等','臂根、梁、槽片','方轨前排','桨轴','机身合模','倾转轴'])):
 y=198+46*i
 txt(44,y+5,'M3×'+str(length),14,ink,'b');txt(306,y+5,counts['s'+str(length)],13,ink,'m');txt(355,y+5,usage,11)
 rect(157-3*mm,y-2.75*mm,3*mm,5.5*mm,ink,1)
 rect(157,y-1.5*mm,length*mm,3*mm,'627789')
 for h in np.arange(.5,length,.5):stroke(157+(h-.45)*mm,y+4,157+h*mm,y-4,linecol,.45)
 stroke(157+length*mm,y-8,157+length*mm,y+8,orange,1)
for i,(k,s,d) in enumerate([('n','普通六角螺母','ISO 4032   /   对边 5.5 mm'),('w','平垫片','ISO 7089   /   3.2 × 7 × 0.5 mm')]):
 y=140+93*i;pic(k,(505,y,85,72));txt(602,y+27,s,14,ink,'b');txt(808,y+27,'× '+str(counts[k]),14,teal,'h',1);txt(602,y+53,d,11,gray)
rect(504,327,308,96,paper,8)
txt(518,351,'原版机臂    /    横轴用 M3×35',13,teal,'b')
txt(518,377,'普通螺母不自锁，试拨后复查。若换用原配',11,ink)
txt(518,399,'DIN 985，改备 34 颗普通、4 颗防松螺母。',11,ink)
txt(514,454,'校准线    50 mm',11,teal,'b');stroke(515,481,515+50*mm,481,ink,1)
for i in range(11):stroke(515+5*i*mm,481,515+5*i*mm,481-(6 if i%2 else 12),ink)
foot('54 颗螺丝  +  38 颗普通螺母  +  8 片平垫片  =  100 件。圆柱头不计入长度。','合计')

step(1,'装四条机臂',[(1,1),(5,4),('s12',8),('n',8)],['让 P01 两个平直小窗朝前。每个斜面从内腔放入两颗普通螺母。','将机臂的两个定位键对准键槽，刻度弧朝上，挡块朝下。','从臂侧穿入两颗螺丝。用短边内六角交替拧紧，另三臂同样安装。'])
topic('一处放大  /  四角相同','中框只取 1 件')
v=art(one(1)+move(one(5),X*25)+bolts('n',[(-24,0,z) for z in (-10,10)],U,hi)+bolts('s12',[(46,0,z) for z in (-10,10)],U,'f77c34'),(.48,.95,1),(244,83,564,335),m=.95) if False else None
localcore=move(one(1),-36*X,H(0).T)
v=art(localcore+move(one(5),X*22)+bolts('n',[(-24,0,z) for z in (-10,10)],U,hi)+bolts('s12',[(43,0,z) for z in (-10,10)],U,'f77c34'),(.33,1.45,1),(237,73,590,318),m=.95)
for z in [-10,10]:
 arr(v,(-20,0,z),(-7,0,z));arr(v,(31,0,z),(26,0,z))
arr(v,(21,9,0),(0,9,0));mark(v,(-24,0,10),-40,80,'内侧螺母')
finish(one(1)+four(arm()),Y,'四臂就位',644,365,177,155,-Z)
foot('两处定位键都进入凹槽。四只刻度盘的开槽口都朝底面，法兰不歪斜。')
step(2,'固定后排',[(2,1),(13,1),('s10',2),('n',4)],['底甲的尖头朝前，四只矮脚朝下。把四颗螺母放进内侧的正方形孔阵。','让立柱的榫头偏向机尾，方托盘贴住底甲。扶住内侧螺母。','仅从下方拧入靠机尾的两颗短螺丝。前排两孔留给方轨。'])
topic('从机尾看，暂不装底板','前排两颗螺母先扶住')
rear=pair('s10',-19,18,-18,D)
v=art(one(2)+tone(move(lower[1:],Y*18))+one(13,-Y*26)+move(rear,-Y*49),(.25,.35,-1),(245,76,516,403))
for x in [-18,18]:
 for z in [18,-18]:arr(v,(x,1,z),(x,-11,z))
 arr(v,(x,-57,-18),(x,-47,-18))
mark(v,(0,-15,47),-89,-17,'尖头');finish(lower+one(13)+rear,(.7,-1,.7),'仰视  /  后排',663,385,156,131)
foot('正方形四角是托盘孔。靠外沿、呈十字分布的四个孔留给后面的机身长螺丝。')
step(3,'固定前排',[(19,1),('s16',2)],['托住底甲，找到托盘靠机头的两孔。将 P19 的横板贴在托盘下。','方轨竖直向下，三对浅槽靠机头。用两颗 16 mm 螺丝向上穿入。','从内侧扶住前排螺母。四颗螺丝分次收紧，确认螺母都没翘起。'])
topic('从机头下方看','后排 10 mm    /    前排 16 mm')
support=lower+one(13)+rear
v=art(support+tone(one(19,-Y*19))+pair('s16',-77,18,18,D),(.55,-.46,1),(249,77,560,420))
for x in (-18,18):
 arr(v,(x,-60,18),(x,-46,18));arr(v,(x,-40,18),(x,-23,18))
mark(v,(6,-65,23),85,-22,'三档凹槽');finish(support+mount[:3],(1,.16,.22),'侧看两根立柱',674,386,145,132)
foot('方轨在前，斜柱在后。先不装 P12，方轨下端要留给滑架穿入。')
step(4,'组装顶甲',[(3,1),(4,1),('s10',2),('n',2)],['找到顶甲有圆形沉台的一面。将橙色铭牌的小圆柱朝下放进中心孔。','转动铭牌对齐两个小孔。两颗螺丝从字面穿下，背面各托一颗普通螺母。','先让两颗都咬住，再交替拧紧。'])
topic('铭牌单独装好，再合壳','铭牌沿用 V2 字样')
v=art(one(3)+one(4,Y*22)+pair('s10',62,10.5)+tone(pair('n',-13,10.5)),(.14,.37,1),(247,78,538,428))
for x in (-10.5,10.5):
 arr(v,(x,51,0),(x,42,0));arr(v,(x,-9,0),(x,9,0))
arr(v,(0,33,10),(0,17,10));finish(upper,(0,-1,.25),'背面两颗螺母')
foot('铭牌落入沉台，四扇透视窗无遮挡。背面两个螺母需要在合壳前锁好。')
step(5,'合拢机身',[('s30',4),('n',4)],['托稳底甲和立柱。中框的两扇平直小窗对准白甲尖头，插入定位销。','上甲尖头与底甲同向。将四颗长螺丝从顶面四周的沉孔穿下。','底面四个六角窝各放一颗普通螺母。按对角顺序分次拧紧。'])
topic('让上下两个尖头重合','为看清孔位，主图省略四条臂')
v=art(one(1)+move(upper,Y*37)+move(support+mount[:3],-Y*32)+shell('s30',89)+tone(shell('n',-65)),(.39,.43,1),(254,70,546,449))
for x,z in [(31.5,0),(-31.5,0),(0,31.5),(0,-31.5)]:
 arr(v,(x,59,z),(x,51,z));arr(v,(x,-61,z),(x,-49,z))
arr(v,(0,44,43),(0,-42,43));finish(frame+one(13)+mount,(.3,.77,1),'四臂保持安装',639,368,181,148)
foot('上下甲边缘的内收暗缝是造型特征。定位面贴合后就停手，别为消掉暗缝而继续拧。')
step(6,'梁根就位',[(18,1),(16,4),('s12',4),('n',4)],['滑架方孔朝前，U 形缺口朝后。让凸起的方套朝上，两块小止挡朝下。','把每根梁较薄的舌片搭在角孔上，贴住单侧小挡肩。长梁沿对角线向外。','从上穿螺丝，底下托住螺母。先松装，四根梁摆正后再拧紧。'],section='02    /    悬臂与同步滑架')
topic('四个角各装一根梁','俯视图机头朝下')
v=art(one(18)+four(tone(one(16,Y*17))+one('s12',[2,-4,0])+[item('n',[2,-72,0],D)]),(.12,1,.59),(243,83,580,371),m=.98)
for i in range(4):
 r=38*H(i)[0]
 arr(v,r-Y*17,r-Y*26);arr(v,r-Y*33,r-Y*47);arr(v,r-Y*68,r-Y*53)
finish(one(18)+four(beam),Y,'俯视  /  四梁成 X',679,381,141,139,-Z)
foot('四根梁末端的螺母窗全部朝外。槽片暂时放一边，等偏心销就位再装。')
step(7,'安装拨片',[(20,1),('s10',2),('n',2)],['把橙色 PLA 拨片放在滑架前端。宽指台朝外，两个小凸头相向，伸向方孔。','从上方穿入两颗螺丝，下面各装一颗普通螺母。','只压紧指台，别让薄弹臂夹在螺丝头下。'])
topic('方孔前方的两只弹臂','此处省略四根传动梁')
v=art(one(18)+one(20,Y*25)+pair('s10',1,10,42)+pair('n',-69,10,42,D),(.4,.86,1),(244,75,544,423))
for x in [-10,10]:
 arr(v,(x,-10,42),(x,-20,42));arr(v,(x,-25,42),(x,-47,42));arr(v,(x,-65,42),(x,-53,42))
finish(one(18)+pad,Y,'凸头对称',644,356,175,161,-Z)
foot('保留两个凸头。PLA 弹臂若发白或不回弹就停用检查。停放时请落在档位上，避免弹臂持续受弯。')
step(8,'套入滑架',[],['扶稳机身，先让两组对角梁与四条机臂上下对齐。','从方轨自由端向上套入滑架。U 形开口绕过斜柱，橙色指台对着机头。','轻扶两个弹臂越过轨端，慢慢移到中间凹槽。遇阻先退出检查。'])
topic('沿方轨向上推入','底板仍未安装  /  图中省略机臂')
v=art(core+one(13)+mount+move(slide,-Y*52),(.32,.31,1),(237,74,590,402),m=.97)
arr(v,(0,-90,19),(0,-64,19))
mark(v,(0,-98,45),-75,43,'朝机头')
finish(one(18)+pad+one(19),(1,.29,.59),'对准中间槽',676,378,143,140)
foot('中档时四根梁平行于托盘。若已经装好底板，先拆底板，导轨下方只有约 1 mm 空隙。')
step(9,'装底板',[(12,1),('s10',2),('n',2)],['将两颗普通螺母从斜柱底部的后侧横槽推入，平边贴槽壁，对准下方孔。','底板文字朝机头，矩形榫槽朝上。把斜柱下端榫头放入槽内。','托住整机，从板底两处沉孔向上拧入螺丝。'])
topic('后侧装螺母，底面穿螺丝','放大立柱下端  /  其余部件省略')
v=art(one(13)+tone(pair('n',-62.5,7,-57))+one(12,-Y*30)+pair('s10',-124,7,-33.5,D),(.54,.31,-1),(238,72,539,445))
for x in [-7,7]:
 arr(v,(x,-61,-53),(x,-61,-37));arr(v,(x,-113,-33.5),(x,-102,-33.5))
arr(v,(0,-94,-33.5),(0,-69,-33.5))
finish(base,(.8,.35,1),'前侧有铭文',650,371,169,147)
foot('将底板放到平桌上，确认不晃。两颗螺丝头都应收在底面沉孔内。')
step(10,'检查滑架',[],['一手扶住底座，另一手轻推橙色指台。此时四条梁应一起升降。','先找中档，再试相邻两档。观察滑架后部是否避开斜柱。','回到中档。确认滑架下方的螺丝端部都没有擦到底板。'])
topic('先看下半部是否能独立滑动','倾转机构尚未接入')
v=art(base+slide+mount+frame,(.57,.28,1),(245,96,571,318),m=.98)
p=v((0,-46,45));arrow(p+[9,-3],p+[9,-38]);arrow(p+[9,4],p+[9,34])
for i,(dy,s) in enumerate([(8.66,'上档'),(0,'中档'),(-8.66,'下档')]):
 x=249+191*i;panel(x,405,180,113,s);art(one(19)+move(one(18)+pad,Y*dy),(.93,.1,.47),(x+27,409,146,102))
foot('试装顺序按几何推演。若升降发涩，检查方孔残留支撑和弹片位置，先排除卡点再接四路。')

step(11,'预埋螺母',[(6,1),('n',2)],['A 螺母立起，孔沿机臂，两平边贴槽壁。从刻度盘底部向上推。','B 螺母平放，孔朝上。从短舱侧缝平推，对齐顶部小孔。','A 靠短舱侧槽壁，扶住到螺丝咬合。两处孔里都应看见螺纹。'],4)
topic('每条臂用两颗普通 M3 螺母','青色标出装入位置')
panel(247,82,576,201,'A    /    机臂底部，向上塞入')
v=art(one(5)+move(tone(pivot[:1]),-Y*24),(.4,-.47,.95),(260,95,424,185),m=.96)
arr(v,(38,-19,0),(38,-10,0))
art(pivot[:1],(.85,.32,1),(691,114,105,90),m=.85);tag(743,230,'A  /  孔水平')
panel(247,295,576,217,'B    /    短舱侧面，平推进去')
v=art(one(6)+tone(one('n',[64,4.5,28])),(.92,.47,.58),(255,310,423,195))
arr(v,(64,5.7,24),(64,5.7,11.5))
pic('n',(696,323,99,94));tag(745,450,'B  /  孔竖直')
foot('A 留在机臂，接第 12 步的 M3×35。B 随短舱转动，接第 15 步的 M3×20。若 A 用防松螺母，尼龙圈朝机身。')
step(12,'连接倾转轴',[('w',1),('s35',1)],['让短舱圆形电机座朝上。底部挡块对准弧槽，把短舱套上机臂轴颈。','给 M3×35 套一片平垫。从短舱外端向机身穿入，拧进 A 螺母。','拧到轴向不明显晃动、手拨仍顺畅。把指针对到正中刻线。'],4)
topic('水平长轴  /  从短舱外端向内穿','图中省略机身')
v=art(one(5)+pivot[:1]+move(pod[:2],X*25)+tone(move(pivot[1:2],X*45))+move(pivot[2:],X*92),(.4,.43,1),(241,80,591,228),m=.96)
arr(v,(67,0,0),(54,0,0));arr(v,(125,0,0),(115,0,0));arr(v,(111,0,0),(100,0,0))
panel(249,318,278,199,'A    /    挡块在下方')
v=art(one(5),X,(265,342,241,158));mark(v,(47,-9,0),73,9,'挡块')
panel(540,318,282,199,'B    /    弧槽开在内端面')
v=art(one(6),-X,(556,343,231,157));mark(v,(44,-9,0),80,5,'弧槽')
foot('遇阻先退回对孔。普通螺母不自锁，试拨十次回中后复查松紧。若反复松动，换用原配 DIN 985 M3 防松螺母。')
step(13,'落下涵道',[(14,1),('s8',2)],['分清 A、B 两组。站在臂外端朝机身看，电机座向上。','将白环从上方放下，双耳夹在短舱两侧。先装没有曲柄的一侧。','A 组在左侧用两颗 8 mm；B 组在右侧用两颗 8 mm。先轻轻带住。'],4)
topic('先装短螺丝的一侧','A 组示例  /  暂不放仿电机')
v=art(one(5)+pod[:2]+pivot+one(14,Y*36)+tone(ear(1,'s8',36)),(.8,.53,1),(249,80,562,364),m=.97)
for z in [-13.5,13.5]:arr(v,(64,30,z),(64,6,z))
for x in [58,69]:arr(v,(x,0,27),(x,0,14))
tag(395,473,'A    左侧 8 mm   /   右侧留空',teal,11);tag(674,473,'B    右侧 8 mm   /   左侧留空',ink,11)
foot('短舱为 Ø2.8 mm 盲孔。先手拧试咬合，若螺纹打滑或提前顶住，停下检查孔深和残料。')
step(14,'对角翻装',[(15,1),('s10',2)],['把曲柄叠在另一侧白色耳板外。销伸向臂外端，拱桥让开白色斜撑。','A 组销在右，桥从下方绕过。B 组销在左，桥从上方绕过。','穿入两颗 10 mm 螺丝。确认贴平后，两侧交替拧紧。'],4)
topic('从臂外端正对螺丝头，看向机身','四个短舱都先回到零位')
for i,s in enumerate([-1,1]):
 x=247+i*293
 panel(x,81,284,218,['A    右前、左后','B    右后、左前'][i])
 unit0=pod[:2]+pivot+one(14)+tone(crank(s))+ear(-s,'s8',15.5)+ear(s,'s10',17.5)
 v=art(unit0,X,(x+2,112,280,130),m=.94)
 mark(v,(85,0,10*s),-58*s,40,'偏心销')
 txt(x+142,282,['左  8     /     右  10  +  曲柄','左  10  +  曲柄     /     右  8'][i],11,ink,'b',.5)
 panel(x,308,284,208,['A    拱桥在下','B    拱桥在上'][i])
 v=art(tone(crank(s))+ear(s,'s10',34)+one(6),(.58,.44,s),(x+3,338,277,167))
 for xx in [58,69]:arr(v,(xx,0,24*s),(xx,0,18*s))
foot('下图为看清曲柄而省略了白环，实装要夹住白耳。带曲柄侧用 10 mm，单层耳板用 8 mm。')
step(15,'放入桨叶',[(7,2),('8A',1),('8B',1),('w',2),('s20',2)],['每组含 A、B 各一片桨。电机底凹套入短舱顶端凸台。','A 桨装右前和左后，B 桨装右后和左前。桨毂有浅沉台的一面朝上。','每轴从上放一片平垫，再穿 M3×20，拧入短舱里的 B 螺母。'],2)
topic('一根轴的装配顺序','两组共 4 根轴  /  省略白环和曲柄')
v=art(pod[:2]+one(7,Y*11)+one('8A',Y*30)+tone(one('w',[64,69,0]))+one('s20',[64,103,0]),(.59,.41,1),(238,80,415,436),m=.96)
for y1,y2 in [(82,70),(67,54),(49,35),(19,10)]:arr(v,(64,y1,0),(64,y2,0))
mark(v,(64,69,0),-70,0,'平垫')
for i,k in enumerate(['8A','8B']):
 y=94+208*i;panel(643,y,178,194,code(k)+'    /    '+['A 组','B 组'][i]);pic(k,(648,y+23,168,113));stroke(711,y+149+(-1)**i*5,752,y+149-(-1)**i*5,teal,3);circle(752 if i==0 else 711,y+144,4,orange);txt(732,y+179,['朝你的叶片，右边高','朝你的叶片，左边高'][i],11,ink,'b',.5)
foot('浅沉台朝上，选一片叶尖对准自己，从叶尖看向桨心。A 桨右翼缘高，B 桨左翼缘高。')
step(16,'扣整流帽',[(9,1)],['每片桨先慢转一圈。若被压住，先查垫片、轴肩和孔口毛刺。','确认顺畅后，用手托住桨毂。让橙帽卡环对准浅沉台，沿轴线轻压。','轻拨桨根。整流帽和桨应一起转，中心螺丝保持不动。'],4)
topic('只按中心，别压细叶片','卡环有设计过盈')
hub=pod+prop(-1)[:1]+prop(-1)[2:]
v=art(hub+one(14)+one(9,Y*31),(.22,.62,1),(237,75,591,359),m=.99)
arr(v,(64,53,0),(64,29,0))
mark(v,(64,56,0),80,-5,'整流帽')
finish(one(9),(.5,-.86,1),'翻看底面卡环',657,375,159,140)
tag(408,476,'Ø9.70  卡环     /     Ø9.65  沉台',ink,11)
foot('直径名义过盈 0.05 mm。若卡环不入、发白或帽底擦垫片，停下检查尺寸，不要用胶粘住桨轴。')
step(17,'接入横槽',[(17,1),('s12',1),('n',1)],['滑架回中，四只指针对零。将普通螺母侧推入梁末端的小矩形窗。','让槽片双爪朝内，横槽在上。沿机臂方向从外向内推，同时套住偏心销和梁端。','从外侧穿入螺丝，拧入梁端螺母。先接一对对角，再接另一对。'],4)
topic('让销入槽，同时让双爪夹住梁端','A 组示例  /  为清晰省略白环和桨')
v=art(one(6)+one(7)+tone(crank(-1))+one(16)+move(one(17),X*23)+move(slot[1:2],X*48)+move(tone(slot[-1:]),Z*21),(.83,.32,1),(242,75,453,416))
arr(v,(102,0,-10),(85,0,-10));arr(v,(98,-46,0),(80,-46,0));arr(v,(119,-46,0),(108,-46,0))
arr(v,(75,-46,17),(75,-46,4))
mark(v,(85,0,-10),-59,-41,'销头')
finish(tone(crank(-1))+one(17)+[slot[1]],X,'外端看销位',680,339,137,176)
foot('销穿出槽片约 1 mm，不配螺母。中档时销靠近槽的一端，别强行把销移到横槽中央。')
step(18,'第一次联动',[],['扶稳底板，用指腹轻推橙色拨片。先从中档移动一点，观察四个销能否同时滑动。','依次尝试上档、回中、下档、回中。对角两舱同向，相邻两舱反向。','到档即停。若有一侧停住，先回中排查。不要掰单只涵道带动整机。'])
topic('联动后只拨橙色指台','上档示意  /  约 60°')
v=art(full(60),(.39,.69,1),(236,77,601,406),m=.96,res=4)
mark(v,(0,-37.6,46),-98,63,'唯一倾转输入')
foot('四路联动目标为 ±60°。单关节的 ±90° 硬限位不适用于已接入滑架的整机。')

(temp/'steps.json').write_text(json.dumps(steps,ensure_ascii=False),encoding='utf8')
assert tot==counts and sum(counts.values())==145
head('FUNCTION     /     联动检查','三档对照   /   从上方看四个白环')
for i,(theta,t,des,ang) in enumerate([(60,'上档','收窄左右宽度','A  +60°     B  −60°'),(0,'中档','四环平放','A    0°      B    0°'),(-60,'下档','收窄前后长度','A  −60°     B  +60°')]):
 x=27+i*266
 rect(x,107,255,388,paper,10)
 txt(x+15,140,t,16,ink,'b');txt(x+240,139,des,11,teal,'b',1)
 art(full(theta),Y,(x+1,163,253,239),-Z,.93)
 txt(x+127,428,ang,14,ink,'b',.5)
 txt(x+127,460,['上移 8.66 mm','基准位 0 mm','下移 8.66 mm'][i],12,teal,'b',.5)
foot('角度与行程为设计值。每档逐桨轻拨一圈，观察环壁、斜撑和槽片之间的间隙。换档无须用力压到底。','试装')
head('SERVICE     /     局部返修','遇到卡点，先定位是哪一路')
for j,(ks,title,first,second,num) in enumerate([
 ([one(5)[0],one(6)[0]],'短舱转不动','先卸该臂槽片，托住短舱。检查挡块是否进槽，水平垫片是否漏装。','若松开一点阻尼螺丝仍发涩，拆出止口检查支撑残留。','11–12'),
 (one(14)+hub,'桨叶擦环','取下整流帽，检查电机是否落座、平垫是否在桨上方。','再检查白环是否变形，两侧耳板是否都贴平。','13–16'),
 (one(19)+pad+one(18),'拨片发硬或不回位','托住滑架，拆下四片槽片，单独试推。方孔里不应残留整片支撑。','查看弹臂根部是否发白。出现裂纹就更换拨片。','07–10'),
 (one(17)+crank(1),'一只环反向或落后','回中后，从臂外端确认销位。右前、左后在右，另一对在左。','检查销是否穿槽、梁根是否松动，确认横槽两端都无毛刺。','14、17'),
 (one(15)+one(6),'耳板贴不紧','区分单耳侧 8 mm 和带曲柄侧 10 mm，检查孔底残料。','如螺丝空转，先拆检孔壁，不要继续加力或换更长螺丝。','13–14')]):
 y=112+81*j
 if j%2==0:rect(26,y,788,79,paper,7)
 art(ks,(.75,.48,1),(33,y+4,100,70))
 txt(143,y+32,title,13,ink,'b');txt(143,y+54,'步骤  '+num,10,teal,'b')
 txt(321,y+31,first,11.2,maxw=479);txt(321,y+54,second,11.2,gray,maxw=479)
foot('拆联动件时先支住滑架，按 17 → 14 的顺序退槽片和曲柄。拆整座导轨前先卸底板，再退出滑架。','拆卸')
head('FINAL CHECK     /     完工记录','最后检查   /   让每一档都能停稳')
rect(26,112,420,389,paper,10)
art(full(-32),(-.52,.54,1),(29,123,413,330),m=.97)
txt(236,476,'VR-QUAD    /    v3    +    SYNCHRONIZER',12,gray,'m',.5)
for i,t in enumerate(['底座平稳，底面两颗螺丝没有凸出。','四轴回中，复查四颗 M3×35 无松动。','上、中、下三档均能停住，不用顶死。','对角同向、相邻反向，四只销均在槽内。','三档逐桨拨一圈，不碰环、不擦槽片。','所有帽盖牢靠，弹臂与销根没有裂纹。']):
 y=144+42*i
 rect(474,y-12,13,13,teal,2);rect(475.4,y-10.6,10.2,10.2,white,1)
 txt(501,y,t,12,ink,'r')
stroke(474,382,805,382)
txt(474,412,'装配日期',11,gray,'b');stroke(537,414,804,414)
txt(474,459,'复查记录',11,gray,'b');stroke(537,461,804,461);stroke(474,494,804,494)
foot('按 v3 总装清单和打印网格绘制。图中五金简化，分解距离为示意。装配路径、打印公差和手感待实物复核。','版本')

cv.save();print('remaining',counts-tot,tot-counts)
