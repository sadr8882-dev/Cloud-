L=[(.12,1.2,"I AM ONE"),(1.22,2.42,"DAY OLD..."),(2.5,3.52,"AND SOMETHING"),(3.56,4.48,"IS TRYING TO"),(4.5,5.25,"EAT ME."),(5.35,5.92,"MOM?"),(5.95,6.62,"MOM!"),(6.65,7.75,"WAKE UP!"),(7.95,8.47,"PHEW..."),(8.5,9.4,"IT'S GONE."),(11.0,11.38,"RUN!"),(11.4,12.6,"LEGS, RUN!"),(12.72,13.85,"WHY ARE WE NOT"),(13.88,14.84,"RUNNING?!"),(14.9,15.9,"STAY AWAY"),(15.93,17.0,"FROM MY SON!"),(18.9,19.74,"A NEW SKILL!"),(19.78,20.38,"YES!"),(20.42,21.08,"IS IT FIRE?"),(21.12,21.9,"LIGHTNING?!"),(23.02,23.6,"CRY?!"),(23.64,24.72,"THAT'S MY POWER?!"),(26.57,28.9,"WAAAAAAH!!!"),(30.45,31.12,"WAS THAT..."),(31.15,31.64,"YOU?"),(33.25,34.0,"HE..."),(34.7,35.6,"IS..."),(36.08,38.6,"BOOOOORN!!!")]
f=lambda t:f"0:{int(t//60):02d}:{t%60:05.2f}"
o="[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Caladea,96,&H00F4FAFF,&H00101824,&H78000000,-1,1,5,5,5,60,60,0,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
GOLD=['DAY OLD...','EAT ME.','WAKE UP!','GONE.','RUN!','RUNNING?!','MY SON!','NEW SKILL!','LIGHTNING?!','CRY?!','POWER?!','WAAAAAAH!!!','YOU?','BOOOOORN!!!']
for a,b,t in L:
    big=132 if t in("WAAAAAAH!!!","BOOOOORN!!!","RUN!","CRY?!","EAT ME.","WAKE UP!") else 112 if "GALAX" in t or "!!!" in t else 92
    if len(t)>12 and "YEEE" not in t:big=min(big,84 if len(t)>17 else 96)
    g=t
    for k in GOLD:
        if t.endswith(k):g=t[:-len(k)]+'{\\c&H4FC4FF&}'+k
    o+=f"Dialogue: 0,{f(a)},{f(b)},D,,0,0,0,,{{\\pos(520,{1402})\\fs{big}\\fscx70\\fscy70\\t(0,90,\\fscx108\\fscy108)\\t(90,160,\\fscx100\\fscy100)}}{g}\n"
open('cap.ass','w').write(o)
