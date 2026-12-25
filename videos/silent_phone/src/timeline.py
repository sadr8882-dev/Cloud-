import json,subprocess,re,numpy as np,soundfile as sf,os
os.chdir('/tmp/claude-0/s/166254205696/scratchpad/p2/voice');SR=48000;T=1.03;FPS=24
L=[dict(l,i=i,scene='d',pause=float(l['pause'])) for i,l in enumerate(json.load(open('lines.json')))];t=.9;out=[];parts=[];last=None
for l in L:
    f='%02d'%l['i'];x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f+'.mp3','-af',f'atempo={T}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
    n=SR//100;r=np.sqrt(np.convolve(x**2,np.ones(n)/n,'same'));th=max(r.max()*.02,1e-4);w=np.where(r>th)[0];a=max(0,w[0]-int(.04*SR));b=min(len(x),w[-1]+int(.12*SR))
    x=x[a:b];off=a/SR
    v=x[np.abs(x)>.01];rms=np.sqrt((v**2).mean());x*=.11/rms;x=np.tanh(x*1.1)/1.1
    fd=int(.01*SR);x[:fd]*=np.linspace(0,1,fd);x[-fd:]*=np.linspace(1,0,fd)
    A=json.load(open(f+'.json'));cs,s,e=A['characters'],A['character_start_times_seconds'],A['character_end_times_seconds']
    W=[];cur=None;br=0
    for c,p,q in zip(cs,s,e):
        if c=='[':br=1
        if br:
            if c==']':br=0
            continue
        if c.isspace():
            if cur:W.append(cur);cur=None
            continue
        if not cur:cur=[c,p,q]
        else:cur[0]+=c;cur[2]=q
    if cur:W.append(cur)
    W=[[w,round(t+max(0,p/T-off),3),round(t+min(len(x)/SR,max(0,q/T-off)),3)] for w,p,q in W]
    if l['scene']!=last and last:pass
    last=l['scene'];h=SR//FPS;env=[float(np.sqrt((x[k:k+h]**2).mean())) for k in range(0,len(x),h)]
    out.append(dict(i=l['i'],scene=l['scene'],sp=l['sp'],s=round(t,3),e=round(t+len(x)/SR,3),words=W,env=[round(min(1,v/.2),2) for v in env]))
    parts.append((int(t*SR),x));t+=len(x)/SR+l['pause']
D=t+.6;y=np.zeros(int(D*SR),np.float32)
for k,x in parts:y[k:k+len(x)]+=x
sf.write('../voice.wav',y,SR);json.dump(dict(dur=D,lines=out),open('../timeline.json','w'));print(D,len(out))
last=None
for o in out:
    if o['scene']!=last:print(o['scene'],o['s']);last=o['scene']
