B=open('../n13/base.js').read().split('\n')
pre=B[:42]                       # helpers and characters up to window.prep
prep=B[42:47]; heav=B[89:96]; white=B[98]
prep[0]=prep[0].replace("['b1','tk2','ha3','ci1','ci2','tl1','bp1','ct1','sw1']","['b1','hound','minion','troll','king','trees','whouse','rtower','crib']")
assert "'hound'" in prep[0]
W=open('world.js').read()
S='\n'.join(pre)+'\n'+open('chars.js').read()+'\n'.join(prep)+'\n'+'\n'.join(heav)+'\n'+W+'\n'+white+'\n};\n'
A=open('../n13/act.js').read().split('\n')
keep=[l for l in A[:33] if not l.startswith('const night=') and not l.startswith(('const day=','const school=','const cant=','// Noah on','const sit=','const N=','const kids='))]
# drop the bodies of night()
out=[];skip=False
for l in A[:33]:
    if l.startswith('const night='):skip=True
    elif l.startswith('const heaven='):skip=False
    if skip or l.startswith(('// Noah on','const sit=','const N=','const kids=')):continue
    out.append(l)
rp=[l for l in A if l.startswith('const risePuffs')][0];ps=[l for l in A if l.startswith('const pass=')][0]
open('base.js','w').write(S);open('act.js','w').write('\n'.join(out)+'\n'+rp+'\n'+ps+'\n'+open('shots.js').read())
h=open('../n13/head.js').read()
def r(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a);h=h.replace(a,b)
r("sp:{value:new T.Vector3()}}","sp:{value:new T.Vector3()},ey:{value:9},tn:{value:new T.Vector3(1,1,1)}}")
r("uniform vec3 sp;\n","uniform vec3 sp,tn;uniform float ey;\n")
r("c=A(c*.82);","c=A(c*.82*tn);")
r("c+=fl*vec3(1.2,1.02,.78);","c+=fl*vec3(1.2,1.02,.78);if(ey<8.){float ex2=abs(u.x-.5)*1.25,lid=ey*.62*(1.-ex2*ex2*1.3);float m=smoothstep(lid+.05,lid-.09,abs(u.y-.5+.03*(1.-ey)));c=mix(vec3(.030,.010,.008),c,m);}")
open('head.js','w').write(h)
