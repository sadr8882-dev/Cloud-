s=open('vo.py').read();a=s.index('D=dict');b=s.index('def go')
D='JBFqnCBsd6RMkjVDRZzb';C='pFZP5JQG7iQjIQuC4Bku';G='nPczCjzI2devNBz1zQrb';B='onwK4e9ZLuTAKqWW03F9'
T=[('D1',D,"[serious, intense] A ten million dollar diamond... vanished in eleven seconds."),
('D2',D,"[serious] The lights went out. And when they came back... it was gone."),
('D3',D,"[firm, raising his voice] Nobody has left this house. So the thief... is one of YOU!"),
('D4',D,"[suspicious] A broken window. But the glass fell OUTSIDE... [quietly] and there isn't a single footprint in the snow."),
('C1',C,"[nervous, upset, fast] I was in the kitchen, baking bread! I never even came upstairs!"),
('G1',G,"[defensive, tense] I was outside all night, in the storm! I SAW him jump out of that window!"),
('D5',D,"[calm, suspicious] And your flashlight?"),
('G2',G,"[nervous, hesitating] It's... uh... it's broken."),
('B1',B,"[shaken, trembling] The lights went out, sir... I dropped the tea. I haven't moved since!"),
('D6',D,"[thoughtful, slow] Three stories. One lie."),
('D7',D,"[building intensity] And the diamond... never left this room!"),
('D8',D,"[quiet, intense] I know who did it. [shouting] DO YOU?!")]
J=[(f'{k}_{s}',v,t,s) for k,v,t in T for s in(3,7)]
exec(s[:a]+s[b:])
