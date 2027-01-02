L=[(.15,1.3,"FOR ONE HUNDRED"),(1.32,2.3,"YEARS..."),(2.35,3.3,"I HAVE GUARDED"),(3.33,4.4,"THIS DOOR."),(4.95,6.1,"EVERY ARMY ASKS"),(6.12,7.65,"WHAT IS BEHIND IT."),(7.75,8.45,"GOLD?"),(8.5,9.2,"A WEAPON?"),(9.3,10.3,"A MONSTER?"),(10.45,11.1,"NO..."),(11.2,12.5,"MY LITTLE SISTER."),(13.4,14.5,"RACE YOU TO THE WINDMILL!"),(14.62,15.3,"HEY!"),(15.38,16.6,"YOU ALWAYS CHEAT!"),(17.05,18.3,"I'M SO..."),(18.9,19.8,"SLEEPY."),(19.95,20.6,"MIA?"),(21.65,22.2,"MIA!"),(22.38,23.4,"WILL YOU BE HERE..."),(23.95,24.9,"WHEN I WAKE UP?"),(25.05,26.0,"ALWAYS."),(26.3,27.8,"A SLEEPING CURSE."),(27.95,29.4,"SHE WOULD WAKE UP"),(29.55,30.25,"ONE DAY."),(30.35,31.25,"SO I PUT ON"),(31.28,32.5,"OUR FATHER'S ARMOR..."),(32.9,34.2,"AND I WAITED."),(34.3,35.3,"TEN YEARS."),(35.6,36.4,"FIFTY."),(36.7,37.8,"ONE HUNDRED."),(38.05,40.0,"IT'S ONLY ONE MAN!"),(40.12,41.5,"CHARGE!!!"),(41.6,42.4,"SHHH..."),(42.5,43.7,"SHE'S SLEEPING."),(47.05,48.05,"THE CANNON!"),(48.12,49.0,"FIRE!!!"),(51.2,53.2,"I PROMISED..."),(53.25,54.5,"I WOULD BE HERE."),(55.65,57.5,"KILL THEM BOTH!"),(57.95,59.1,"BROTHER?"),(59.3,60.3,"SHE'S..."),(60.36,63.1,"AWAAAAAKE!!!")]
f=lambda t:f"0:{int(t//60):02d}:{t%60:05.2f}"
o="[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Caladea,96,&H00F4FAFF,&H00101824,&H78000000,-1,1,5,5,5,60,60,0,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
GOLD=['HUNDRED','DOOR.','ARMY ASKS','GOLD?','WEAPON?','MONSTER?','SISTER.','WINDMILL!','CHEAT!','SLEEPY.','MIA!','WAKE UP?','ALWAYS.','CURSE.','ONE DAY.','ARMOR...','WAITED.','YEARS.','FIFTY.','ONE HUNDRED.','ONE MAN!','CHARGE!!!','SLEEPING.','CANNON!','FIRE!!!','PROMISED...','HERE.','BOTH!','BROTHER?','AWAAAAAKE!!!']
for a,b,t in L:
    big=132 if t in("AWAAAAAKE!!!","CHARGE!!!","FIRE!!!","MIA!","ONE HUNDRED.") else 112 if "GALAX" in t or "!!!" in t else 92
    if len(t)>12 and "YEEE" not in t:big=min(big,66 if len(t)>21 else 82 if len(t)>17 else 92)
    g=t
    for k in GOLD:
        if t.endswith(k):g=t[:-len(k)]+'{\\c&H4FC4FF&}'+k
    o+=f"Dialogue: 0,{f(a)},{f(b)},D,,0,0,0,,{{\\pos(520,{1402})\\fs{big}\\fscx70\\fscy70\\t(0,90,\\fscx108\\fscy108)\\t(90,160,\\fscx100\\fscy100)}}{g}\n"
open('cap.ass','w').write(o)
