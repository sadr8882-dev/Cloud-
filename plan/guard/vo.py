import json,subprocess
from concurrent.futures import ThreadPoolExecutor
H='N2lVS1w4EtoT3dr4eOWO';Y='bIHbv24MWmeRgasZH58o';G='cgSgspJ2msm6clMCkdW9';C='pqHfZKP75CvOlQylNhV4'
J=[('h1',H,"[low, tired, gravelly] For ONE HUNDRED years... I have guarded this door.",5,.5),
('h2',H,"[low, gravelly] Every army asks what is behind it. Gold? A weapon? A monster? [softly] No... My little sister.",5,.5),
('h3',H,"[sad, quiet] A sleeping curse. They said she would wake up. One day. So I put on our father's armor... and I waited.",5,.5),
('h4',H,"[low] Ten years. Fifty. One hundred.",5,.5),
('h5',H,"[calm, dangerous whisper] Shhh... She's sleeping.",5,.5),
('h6',H,"[exhausted, breathing hard] I promised... I would be here.",5,.5),
('h7',H,"[trembling whisper] She's... [screaming with joy and fury at the top of his lungs] AWAAAAAAAAKE!!!",5,0.0),
('y1',Y,"[laughing, happy, shouting] Hey! You always cheat!",5,.5),
('y2',Y,"[scared, shouting] Mia? MIA!",5,0.0),
('y3',Y,"[soft, crying] Always.",5,.5),
('g1',G,"[laughing, excited, shouting] Race you to the windmill!",5,.5),
('g2',G,"[weak, sleepy] I'm so... sleepy.",5,.5),
('g3',G,"[weak whisper] Will you be here... when I wake up?",5,.5),
('g4',G,"[sleepy, soft, surprised] ...Brother?",5,.5),
('c1',C,"[shouting, commanding] It's only ONE man! CHARGE!",7,0.0),
('c2',C,"[furious, shouting] THE CANNON! FIRE!",7,0.0),
('c3',C,"[cruel, shouting] KILL THEM BOTH!",7,0.0)]
s=open('../n13/vo.py').read();exec(s[s.index('def go'):])
