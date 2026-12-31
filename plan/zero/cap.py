L=[(.15,1.0,"I ATE"),(1.0,2.36,"9 GALAXIES!"),(2.4,3.3,"AND YOU"),(3.3,4.1,"ARE NEXT!"),(4.42,5.42,"WAIT!"),(5.42,6.35,"IT'S HIM?!"),(6.42,6.98,"NOPE!"),(6.98,7.7,"NOPE! NOPE!"),(7.7,8.25,"NOPE!!!"),(8.75,9.35,"OH."),(9.4,10.2,"HI."),(10.95,12.65,"10,000 GODS!"),(13.05,14.85,"ATTAAAACK!!!"),(18.1,19.5,"EXCUSE ME."),(19.68,20.15,"YOU SPILLED"),(20.15,20.83,"MY TEA."),(21.0,21.5,"NOT..."),(21.5,22.05,"EVEN..."),(22.05,23.35,"A SCRATCH?!"),(23.95,24.68,"I REALLY DON'T"),(24.68,25.45,"LIKE FIGHTING."),(30.6,31.7,"ALL HAIL"),(31.7,32.85,"ZERO!!!"),(33.0,33.9,"PLEASE,"),(33.9,34.38,"GET UP."),(34.42,34.85,"I'M JUST"),(34.85,35.72,"A NORMAL GUY."),(36.65,37.25,"WHAT..."),(37.25,38.15,"IS..."),(38.15,38.85,"THAT?!"),(39.15,39.9,"OH NO..."),(39.85,40.63,"HE WOKE UP."),(41.25,42.0,"THAT..."),(42.0,43.15,"WAS JUST"),(43.15,43.8,"MY"),(43.8,46.9,"SHADOOOOW!!!")]
f=lambda t:f"0:{int(t//60):02d}:{t%60:05.2f}"
o="[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Caladea,96,&H00F4FAFF,&H00101824,&H78000000,-1,1,5,5,5,60,60,0,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
GOLD=['9 GALAXIES!','NEXT!','HIM?!','10,000 GODS!','ATTAAAACK!!!','MY TEA.','A SCRATCH?!','FIGHTING.','ZERO!!!','A NORMAL GUY.','THAT?!','HE WOKE UP.','SHADOOOOW!!!']
for a,b,t in L:
    big=132 if t in("SHADOOOOW!!!","ATTAAAACK!!!") else 112 if "GALAX" in t or "!!!" in t else 92
    if len(t)>12:big=min(big,104)
    g=t
    for k in GOLD:
        if t.endswith(k):g=t[:-len(k)]+'{\\c&H4FC4FF&}'+k
    o+=f"Dialogue: 0,{f(a)},{f(b)},D,,0,0,0,,{{\\pos(520,1402)\\fs{big}\\fscx70\\fscy70\\t(0,90,\\fscx108\\fscy108)\\t(90,160,\\fscx100\\fscy100)}}{g}\n"
open('cap.ass','w').write(o)
