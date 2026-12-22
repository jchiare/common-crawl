"""bom.py - adds up parts.csv, adds parts-extra.md, and writes docs/PARTS.md. Edit those two, not PARTS.md.   python3 design/bom.py"""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'docs')
R = list(csv.DictReader(open(os.path.join(HERE, 'parts.csv')))); tot, by, seen = {}, {}, 0
for r in R:
    r['sum'] = int(r['qty'])*float(r['unit_usd']); tot[r['group']] = tot.get(r['group'], 0)+r['sum']; by[r['price_from']] = by.get(r['price_from'], 0)+r['sum']
T = sum(tot.values()); save = sum(eval(r['skip_for_cheapest']) for r in R if r['skip_for_cheapest'])
L = [f"""# Parts list

**Total: about ${T:.0f} for the machine and both racks**, before tax and shipping. The links go to about 14 mail-order shops, so shipping could add $80 to $120. Group orders to cut that: buy the wash pump with its hose, and look for the brick, cord, button and buzzer at one electronics distributor. Keep the exact lid switches.

The original $100 is not achievable. **The cheapest version that still works and is still safe is about ${T-save:.0f}**: one rack instead of two, a cheaper wash pump, and a mains cord you already own.

## What you will really spend

| | Everything | Leanest start |
|---|---|---|
| Machine | ${T:.0f} (two racks) | ${T-save:.0f} (one rack, cheaper pump) |
| Dishes | $228 (two sets) | $131 (one set) |
| Tools (you own a drill) | about $130 | about $130 |
| Shipping, my guess | $80 to $120 | $60 to $100 |
| **Total before tax** | **about ${round((T+228+130+100)/10)*10}** | **about ${round((T-save+131+130+80)/10)*10}** |

Prices were looked up on 21 and 22 December 2026. "Store page" means I saw the price on the shop's own page. "Search result" means I only saw it in a search listing, so check it. "Estimate" is my guess.

"""]
for g in tot:
    L.append(f"## {g}: ${tot[g]:.2f}\n\n| Part | Qty | Each | Price from | Note |\n|---|---|---|---|---|\n")
    for r in R:
        if r['group'] == g: L.append(f"| {'['+r['part']+']('+r['link']+')' if r['link'] else r['part']} | {r['qty']} | ${float(r['unit_usd']):.2f} | {r['price_from']} | {r['note']} |\n")
    L.append('\n')
L.append("How sure the total is: " + ', '.join(f"${v:.0f} from {k}" for k, v in by.items()) + ".\n\n")
L.append(open(os.path.join(HERE, 'parts-extra.md')).read())
open(os.path.join(D, 'PARTS.md'), 'w').write(''.join(L)); print(f'total {T:.2f}, cheapest {T-save:.2f}', tot, by)
