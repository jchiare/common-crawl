"""bom.py - adds up parts.csv, adds parts-extra.md, and writes docs/PARTS.md. Edit those two, not PARTS.md.   python3 design/bom.py"""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'docs')
R = list(csv.DictReader(open(os.path.join(HERE, 'parts.csv')))); tot, by, seen = {}, {}, 0
for r in R:
    r['sum'] = int(r['qty'])*float(r['unit_usd']); tot[r['group']] = tot.get(r['group'], 0)+r['sum']; by[r['price_from']] = by.get(r['price_from'], 0)+r['sum']
T = sum(tot.values()); save = sum(eval(r['skip_for_cheapest']) for r in R if r['skip_for_cheapest'])
L = [f"""# Parts list

**Total: about ${T:.0f} for the machine and both racks**, before tax and shipping. It comes from ten shops: three you can walk into (Home Depot, Target, Walmart) and seven that ship. My guess for shipping is $45 to $65. Buy it in two trips, using the lists below.

The original $100 is not achievable. **The cheapest version that still works and is still safe is about ${round((T-save)/5)*5}**: one rack instead of two, a cheaper wash pump, and a mains cord and old baking mat you already own.

## What you will really spend

| | Everything | Leanest start |
|---|---|---|
| Machine | ${T:.0f} (two racks) | ${round((T-save)/5)*5} (one rack, cheaper pump) |
| Dishes | $228 (two sets) | $131 (one set) |
| Tools (you own a drill) | about $140 | about $140 |
| Shipping, my guess | $45 to $65 | $40 to $60 |
| **Total before tax** | **about ${round((T+228+140+55)/10)*10}** | **about ${round((T-save+131+140+50)/10)*10}** |

Prices were looked up on 21 and 22 December 2026. "Store page" means I saw the price on the shop's own page. "Search result" means I only saw it in a search listing, so check it. "Estimate" is my guess.

"""]
L.append("## Shopping lists\n\n**Trip 1 is all you need for the week 1 test. Buy trip 2 only after that test passes.**\n\n")
for t, extra in (('1', 'Also for trip 1: one plate, a thermometer, a saw, a hacksaw, a file, a multimeter, the small drill bits and the drill guide.'), ('2', 'Also for trip 2: one bowl, one cup, one of each cutlery, the rest of the tools table and the printed templates. Buy the full dish sets only after you have measured these and corrected `geometry.py`.')):
    q = [r for r in R if r['trip'] == t]; L.append(f"### Trip {t}: ${sum(r['sum'] for r in q):.0f}\n\n")
    for s in dict.fromkeys(r['shop'] for r in R):
        z = [r for r in q if r['shop'] == s]
        if z: L.append(f"- [ ] **{s}**, ${sum(r['sum'] for r in z):.0f}: " + '; '.join((r['qty']+' x ' if r['qty'] != '1' else '')+r['part'] for r in z) + '\n')
    L.append('\n'+extra+'\n\n')
for g in tot:
    L.append(f"## {g}: ${tot[g]:.2f}\n\n| Part | Qty | Each | Price from | Note |\n|---|---|---|---|---|\n")
    for r in R:
        if r['group'] == g: L.append(f"| {'['+r['part']+']('+r['link']+')' if r['link'] else r['part']} | {r['qty']} | ${float(r['unit_usd']):.2f} | {r['price_from']} | {r['note']} |\n")
    L.append('\n')
L.append("How sure the total is: " + ', '.join(f"${v:.0f} from {k}" for k, v in by.items()) + ".\n\n")
L.append(open(os.path.join(HERE, 'parts-extra.md')).read())
open(os.path.join(D, 'PARTS.md'), 'w').write(''.join(L)); print({t: round(sum(r['sum'] for r in R if r['trip'] == t)) for t in '12'}, f'total {T:.2f}, cheapest {T-save:.2f}', tot, by)
