from model import *
import base64,zlib,struct,collections
steps=json.loads((temp/'steps.json').read_text(encoding='utf8'))
steps[13]['note']='实装要把白耳夹在曲柄与短舱之间。带曲柄侧用 10 mm，单层耳板用 8 mm。点 A 右前或 B 右后查看两种装法。'
steps[0]['lines'][0]='以两扇平直小窗为前，俯视时机头朝下。每个斜面从内腔装两颗普通螺母。'
steps[12]['lines'][0]='俯视机头朝下，右前与左后为 A，右后与左前为 B。站在臂外端朝机身看，电机座向上。'
steps[14]['note']='桨毂浅沉台朝上，选一片叶尖对准自己，从叶尖看向桨心。A 桨右翼缘高，B 桨左翼缘高。'
M.pop('l')
steps[0]['kit'][1][1]='原版机臂'
steps[0]['note']='刻度在上，挡块在下。原版 P05 的螺母槽在刻度盘底部，先确认支撑已经清除。'
steps[4]['note']='这里只用四颗 M3×30。另留四颗 M3×35 给第 12 步。上下甲之间的暗缝要保留。'
steps[6].update(title='安装 PLA 拨片',lines=['橙色 P20 放在滑架前端，宽指台朝外。两条弹臂逐渐变细，末端小凸头相向，伸向方孔。','从上方穿入两颗 M3×10，在滑架下方各装一颗普通螺母。','只压紧宽指台，让两条弹臂能各自向外微动。'],note='保留两端凸头。看到根部发白、裂纹或松手不回弹时，停用并更换。')
steps[6]['kit'][0][1]='渐变拨片 · PLA'
steps[9]['note']='滑架停在三档中的任意一档。不要长时间停在两档之间，以免 PLA 弹臂持续受弯。若有卡点，先检查方孔和凸头。'
steps[10].update(title='放入两颗螺母',kit=[['P06','短舱',1],['M3','普通六角螺母',2]],lines=['蓝色 · 机臂。把螺母立起来，孔沿机臂。两平边贴槽壁，从刻度盘底部向上推。','橙色 · 短舱。另一颗平放，孔朝上。从侧缝推进去，对准顶部小孔。','先看两处孔口是否都能看见螺纹。蓝色螺母靠短舱侧槽壁，扶住它直到横轴咬合。'],note='两颗均为对边 5.5 mm、厚 2.4 mm 的普通 M3 螺母。蓝色接第 12 步横轴，橙色接第 15 步桨轴。颜色仅作标记。')
steps[11].update(lines=['电机座朝上，机臂底部挡块对准短舱弧槽。把短舱套上轴颈。','给 M3×35 套一片平垫，从短舱外端向机身穿入，轻轻拧进蓝色螺母。','调到没有明显轴向窜动、仍可手拨倾转，指针对准中线。'],note='遇阻退回对孔。普通螺母没有自锁作用，来回拨动十次后复查。若反复松动，换原配 DIN 985 M3 防松螺母，尼龙圈朝机身。')
steps[14]['lines'][2]='桨毂上放平垫，从上向下穿入 M3×20，拧入第 11 步平推到短舱里的橙色螺母。'
steps[17]['note']='联动行程为 ±60°。到档即停，别继续掰动涵道。往返十次回中后，检查四颗水平 M3×35 是否松动。'
meshes={}
raw=bytearray()
for k,m in M.items():
 pts,idx=np.unique(m.astype('float32').reshape(-1,3),axis=0,return_inverse=True)
 meshes[k]=[len(raw),len(pts),idx.size,center(k).round(4).tolist()]
 raw+=pts.tobytes()+idx.astype('<u4').tobytes()
