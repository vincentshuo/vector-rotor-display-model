from pathlib import Path
from PIL import ImageDraw, ImageFont
src=Path(__file__).with_name('art.py').read_text(encoding='utf-8-sig').split("if __name__")[0]
exec(src.replace('mid=(vv.min(0)+vv.max(0))/2','mid=target@cam').replace('depth=max(w,h)/z+dim[2]*1.3','z=px; depth=550.'))
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',n)
ink='#122b40'; teal='#007976';red='#c4410d'
base20=M[20].copy()
def frame(theta,up):
 global px,target
 u=10*math.sin(math.radians(theta))
 im=Image.new('RGB',(1100,560),'#edf3f6')
 d=ImageDraw.Draw(im)
 def text(x,y,t,size=20,c=ink,an='lm'):
  d.text((x,y),t,font=font(size),fill=c,anchor=an)
 d.rectangle((0,0,1100,71),fill=ink)
 text(25,34,'VR-QUAD   /   联动操作',26,'white')
 text(1075,34,'中档' if theta==0 else ('上档' if theta==60 else '下档') if abs(theta)==60 else ('上移' if up else '下移'),23,'white','rm')
 text(25,102,'01   从机头看，扶稳底座',22)
 text(554,102,'02   前端特写  ·  两颗螺丝保持锁紧',22)
 d.rounded_rectangle((18,133,514,461),14,fill='white')
 d.rounded_rectangle((536,133,1082,461),14,fill='white')
 # Illustrative free flexure deflection between detents
 p=M[20]=base20.copy()
 t=np.clip((39-p[:,:,2])/15,0,1)
 delta=np.clip(min(abs(u),8.660254-abs(u))-.02,0,.6)
 p[:,:,0]+=np.sign(p[:,:,0])*delta*t*t*(3-t)*.5
 va.cache_clear()
 target=a([0,-11,0]);px=1.57
 r,xy=render(full(theta),(.05,.195,1),494,320,2)
 r=r.resize((494,320),Image.Resampling.LANCZOS);im.paste(r,(19,136),r)
 x,y=xy([0,-48+u,46])+[19,136]
 d.ellipse((x-32,y-24,x+32,y+24),outline='#ff6a2f',width=3)
 target=a([0,-45,28]);px=5.55
 parts=move(one(18)+pad,Y*u)+move(one(19),c='0b9896')+one(13)+one(12)
 r,xy=render(parts,(.42,.24,1),544,322,2)
 r=r.resize((544,322),Image.Resampling.LANCZOS);im.paste(r,(537,136),r)
 x,y=xy([0,(-52.0 if up else -44.6)+u,44])+[537,136]
 a1=1 if up else -1
 color='#fc5b18'
 for c,b in [('white',3),(color,0)]:
  d.line((x,y+a1*16,x,y+a1*65),fill=c,width=8+b*2)
  d.polygon([(x,y+a1*(2-b)),(x-13-b,y+a1*(22+b)),(x+13+b,y+a1*(22+b))],fill=c)
 text(26,492,'看白环  ·  对角同向，相邻反向',20)
 text(26,530,'青色为固定方轨，示意图省略部分零件。',16,teal)
 text(550,492,'向上托  /  托橙色横条正下方的黑色板' if up else '向下按  /  按两颗螺丝中间的橙色横条',22,red)
 text(550,530,'橙色和黑色一起移动，从中档到任一侧约 8.7 mm。',17)
 return im
out=home/'output/VR3-operation.gif'
frames=[frame(x,True) for x in range(-60,61,5)]
down=[frame(x,False) for x in range(60,-61,-5)]
imgs=frames[12:]+down+frames[:12]
imgs[0].save(temp/'op0.png');imgs[13].save(temp/'op1.png')
imgs[0].save(out,save_all=True,append_images=imgs[1:],duration=[1150 if i in (0,13,25) else 700 if i in (12,37,38) else 80 for i in range(len(imgs))],loop=0,disposal=2)
print(out.stat().st_size)
