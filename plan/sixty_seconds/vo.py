import json,subprocess
from concurrent.futures import ThreadPoolExecutor
K='nPczCjzI2devNBz1zQrb';H='Nggzl2QAXh3OijoXD116';N='wGcFBfKz5yUQqhqr0mVy';R='CwhRBWXzGAHq8TQ4Fs17'
J=[('n1',N,"[warm, slow] This is the happiest night of my life. And my dad... has sixty seconds left.",5,.5),
('h1',H,"[giggling, shouting] Faster, Daddy! FASTER!",5,0.0),
('k1',K,"[laughing, happy] Hold on tight, little star!",5,0.0),
('r1',R,"[amazed, shouting] Look! The sea is GONE!",5,0.0),
('h2',H,"[excited] Daddy, look! Shells!",5,.5),
('k2',K,"[horrified whisper] No... [screaming, desperate] RUN! EVERYBODY RUN!",5,0.0),
('h3',H,"[scared, out of breath] Daddy... what is that?",5,.5),
('k3',K,"[out of breath, gentle] Don't look back. Look at me.",5,.5),
('k4',K,"[screaming, desperate] TAKE HER! TAKE HER!",5,0.0),
('h4',H,"[crying, shouting] You said you'd never let go!",5,0.0),
('k5',K,"[voice breaking, tender] I'm not letting go. I'm holding you UP.",5,.5),
('h5',H,"[screaming, crying at the top of her lungs] DAAAAAADDYYYYY!!!",5,0.0),
('n2',N,"[soft, trembling] Sixty seconds... [whispers] He gave me every one.",5,.5)]
print(sum(len(j[2]) for j in J))
s=open('../n13/vo.py').read();g=s[s.index('def go'):];print(g[:900])
exec(g)
