import subprocess,numpy as np
p=subprocess.Popen("ffmpeg -v error -i v.mp4 -vf scale=160:90 -f rawvideo -pix_fmt gray -",shell=True,stdout=subprocess.PIPE)
prev=None;L=[];D=[]
while len(b:=p.stdout.read(14400))==14400:
    a=np.frombuffer(b,np.uint8).astype(np.float32);L.append(a.mean());D.append(9 if prev is None else np.abs(a-prev).mean());prev=a
L=np.array(L);D=np.array(D);print('frames',len(L))
def runs(m,n,name):
    i=0
    while i<len(m):
        if m[i]:
            j=i
            while j<len(m) and m[j]:j+=1
            if j-i>=n:print(name,round(i/24,2),'-',round(j/24,2),'mean luma',round(float(L[i:j].mean()),1))
            i=j
        else:i+=1
runs(L<6,3,'BLACK');runs(L>235,2,'WHITE');runs(D<.02,12,'FROZEN')
