import subprocess,numpy as np,json
SR=44100
b=subprocess.run(['ffmpeg','-v','error','-i','au/love1.mp3','-af','asetrate=48510,aresample=44100,atempo=0.93','-f','f32le','-ac','1','-ar','44100','-'],capture_output=True).stdout
a=np.frombuffer(b,'<f4').astype(float);k=1/(1.10*.93);out=np.zeros(int(38.5*SR))
for s,e,at in((.16,.52,.62),(1.74,2.06,1.42),(3.26,4.30,2.42)):
    x=a[int(s*k*SR):int(e*k*SR)].copy();f=int(.02*SR);x[:f]*=np.linspace(0,1,f);x[-f*2:]*=np.linspace(1,0,f*2);x*=(.7 if at<2 else .95)/max(abs(x).max(),.01)
    i=int(at*SR);out[i:i+len(x)]+=x;print('voice',at,round(at+len(x)/SR,2))
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','44100','-ac','1','-i','-','au/voice.wav'],input=out.astype('<f4').tobytes())
n=260;h=SR//60;e=np.array([np.sqrt((out[max(0,i*h-h//2):i*h+h]**2).mean()) for i in range(n)]);q=np.convolve(e,[.25,.5,.25],'same');q/=q.max()
m=np.where(q<.08,0,np.where(q<.32,1,np.where(q<.65,2,3)))
for i in range(2,n-1):
    if m[i]!=m[i-1] and m[i-1]!=m[i-2]:m[i]=m[i-1]
json.dump(dict(lips=m.tolist()),open('ep.json','w'));print(''.join(map(str,m[30:215])))
