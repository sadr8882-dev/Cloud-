import json,subprocess
from concurrent.futures import ThreadPoolExecutor
N='TX3LPaxmHKxFdv7VOQHJ';W='JBFqnCBsd6RMkjVDRZzb';M='EXAVITQu4vr4xnSDxMaL'
J=[('n1',N,"[quiet, serious] I died ninety-nine times. This... is my last chance to be reborn.",7,.5),
('w1',W,"[calm, ancient] I am sending you to another world.",5,.5),
('w2',W,"[grave, slow] Only monsters live there now. And humanity... is dying.",5,.5),
('w3',W,"[dark, powerful] Find their king. And destroy him.",5,.5),
('n2',N,"[shocked, loud] Me?! I couldn't even keep my own lunch!",7,0.0),
('w4',W,"[powerful] I give you power. But your skills... you must level up yourself.",5,.5),
('n3',N,"[panicking, shouting] Wait, wait... WHAT skills?!",7,0.0),
('w5',W,"[roaring, shouting at the top of his lungs] LEVEL ONE... GOOOOOOO!!!",5,0.0),
('m1',M,"[tender, happy whisper] Hello... my little one.",5,.5),
('n4',N,"[whispering, amazed] Who is she? She's... so beautiful. Wait...",7,.5),
('n5',N,"[shocked, screaming] This must be... MY MOOOOOOOM?!",7,0.0)]
s=open('../n13/vo.py').read();exec(s[s.index('def go'):])
