from art import *
from PIL import ImageDraw,ImageFont
im=Image.new('RGB',(1500,1240),'#edf2f6')
d=ImageDraw.Draw(im)
ink='#132a40'; blue='#007baf';orange='#cc4b0b';gray='#4a6477'
def label(x,y,s,size=26,c=ink,b=True,align='lm'):
 d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',size),fill=c,anchor=align)
def arr(p,q,c):
 v=unit(a(q)-p);t=a([-v[1],v[0]])
 d.line([tuple(p),tuple(q)],c,6)
 d.polygon([tuple(q),tuple(q-19*v+9*t),tuple(q-19*v-9*t)],c)
def obj(x,parts,view,start,end,c):
 r,xy=render(parts,view,660,290,2,margin=.93)
 r=r.resize((660,290),Image.Resampling.LANCZOS)
 im.paste(r,(x,184),r)
 arr(xy(start)+[x,184],xy(end)+[x,184],c)
label(44,56,'两颗螺母，各管一根轴',42)
label(1450,57,'VR-QUAD   /   11 → 12 → 15',26,gray,True,'rm')
for x in [34,762]:d.rounded_rectangle((x,110,x+704,530),25,'white')
label(65,155,'11 A    机臂 P05   /   普通螺母从底部向上推',28,blue)
label(790,155,'11 B    短舱 P06   /   普通螺母从侧面平推',28,orange)
obj(53,one(5)+move(pivot[:1],-Y*27,c='00a6e5'),(.42,-.49,1),(38,-22,0),(38,-10,0),blue)
obj(782,one(6)+one('n',[64,4.5,29],'ff7426'),(.92,.47,.58),(64,5.7,25),(64,5.7,11.5),orange)
label(385,495,'孔沿机臂，扶住螺母，等第 12 步横轴拧入。',24,gray,False,'mm')
label(1115,495,'孔朝上下，对准顶部小孔。第 15 步用。',24,gray,False,'mm')
d.rounded_rectangle((34,555,1466,1210),25,'white')
label(66,603,'装好后  /  沿中心切开看',30)
label(65,657,'左边靠机身，右边是短舱外端。',23,gray,False)
def xy(x,y):return a([776+(x-52)*14,962-y*14])
def section(it,col):
 k,p,r,c=it
 m=M[k]@r+p
 m=m[(m[:,:,2].min(1)<.023)&(m[:,:,2].max(1)>.023)]
 seg=[]
 for tri in m:
  u=[]
  for i,j in [(0,1),(1,2),(2,0)]:
   f,g=tri[i],tri[j]
   if (f[2]<.023)!=(g[2]<.023):u.append(xy(*(f+(g-f)*(.023-f[2])/(g[2]-f[2]))[:2]))
  if len(u)==2:seg.append(u)
 ss=a(seg)
 for y in range(563,1160):
  sub=ss[(ss[:,:,1].min(1)<=y+.5)&(ss[:,:,1].max(1)>y+.5)]
  t,h=sub[:,0],sub[:,1]
  xs=sorted(t[:,0]+(h[:,0]-t[:,0])*(y+.5-t[:,1])/(h[:,1]-t[:,1]))
  for j in range(0,len(xs)-1,2):
   if xs[j+1]>364:d.line((max(364,xs[j]),y,min(xs[j+1],1150),y),col)
for it,col in zip(one(5)+one(6)+one(7)+one('8A')+pivot[:2]+pod[1:2]+prop(-1)[2:3],['#54687b','#94abba','#b7c8d1','#607689','#00a1d4','#182d43','#ff762c','#182d43']):section(it,col)
def block(x,y,u,v,c):d.rectangle([tuple(xy(x,y)),tuple(xy(u,v))],c)
block(34.5,1.5,69.5,-1.5,blue);block(69.5,2.75,72.5,-2.75,blue)
block(62.5,24.3,65.5,4.3,orange);block(61.25,27.3,66.75,24.3,orange)
arr(a([1300,962]),a([1105,962]),blue)
arr(a([1010,579]),a([1010,720]),orange)
label(1055,605,'15    M3×20  向下拧',27,orange)
label(1130,907,'12    M3×35  向左拧',27,blue)
def line(pts,c):
 d.line(pts,c,3);x,y=pts[-1];d.ellipse((x-6,y-6,x+6,y+6),fill=c,outline='white',width=2)
label(66,768,'A   普通螺母',27,blue);label(66,810,'留在机臂内',23,gray,False)
line([(256,769),(333,769),(591,924)],blue)
label(1160,715,'B   普通螺母',27,orange);label(1160,756,'跟着短舱一起转',23,gray,False)
line([(1140,715),(1117,715),(974,880)],orange)
label(66,990,'机臂固定',26);line([(198,990),(306,990),(413,1016)],ink)
label(1160,1036,'短舱可倾转',26);line([(1139,1036),(1065,1036),(915,1058)],ink)
label(66,1179,'蓝、橙仅用于区分位置。两颗均为普通 M3 螺母，横轴没有自锁作用，试拨后复查松紧。',21,gray,False)
im.save(home/'output/VR3-steps-11-12-15.png')
im.resize((900,744),Image.Resampling.LANCZOS).save(home/'tmp/detail.png')
