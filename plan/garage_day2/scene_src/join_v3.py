# v3 = v2 timeline with the frames that show the new pets replaced; audio copied untouched
import subprocess
O=429
R=[('../g7/seg/0.mp4',176,207),('../g7/seg/1.mp4',207,237),('../g7/seg/2.mp4',237,265),('../g7/seg/3.mp4',265,293),('seg/a.mp4',811+O,870+O),('seg/b.mp4',960+O,1020+O),('seg/b2.mp4',1020+O,1052+O),('s3/0.mp4',1183+O,1266+O),('s3/1.mp4',1266+O,1350+O),('s3/2.mp4',1350+O,1434+O),('s3/3.mp4',1434+O,1518+O)]
c=['ffmpeg','-y','-loglevel','error'];f=[];m='';p=0;src=[]
# base pieces from the original renders, not from the encoded v2, to avoid quality loss
B=[(f'../g5/seg/{i}.mp4',a,b,0) for i,(a,b) in enumerate([(0,264),(264,520),(520,790),(790,1056)])]
B+=[('../g4/vid.mp4',1056,812+O,627-0),('../g4/s2/b.mp4',812+O,870+O,0),('../g4/vid.mp4',870+O,950+O,870),('../g4/s2/c.mp4',950+O,1080+O,0),('../g4/s2/d.mp4',1080+O,1184+O,0),('../g4/s2/d2.mp4',1184+O,1200+O,0),('../g4/vid.mp4',1200+O,1313+O,1200),('../g4/s2/e.mp4',1313+O,1518+O,0)]
P=[]
def base(a,b):
    for q,x,y,o in B:
        s,e=max(a,x),min(b,y)
        if e>s:P.append((q,o+s-x,o+e-x))
for q,a,b in R:base(p,a);P.append((q,0,b-a));p=b
base(p,1518+O)
assert sum(e-s for _,s,e in P)==1947
for i,(q,s,e) in enumerate(P):
    c+=['-i',q];f.append(f'[{i}:v]trim=start_frame={s}:end_frame={e},setpts=PTS-STARTPTS[v{i}]');m+=f'[v{i}]'
c+=['-i','../g5/fin.wav'];f.append(f'{m}concat=n={len(P)}:v=1[v]')
subprocess.run(c+['-filter_complex',';'.join(f),'-map','[v]','-map',f'{len(P)}:a','-r','30','-c:v','libx264','-preset','veryfast','-crf','20','-maxrate','12M','-bufsize','20M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','garage_day2_v3.mp4'],check=True)
