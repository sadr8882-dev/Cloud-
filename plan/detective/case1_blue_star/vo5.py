s=open('vo.py').read();a=s.index('D=dict');b=s.index('def go')
D='JBFqnCBsd6RMkjVDRZzb';C='pFZP5JQG7iQjIQuC4Bku';G='nPczCjzI2devNBz1zQrb';B='onwK4e9ZLuTAKqWW03F9'
M='UgBBYS2sOqTuMpoF3BR0'
T=[('N1',M,"[whispering, tense] Don't blink."),
('N2',M,"[whispering, urgent, suspenseful] In three seconds, this ten million dollar diamond... will disappear."),
('N3',M,"[gasps, shocked, shouting] It's GONE!"),
('N4',M,"[screaming at the top of his lungs, furious] NOBODY MOVE!!!"),
('N5',M,"[furious, shouting] Nobody has left this house! [growling, dangerous] So the thief... is one of YOU!"),
('N6',M,"[breathing fast, realizing, getting louder and louder] The glass! The snow! The flashlight! [gasps loudly] Of COURSE!"),
('N7',M,"[screaming, triumphant, furious] I KNOW WHO DID IT!!!"),
('N8',M,"[shouting, extremely dramatic, voice shaking with rage] THE THIEF... IS...")]
J=[(f'{k}_{s}',v,t,s) for k,v,t in T for s in(3,7,11)]
exec(s[:a]+s[b:])
