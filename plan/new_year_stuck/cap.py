L=[(.2,1.0,"IN THIS WORLD,"),(1.05,1.45,"EVERYBODY"),(1.48,2.6,"CELEBRATES NEW YEAR."),(2.7,3.95,"EXCEPT ME."),(4.12,5.0,"I HAVE LIVED"),(5.02,6.5,"DECEMBER 31st"),(6.6,8.5,"ONE THOUSAND TIMES."),(8.72,9.42,"FIVE!"),(9.46,10.16,"FOUR!"),(10.2,10.9,"THREE!"),(10.94,11.62,"TWO!"),(11.68,12.35,"ONE!"),(12.95,14.0,"AND AT MIDNIGHT..."),(14.05,15.3,"EVERYTHING STOPS."),(15.65,16.9,"HELLOOOOO?!"),(16.95,18.25,"CAN ANYBODY HEAR ME?!"),(18.85,20.0,"HAPPY NEW YEAR..."),(20.1,20.95,"TO ME."),(22.62,23.26,"WAIT..."),(23.3,24.6,"DID YOU JUST BLINK?!"),(25.3,25.72,"YOU..."),(25.76,27.0,"YOU CAN MOVE?!"),(27.28,28.45,"HOW MANY TIMES?!"),(28.75,29.9,"ONE THOUSAND."),(30.15,31.4,"TAKE MY HAND!"),(36.15,37.2,"IN THIS WORLD..."),(37.3,38.02,"EVERYBODY"),(38.05,38.76,"CELEBRATES"),(38.8,41.1,"NEW YEEEEEAR!!!")]
f=lambda t:f"0:{int(t//60):02d}:{t%60:05.2f}"
o="[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Caladea,96,&H00F4FAFF,&H00101824,&H78000000,-1,1,5,5,5,60,60,0,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
GOLD=['EXCEPT ME.','DECEMBER 31st','THOUSAND TIMES.','STOPS.','HELLOOOOO?!','TO ME.','BLINK?!','MOVE?!','THOUSAND.','MY HAND!','EVERYBODY','NEW YEEEEEAR!!!','NEW YEAR.','ONE!']
for a,b,t in L:
    big=132 if t in("HELLOOOOO?!","NEW YEEEEEAR!!!","FIVE!","FOUR!","THREE!","TWO!","ONE!") else 112 if "GALAX" in t or "!!!" in t else 92
    if len(t)>12 and "YEEE" not in t:big=min(big,84 if len(t)>17 else 96)
    g=t
    for k in GOLD:
        if t.endswith(k):g=t[:-len(k)]+'{\\c&H4FC4FF&}'+k
    o+=f"Dialogue: 0,{f(a)},{f(b)},D,,0,0,0,,{{\\pos(520,{1500 if a>36 else 1545 if 23.2<a<24 else 1402})\\fs{big}\\fscx70\\fscy70\\t(0,90,\\fscx108\\fscy108)\\t(90,160,\\fscx100\\fscy100)}}{g}\n"
open('cap.ass','w').write(o)
