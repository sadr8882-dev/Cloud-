import json,subprocess
from concurrent.futures import ThreadPoolExecutor
N='iP95p4xoKVk53GoZ742B';G='cgSgspJ2msm6clMCkdW9';H='SOYHLrjzK2X1ezoPC6cr';L='FGY2WhTYpPnrIDTdsKH5'
J=[('n1',N,"[sad, quiet] In this world, everybody celebrates New Year... Except me.",7,.5),
('n2',N,"[tired, bitter] I have lived December thirty-first... one THOUSAND times.",7,.5),
('n3',N,"[whispers] And at midnight... everything stops.",7,.5),
('n4',N,"[screaming, desperate] HELLOOOOO?! Can ANYBODY hear me?!",7,0.0),
('n5',N,"[voice breaking, crying] Happy New Year... to me.",7,.5),
('n6',N,"[gasps] Wait... did you just BLINK?!",7,0.0),
('g1',G,"[gasps, amazed] You... you can MOVE?!",7,0.0),
('n7',N,"[laughing and crying] How many times?!",7,0.0),
('g2',G,"[crying] One thousand.",7,.5),
('g3',G,"[excited, shouting] Take my hand!",7,0.0),
('n8',N,"[joyful, shouting] In this world... EVERYBODY celebrates NEW YEEEEEEEAR!!!",7,0.0),
('g4',G,"[joyful, shouting] In this world... EVERYBODY celebrates NEW YEEEEEEEAR!!!",7,0.0),
('c1',H,"[shouting happily] FIVE! FOUR! THREE! TWO! ONE!",7,0.0),
('c2',L,"[shouting happily] FIVE! FOUR! THREE! TWO! ONE!",7,0.0)]
s=open('../n13/vo.py').read();exec(s[s.index('def go'):])
