s=open('part5.js').read()
i=s.index('const TT=WT');s=s[:i]
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
r("clean();patch();frame();C0.bench","clean();const PT=patch();frame();C0.bench");r("return{st,sd,bb,pk","return{PT,st,sd,bb,pk")
open('shots.js','w').write(open('helpers.js').read()+s+open('fin1.js').read()+open('fin2.js').read())
