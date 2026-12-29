L=[(.12,1.0,"IN 3 SECONDS"),(1.4,2.5,"I'M GOING TO DIE."),(2.95,3.94,"AND I'M SMILING."),(6.7,7.3,"NOBODY HERE"),(7.3,8.3,"KNOWS MY NAME."),(12.5,13.2,"HEY."),(13.35,14.2,"TAKE MINE."),(14.4,15.3,"I'M NOT HUNGRY."),(19.55,20.4,"LILY!"),(21.0,22.0,"YOU DROPPED..."),(22.4,23.3,"NEVER MIND."),(27.88,28.55,"LILY!"),(28.62,29.9,"STOOOOP!!!"),(36.85,37.9,"SHE FINALLY..."),(38.65,39.5,"LOOKED AT ME."),(45.98,46.6,"AM I..."),(46.8,47.6,"DEAD?"),(48.5,49.3,"YES."),(49.65,50.85,"IS SHE OKAY?"),(51.2,52.2,"SHE LIVES."),(52.45,53.6,"BECAUSE OF YOU."),(55.15,56.6,"YOU ALWAYS DO THIS."),(57.15,58.2,"THIS IS DEATH"),(58.75,59.95,"NUMBER 99."),(60.05,61.9,"NINETY-NINE?!"),(62.2,62.95,"NOW..."),(62.98,66.2,"WAKE UUUUUP!!!")]
f=lambda t:f"0:{int(t//60):02d}:{t%60:05.2f}"
o="[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Caladea,96,&H00F4FAFF,&H00101824,&H78000000,-1,1,5,5,5,60,60,0,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
GOLD=['3 SECONDS','DIE.','SMILING.','MY NAME.','TAKE MINE.','LILY!','STOOOOP!!!','NEVER MIND.','LOOKED AT ME.','DEAD?','OKAY?','SHE LIVES.','YOU.','99.','NINETY-NINE?!','UUUUUP!!!']
for a,b,t in L:
    big=132 if t in("STOOOOP!!!",) else 112 if "GALAX" in t or "!!!" in t else 92
    if len(t)>12:big=min(big,96)
    g=t
    for k in GOLD:
        if t.endswith(k):g=t[:-len(k)]+'{\\c&H4FC4FF&}'+k
    o+=f"Dialogue: 0,{f(a)},{f(b)},D,,0,0,0,,{{\\pos(520,1402)\\fs{big}\\fscx70\\fscy70\\t(0,90,\\fscx108\\fscy108)\\t(90,160,\\fscx100\\fscy100)}}{g}\n"
open('cap.ass','w').write(o)
