L=[(.3,1.5,"THIS IS"),(1.3,2.5,"THE HAPPIEST NIGHT"),(2.5,3.75,"OF MY LIFE."),(4.45,5.5,"AND MY DAD..."),(6.3,7.2,"HAS"),(6.7,8.35,"60 SECONDS LEFT."),(8.95,9.95,"FASTER, DADDY!"),(10.05,10.75,"FASTER!"),(10.8,11.5,"HOLD ON TIGHT,"),(11.55,12.5,"LITTLE STAR!"),(13.4,14.15,"LOOK!"),(14.25,16.1,"THE SEA IS GONE!"),(18.1,18.95,"DADDY, LOOK!"),(19.0,19.95,"SHELLS!"),(21.4,22.1,"NO..."),(22.9,23.6,"RUN!"),(23.7,25.2,"EVERYBODY RUN!"),(26.95,27.7,"DADDY..."),(27.9,29.0,"WHAT IS THAT?"),(29.6,30.75,"DON'T LOOK BACK."),(30.98,32.0,"LOOK AT ME."),(34.2,34.95,"TAKE HER!"),(35.05,35.95,"TAKE HER!"),(36.4,37.6,"YOU SAID"),(37.85,39.9,"YOU'D NEVER LET GO!"),(40.0,41.3,"I'M NOT LETTING GO."),(41.6,43.2,"I'M HOLDING YOU UP."),(45.2,47.2,"DADDYYYY!!!"),(50.95,52.4,"60 SECONDS..."),(53.2,54.2,"HE GAVE ME"),(54.3,55.9,"EVERY ONE.")]
L=[l for l in L if l[2]!="HAS"];L=[(6.3,8.35,"HAS 60 SECONDS LEFT.") if l[2].startswith("60 SECONDS LEFT") else ((.3,1.25,l[2]) if l[2]=="THIS IS" else l) for l in L]
f=lambda t:f"0:{int(t//60):02d}:{t%60:05.2f}"
o="[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Caladea,96,&H00F4FAFF,&H00101824,&H78000000,-1,1,5,5,5,60,60,0,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
G=['HAPPIEST NIGHT','MY DAD...','60 SECONDS LEFT.','FASTER!','LITTLE STAR!','GONE!','SHELLS!','NO...','RUN!','THAT?','LOOK AT ME.','TAKE HER!','LET GO!','NOT LETTING GO.','HOLDING YOU UP.','DADDYYYY!!!','60 SECONDS...','EVERY ONE.']
for a,b,t in L:
    n=len(t);z=136 if t in('RUN!','DADDYYYY!!!','TAKE HER!','NO...') else 112 if n<12 else 92 if n<17 else 76
    g=t
    for k in G:
        if t.endswith(k):g=t[:-len(k)]+'{\\c&H4FC4FF&}'+k;break
    o+=f"Dialogue: 0,{f(a)},{f(b)},D,,0,0,0,,{{\\pos(520,1402)\\fs{z}\\fscx70\\fscy70\\t(0,90,\\fscx108\\fscy108)\\t(90,160,\\fscx100\\fscy100)}}{g}\n"
open('cap.ass','w').write(o)
