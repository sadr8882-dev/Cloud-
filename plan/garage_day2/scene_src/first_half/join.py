import subprocess
R=[('b',812,870),('c',950,1080),('d',1080,1184),('d2',1184,1200),('e',1313,1518)]
c=['ffmpeg','-y','-loglevel','error','-i','../g4/vid.mp4'];f=[];m='';p=627;n=0
def base(a,b):
    global m,n
    if b>a: f.append(f'[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[b{n}]');m+=f'[b{n}]';n+=1
for i,(k,a,b) in enumerate(R,1):
    base(p,a);c+=['-i',f'../g4/s2/{k}.mp4'];f.append(f'[{i}:v]setpts=PTS-STARTPTS[r{i}]');m+=f'[r{i}]';n+=1;p=b
base(p,1518)
for q in range(4):c+=['-i',f'seg/{q}.mp4'];f.append(f'[{len(R)+1+q}:v]setpts=PTS-STARTPTS[z{q}]')
m='[z0][z1][z2][z3]'+m;c+=['-i','fin.wav'];f.append(f'{m}concat=n={m.count("[")}:v=1[v]')
subprocess.run(c+['-filter_complex',';'.join(f),'-map','[v]','-map',f'{len(R)+5}:a','-r','30','-c:v','libx264','-preset','veryfast','-crf','20','-maxrate','12M','-bufsize','20M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','garage_day2.mp4'],check=True)
