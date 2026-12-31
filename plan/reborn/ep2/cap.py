L=[(.2,.85,"I DIED"),(.9,2.2,"99 TIMES."),(2.35,2.9,"THIS..."),(2.98,3.95,"IS MY LAST CHANCE"),(4.4,5.6,"TO BE REBORN."),(5.8,6.7,"I AM SENDING YOU"),(6.8,7.9,"TO ANOTHER WORLD."),(8.2,9.1,"ONLY MONSTERS"),(9.12,10.4,"LIVE THERE NOW."),(11.2,12.2,"AND HUMANITY..."),(12.25,13.2,"IS DYING."),(13.45,14.95,"FIND THEIR KING."),(15.2,16.6,"AND DESTROY HIM."),(17.0,17.6,"ME?!"),(17.8,18.65,"I COULDN'T KEEP"),(18.68,19.5,"MY OWN LUNCH!"),(19.75,21.2,"I GIVE YOU POWER."),(21.7,22.7,"BUT YOUR SKILLS..."),(22.8,23.45,"YOU MUST"),(23.45,24.3,"LEVEL UP YOURSELF."),(24.4,25.05,"WAIT, WAIT..."),(25.12,26.05,"WHAT SKILLS?!"),(26.25,27.28,"LEVEL ONE..."),(27.32,28.9,"GOOOOO!!!"),(32.05,33.05,"WHO IS SHE?"),(33.15,34.1,"SHE'S..."),(34.2,35.6,"SO BEAUTIFUL."),(35.78,36.3,"HELLO..."),(36.38,37.2,"MY LITTLE ONE."),(37.42,38.0,"WAIT..."),(38.02,39.1,"THIS MUST BE..."),(39.15,41.1,"MY MOOOOM?!!!")]
f=lambda t:f"0:{int(t//60):02d}:{t%60:05.2f}"
o="[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Caladea,96,&H00F4FAFF,&H00101824,&H78000000,-1,1,5,5,5,60,60,0,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
GOLD=['99 TIMES.','LAST CHANCE','REBORN.','WORLD.','MONSTERS','DYING.','THEIR KING.','DESTROY HIM.','ME?!','LUNCH!','POWER.','YOURSELF.','SKILLS?!','LEVEL ONE...','GOOOOO!!!','BEAUTIFUL.','LITTLE ONE.','MOOOOM?!!!']
for a,b,t in L:
    big=132 if t in("GOOOOO!!!",) else 112 if "GALAX" in t or "!!!" in t else 92
    if len(t)>12:big=min(big,96)
    g=t
    for k in GOLD:
        if t.endswith(k):g=t[:-len(k)]+'{\\c&H4FC4FF&}'+k
    o+=f"Dialogue: 0,{f(a)},{f(b)},D,,0,0,0,,{{\\pos(520,{1500 if a>35.7 else 1402})\\fs{big}\\fscx70\\fscy70\\t(0,90,\\fscx108\\fscy108)\\t(90,160,\\fscx100\\fscy100)}}{g}\n"
open('cap.ass','w').write(o)
