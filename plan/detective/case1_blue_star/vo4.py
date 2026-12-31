s=open('vo.py').read();a=s.index('D=dict');b=s.index('def go')
D='JBFqnCBsd6RMkjVDRZzb';C='pFZP5JQG7iQjIQuC4Bku';G='nPczCjzI2devNBz1zQrb';B='onwK4e9ZLuTAKqWW03F9'
M='UgBBYS2sOqTuMpoF3BR0'
T=[('M1',M,"[serious, intense] A ten million dollar diamond... vanished in eleven seconds."),
('M2',M,"[serious] The lights went out. And when they came back... it was gone."),
('M3',M,"[firm, raising his voice] Nobody has left this house. So the thief... is one of YOU!"),
('M4',M,"[suspicious] A broken window. But the glass fell OUTSIDE... [quietly] and there isn't a single footprint in the snow."),
('M5',M,"[calm, suspicious] And your flashlight?"),
('M6',M,"[thoughtful, slow] Three stories. One lie."),
('M7',M,"[building intensity] And the diamond... never left this room!"),
('M8',M,"[quiet, intense] I know who did it. [shouting] DO YOU?!")]
J=[(f'{k}_{s}',v,t,s) for k,v,t in T for s in(3,7)]
exec(s[:a]+s[b:])
