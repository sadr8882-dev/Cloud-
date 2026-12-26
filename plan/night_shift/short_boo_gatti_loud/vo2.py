exec(open('vo.py').read().split('J=[')[0]+open('vo.py').read()[open('vo.py').read().index('def go'):open('vo.py').read().index('with Thr')])
V='yl2ZDV1MzN4HbQJbMihG'
J=[(f'd_{s}',V,"[screaming at the top of his lungs] HE'S NOT TRYING TO SCARE YOU!!!",s) for s in(1,2,3)]+[(f'e_{s}',V,"[terrified, screaming] IT'S HIS... IT'S HIS...!!!",s) for s in(1,2)]
with ThreadPoolExecutor(3) as p:
    for r in p.map(go,J):print(*r)
