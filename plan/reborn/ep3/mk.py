b=open('../n14/base.js').read();i=b.rindex('};')
b=b.replace("'rtower','crib']","'rtower','crib','chair','door','lant']");i=b.rindex('};')
b=b[:i]+open('night.js').read()+b[i:]
A=open('../n14/act.js').read();A=A[:A.index('const SH=[')]
h=open('../n15/head.js').read()
def r(a,c):
    global h
    assert a in h,a;h=h.replace(a,c)
r("ey:{value:9},ao:","ey:{value:9},rg:{value:new T.Vector4(.5,.5,0,0)},ao:")
i=h.index('const fin=');f=h[i:]
f=f.replace('void main(){float d=D(u)','uniform vec4 rg;vec2 U0(){vec2 q=u-rg.xy;q.y*=1.7778;float l=length(q)+1e-4,w=exp(-pow((l-rg.z)*9.,2.));vec2 o=q/l*w*rg.w;o.y/=1.7778;return u-o;}\nvoid main(){vec2 u=U0();float d=D(u)',1)
assert 'U0();float' in f;h=h[:i]+f
open('head.js','w').write(h)
open('tail.js','w').write(open('lib.js').read()+b+A+open('shots.js').read())
