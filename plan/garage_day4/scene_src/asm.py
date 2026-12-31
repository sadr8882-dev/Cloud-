import re
p=open('part4.js').read()
def r(a,b,n=1):
    global p
    assert p.count(a)==n,(p.count(a),a[:90]);p=p.replace(a,b)
i=p.index('const room=(roof=1)');j=p.index('return[\n// 1 likes')
p=p[:i]+open('home.js').read()+"const room=()=>home();const STUB={on(){}};\nconst TT=WT,X0=IX+HXX;\nconst BB=[0,5.3,9.2,14.0,19.0,23.2,27.7,33.9,40.0,44.8,48.6,53.0,57.0,62.6];\n"+p[j:]
# split shots
hd=p.index('return[\n')+8;head=p[:hd];body=p[hd:];parts=re.split(r'(?m)^(?=// \d+ )',body);S={int(re.match(r'// (\d+)',x).group(1)):x for x in parts if x.strip()}
S[13]=S[13][:S[13].rindex(']}')]
def e(k,a,b,n=1):
    assert S[k].count(a)==n,(k,S[k].count(a),a[:80]);S[k]=S[k].replace(a,b)
# 1 hearts bounce on the patch
a=S[1].index('PA.L.forEach((m,i)=>{if(w>0)');b=S[1].index('pf.forEach((g,i)=>{const a=i/14')
S[1]=S[1][:a]+"PA.L.forEach((m,i)=>{m.position.y=p0[i].y+(w>0?.05*Math.exp(-w*4)*Math.abs(Math.sin(w*30+i)):0)});"+S[1][b:]
e(1,"h.visible=e>0&&e<2","h.visible=e>0&&e<.86")
# 2
e(2,"clean();repaired();inHole().forEach(c=>c.visible=false);","clean();patch();repaired();")
# old warm -> shot 6
W=S[7]
def w(a,b,n=1):
    global W
    assert W.count(a)==n,(W.count(a),a[:80]);W=W.replace(a,b)
w('a:BB[6],b:BB[7]','a:BB[5],b:BB[6]');w("const{L1}=room();locked();const ST=stove(),","const h=shell(),Rd=radiators();h.paper(1);h.floor(()=>1);const L1=lantern(IX+1.5,FY,-2.95,.36);locked();const ST=STUB,");w('WT["it\'s6"]','WT["it\'s5"]',2)
w("ST.on(.8+.5*k,T0);","Rd.forEach(q=>q.on(.6+.6*k,T0));");w("CX=IX+1.05","CX=IX+1.10");w("g.position.set(IX+STX+(rnd(i*3)-.5)*.3,1.0+e*.9,STZ+.2)","g.position.set(IX+2.15+(rnd(i*3)-.5)*.8,.8+e*.9,-3.1)")
for k in(8,9,10,12):e(k,'locked();' if k in(8,9) else 'room();','locked();' if k in(8,9) else 'room();') if S[k].count('locked();' if k in(8,9) else 'room();')==1 else None
S[8]=re.sub(r"ST=stove\([^)]*\)","ST=STUB",S[8]);S[9]=S[9].replace("ST=stove()","ST=STUB");S[10]=re.sub(r"ST=stove\([^)]*\)","ST=STUB",S[10]);S[12]=re.sub(r"ST=stove\([^)]*\)","ST=STUB",S[12])
e(8,"walletF(312.5,285,tC)","walletF(182.5,155,tC)");e(8,"const tb=putS(norm('box',.5),CX,0,-1.08,.1,1,0),TB=.40;","const tb=paint(putS(norm('h_tab1',.44),CX,FY-.02,-1.02,0,1,0),'#8a5a38');tb.scale.set(1.25,.78,1.25);const TB=FY+.33;")
e(9,"walletF(285,240,tC)","walletF(155,110,tC)")
for k in(8,):e(k,"C.hemi.color.set('#c0a090');","")
# hatch: old 12 -> 11
H=S[12]
def hh(a,b,n=1):
    global H
    assert H.count(a)==n,(H.count(a),a[:80]);H=H.replace(a,b)
hh('a:BB[11],b:BB[12],wi:1,','a:BB[10],b:BB[11],wi:1,wo:1,');hh("WT['stairs.11']+.35","WT['No.10']+.15");hh("WT.And11)/2.0","WT[\"It's10\"])/1.7");hh("X=X0;const wl","X=X0;const cd=P.comment2('@star.saber21','A secret vault full of money','#8a5bb0'),ca=hud(cd),tN=WT['No.10']-.05;const wl")
hh("up.material.opacity*=1-q;","up.material.opacity*=1-q;const ck=Math.min(1,Math.max(0,(t-.12)/.14)),co=Math.max(0,T0-tN)/.22;ca.at(p,l,62+4*q2,.19,ck>0&&co<1?.70*(1+1.2*(1-ck)*(1-ck))*(1-co):.0001);")
i=head.index("putS(norm('box',.5),X-.32,-H,-5.9");head=head.replace("ew=box(3.6,H,.1,bmat(2.4,2.4)","ew=box(3.6,H,.1,wmat(6,2.7)").replace("putS(norm('box',.5),X-.32,-H,-5.9,.5,1,0)","putS(norm('h_rock1',1.15),X-.16,-H,-6.55,.35,1,0);flat(frameCard((g,w,h)=>g.drawImage(P.boy('hold',{smile:1,tear:0,snow:0}),60,20,480,560,60,60,w-120,h-120)),.42,X+.12,-1.62,-7.33,0,'#cfc6b8')")
new=open('new.js').read();N={int(re.match(r'// (\d+)',x).group(1)):x for x in re.split(r'(?m)^(?=// \d+ )',new) if x.strip()}
S[8]=S[8].rstrip();out=[S[1],S[2],N[3],N[4],N[5],W,N[7],S[8]+'\n',S[9],S[10],H,N[12],N[13]]
head=head.replace('const TT=WT',N[0].split('\n',1)[1]+'const TT=WT') if 0 in N else head
open('part5.js','w').write(head+''.join(out)+'\n]}')
