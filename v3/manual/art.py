from model import *
ctx=gl.create_standalone_context()
pr=ctx.program(vertex_shader="""#version 330
uniform mat4 transform;
in vec3 v;
out vec3 pos;
void main(){gl_Position=transform*vec4(v,1);pos=gl_Position.xyz;}
""",fragment_shader="""#version 330
in vec3 pos;
uniform vec3 color;
uniform vec3 ratio;
out vec4 fc;
void main(){
 vec3 n=normalize(cross(dFdx(pos*ratio),dFdy(pos*ratio)));
 vec3 l=normalize(vec3(-.45,.75,.6));
 float d=max(0.,dot(l,n));
 float spec=pow(max(0.,dot(n,normalize(l+vec3(0,0,1)))),20.);
 float rim=pow(1.-n.z,3.);
 fc=vec4(color*(.59+.43*d+.048*n.y)+vec3(.13*spec+.095*rim),1.);
}
""")
post=ctx.program(vertex_shader="""#version 330
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(2*uv-1,0,1);}
""",fragment_shader="""#version 330
uniform sampler2D col,dep;
in vec2 uv;
out vec4 fc;
void main(){
 vec2 dv=1./textureSize(dep,0);
 vec4 c=texture(col,uv);
 float d=texture(dep,uv).r;
 if(c.a<.2){fc=vec4(0);return;}
 float edge=0.,ao=0.;
 for(int i=0;i<8;i++){
  float t=float(i)*.785398;
  vec2 off=vec2(cos(t),sin(t))*dv;
  float s=texture(dep,uv+off*1.85).r;
  edge=max(edge,smoothstep(3.,11.,abs(s-d)/dv.x));
  for(int j=1;j<=4;j++){
   float rad=pow(2.,float(j)+.7);
   float dz=(d-texture(dep,uv+off*rad).r)/dv.x;
   ao+=smoothstep(rad*.13,rad*1.18,dz)*(1.-smoothstep(60.,230.,dz));
  }
 }
 fc=vec4(mix(c.rgb*(1.-ao*.026),vec3(.066,.113,.168),edge*.76),1.);
}
""")
quad=ctx.vertex_array(post,[])
@lru_cache(None)
def va(k):
 return ctx.vertex_array(pr,[(ctx.buffer(M[k].astype('f4').tobytes()),'3f','v')])
def render(items,view,w,h,scale=3,up=Y,margin=.9,framing=None):
 f=unit(a(view));r=unit(np.cross(up,f));u=np.cross(f,r)
 cam=a([r,u,f]).T
 def verts(k):
  v=M[k].reshape(-1,3)
  return v[::max(1,len(v)//20000)]
 vv=np.vstack([verts(k)@(ro@cam)+p@cam for k,p,ro,c in items])
 mid=(vv.min(0)+vv.max(0))/2
 dim=np.ptp(vv,axis=0)
 z=margin*min(w/max(.01,dim[0]),h/max(.01,dim[1]))
 depth=max(w,h)/z+dim[2]*1.3
 if framing is not None:
  target,z=framing
  mid=target@cam
  depth=550.
 def xy(p):return (a(p)@cam-mid)[:2]*[z,-z]+a([w,h])/2
 wh=(round(w*scale),round(h*scale))
 col=ctx.texture(wh,4);dep=ctx.depth_texture(wh);dep.compare_func=''
 for t in (col,dep):t.repeat_x=t.repeat_y=False;t.filter=(gl.NEAREST,gl.NEAREST)
 fb=ctx.framebuffer([col],dep);fb.use();fb.clear()
 ctx.enable_only(gl.DEPTH_TEST)
 fact=a([2*z/w,2*z/h,-2/depth]);pr['ratio'].value=tuple(1/fact)
 for k,p,ro,c in items:
  mat=np.eye(4,dtype='f4')
  mat[:3,:3]=(ro@cam)*fact
  mat[3,:3]=(p@cam-mid)*fact
  pr['transform'].write(mat.tobytes());pr['color'].value=tuple(v/255 for v in bytes.fromhex(c))
  va(k).render()
 out=ctx.simple_framebuffer(wh,components=4);out.use()
 ctx.disable(gl.DEPTH_TEST)
 col.use(0);dep.use(1);post['col'].value=0;post['dep'].value=1
 quad.render(vertices=3)
 im=Image.frombytes('RGBA',wh,out.read(components=4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 for t in (out,fb,col,dep):t.release()
 return im,xy
if __name__=='__main__':
 im,xy=render(full(49),(.42,.72,1),810,520,1.5)
 bg=Image.new('RGB',im.size,'#eef2f6');bg.paste(im,mask=im.getchannel('A'));bg.save(temp/'test.png')
