import json
from PIL import Image, ImageDraw
import overlay as O
L = {d['n']: d for d in map(json.loads, open('log.jsonl'))}
R = {d['n']: d for d in map(json.loads, open('r3/log.jsonl'))}
def rows(log, n, spans):
    t = log[n]['text'].split('\n'); out = []
    for r0, r1 in spans:
        seg = t[r0:r1 + 1]; c0 = min(len(l) - len(l.lstrip()) for l in seg if l.strip()); c1 = max(len(l.rstrip()) for l in seg) + 2
        out.append((r0, r1, c0, c1))
    return out
S = {  # name: (log, frame, spans, headline, subline)
 'QUICKSTART': (L, 3, [(7, 16)], 'START A LEAGUE', 'Begin with eight teams in eight cities'),
 'TEAM': (L, 6, [(3, 4)], 'MEET YOUR OWNERS AND COACHES', 'Each owner and coach wants something different'),
 'STANDINGS': (L, 762, [(9, 9)], 'EVERY POSSESSION SIMULATED', 'The standings take shape over a full season'),
 'PLAYOFFS': (L, 765, [(8, 8)], 'PLAYOFFS', 'The 3 seed beats the 2 seed in six games'),
 'FINALS': (L, 767, [(9, 10)], 'CROWN A CHAMPION', 'Philadelphia wins back-to-back titles'),
 'AWARDS': (L, 769, [(9, 9)], 'AWARDS NIGHT', 'Riya Bondwood wins MVP'),
 'DRAFT': (L, 860, [(24, 24)], 'INFLUENCE THE LOTTERY', 'Choose which team moves up to the top pick'),
 'FREEAGENCY': (L, 856, [(25, 32)], 'INFLUENCE FREE AGENCY', 'Spend from the treasury to steer where a star signs'),
 'PULSE': (L, 779, [(7, 10)], 'KEEP THE FANS', 'Losing seasons cost a market its fans'),
 'SCANDAL': (L, 832, [(7, 7), (12, 15)], 'SCANDAL', "An owner's comments go viral and you decide the response"),
 'GAMBLING': (L, 785, [(9, 9), (14, 16)], 'GAMBLING SPONSORSHIP', 'An owner wants a $27M-a-year deal from a sportsbook'),
 'DESK': (L, 331, [(7, 9)], 'RUN THE LEAGUE', "Manage popularity, the treasury, and the league's legitimacy"),
 'RIVAL': (R, 332, [(7, 11)], 'A RIVAL LEAGUE FORMS', "It recruits players and fans in cities you haven't reached"),
 'EXPANSION': (L, 793, [(14, 27)], 'EXPAND THE LEAGUE', 'Add teams when a market can support one'),
 'BREAK': (L, 690, [(13, 13)], 'NEGOTIATE WITH THE PLAYERS', 'A failed deal can mean a work stoppage'),
}
import os; os.makedirs('shotsB', exist_ok=True); out = {}
for k, (log, n, spans, h, sub) in S.items():
    src = ('r3/' if log is R else 'frames/') + f'{n:05d}.png'
    O.render(src, rows(log, n, spans), h, 'B', f'shotsB/{k}.png', sub=sub, maxrow=10 if k == 'TEAM' else None); out[k] = f'shotsB/{k}.png'
t = Image.open('title.png').convert('RGB'); t.save('shotsB/TITLE.png'); out['TITLE'] = 'shotsB/TITLE.png'
e = t.copy(); d = ImageDraw.Draw(e); d.text((870, 740), 'Releasing in 2027 on Steam', font=O.F(52), fill=O.GOLD); e.save('shotsB/END.png'); out['END'] = 'shotsB/END.png'
json.dump(out, open('shots.json', 'w'), indent=1)
