L=[(.15,1.0,"I ATE"),(1.0,2.36,"9 GALAXIES!"),(2.4,3.3,"AND YOU"),(3.3,4.1,"ARE NEXT!"),(4.42,5.42,"WAIT!"),(5.42,6.35,"IT'S HIM?!"),(6.42,6.98,"NOPE!"),(6.98,7.7,"NOPE! NOPE!"),(7.7,8.25,"NOPE!!!"),(8.68,9.1,"OH..."),(9.1,9.65,"UM..."),(9.65,10.22,"HI."),(10.95,12.65,"10,000 GODS!"),(13.05,14.85,"ATTAAAACK!!!"),(18.05,19.55,"UM... SORRY."),(19.68,20.15,"YOU SPILLED"),(20.15,20.83,"MY TEA."),(21.0,21.5,"NOT..."),(21.5,22.05,"EVEN..."),(22.05,23.35,"A SCRATCH?!"),(23.95,24.68,"I REALLY DON'T"),(24.68,25.45,"LIKE FIGHTING."),(30.6,31.7,"ALL HAIL"),(31.7,32.85,"ZERO!!!"),(33.1,34.2,"OH NO, PLEASE!"),(34.35,34.75,"I'M JUST"),(34.75,35.72,"A NORMAL GUY!"),(36.65,37.25,"WHAT..."),(37.25,38.15,"IS..."),(38.15,38.85,"THAT?!"),(39.15,39.9,"OH NO..."),(40.0,40.63,"NOT HER."),(41.2,44.1,"ZEROOOOOO!!!"),(44.15,46.9,"DINNEEEEEER!!!")]
f=lambda t:f"0:{int(t//60):02d}:{t%60:05.2f}"
o="[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Inter,88,&H00FFFFFF,&H00180818,&H80000000,-1,1,8,4,5,60,60,0,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
for a,b,t in L:
    big=132 if t in("ZEROOOOOO!!!","DINNEEEEEER!!!","ATTAAAACK!!!") else 112 if "GALAX" in t or "!!!" in t else 92
    if len(t)>12:big=min(big,104)
    o+=f"Dialogue: 0,{f(a)},{f(b)},D,,0,0,0,,{{\\pos(520,1402)\\fs{big}\\fscx70\\fscy70\\t(0,90,\\fscx108\\fscy108)\\t(90,160,\\fscx100\\fscy100)}}{t}\n"
open('cap.ass','w').write(o)