def data(t):
 rows=[]
 def add(j,parts,delta=O,station=None,rot=I):
  for k,p,r,c in parts:
   idx=-1
   if station is not None:
    idx=station
    trans=H(idx)
    p=(p@rot+X*36)@trans;r=r@rot@trans
   rows.append([str(k),j,idx,(*p,*r.flatten(),*(delta if idx<0 else delta@trans)),c])
 add(1,one(1));add(2,one(2),Y*-16);add(2,lower[1:],Y*9);add(2,one(13),-Y*54);add(2,mount[3:],-Y*81)
 add(3,one(19),-Y*24);add(3,mount[1:3],-Y*58)
 add(4,one(3),Y*18);add(4,one(4),Y*38);add(4,upper[2:4],Y*61);add(4,upper[4:],Y*12)
 add(5,shell('s30',13.7),Y*58);add(5,shell('n',-15.9),-Y*29)
 add(9,one(12),-Y*24);add(9,base[2:4],-Y*54);add(9,base[4:],-Z*23)
 h=Y*10*np.sin(np.deg2rad(t))
 add(6,move(one(18),h))
 add(7,move(one(20),h),Y*22);add(7,move(pad[1:3],h),Y*40);add(7,move(pad[3:],h),-Y*16)
 for i in range(4):
  s=(-1)**(i+1);rot=R(-s*t)
  add(1,one(5),X*22,i);add(1,arm()[1:3],X*40,i);add(1,arm()[3:],-X*11,i)
  for part,delta in zip(beam,[Y*14,Y*34,-Y*18]):add(6,move([part],h),delta,i)
  add(11,pivot[:1],-Y*22,i);add(11,one(6),X*22,i,rot);add(11,pod[1:2],X*22+Z*24,i,rot)
  add(12,pivot[1:2],X*34,i);add(12,pivot[2:],X*68,i)
  add(13,one(14),Y*41,i,rot);add(13,ear(-s,'s8',15.5),-Z*s*26,i,rot)
  add(14,crank(s),Z*s*17,i,rot);add(14,ear(s,'s10',17.5),Z*s*38,i,rot)
  add(15,one(7),Y*17,i,rot);add(15,prop(s)[:1],Y*34,i,rot)
  add(15,prop(s)[2:3],Y*47,i,rot);add(15,prop(s)[3:],Y*77,i,rot)
  add(16,one(9),Y*33,i,rot)
  for part,delta in zip(slot,[X*22,X*44,Z*20]):add(17,move([part],h),delta,i)
 def match(k,p):return str(k),tuple(np.round(p,4))
 assert collections.Counter(match(k,x[:12]) for k,j,i,x,c in rows)==collections.Counter(match(k,[*p,*r.flatten()]) for k,p,r,c in full(t))
 for j,step in enumerate(steps,1):assert sum(q for _,_,q in step['kit'])*step['repeat']==sum(1 for row in rows if row[1]==j)
 assert len(rows)==145
 assert [sum(k==s for k,*_ in rows) for s in ('s30','s35','n','w')]==[4,4,38,8]
 def kitcode(k):return ('M3×'+k[1:] if k.startswith('s') else {'n':'普通螺母','w':'平垫片'}.get(k,'P'+k.zfill(2) if k.isdigit() else 'P0'+k))
 for j,step in enumerate(steps,1):
    expected=collections.Counter()
    for k,n,q in step['kit']:expected['普通螺母' if k=='M3' else k]+=q*step['repeat']
    assert expected==collections.Counter(kitcode(k) for k,t0,*_ in rows if j==t0),(j,expected)
 return [[k,j,i,np.round(v,6).tolist(),c] for k,j,i,v,c in rows]
p=home/'output/VR-QUAD-v3-3D.html'
html=(home/'viewer.html').read_text(encoding='utf-8-sig')
p.write_text(html.replace('___DETAIL___',base64.b64encode((home/'output/VR3-steps-11-12-15.png').read_bytes()).decode()).replace('___INFO___',json.dumps([steps,meshes,[data(t) for t in (-60,0,60)]],ensure_ascii=False)).replace('___MESH___',base64.b64encode(zlib.compress(raw)).decode()),encoding='utf8')
print(p,p.stat().st_size)
