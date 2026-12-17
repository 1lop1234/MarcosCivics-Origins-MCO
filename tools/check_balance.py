"""Check the scripted balance tables independently of the game client."""
import operator
import re
from pathlib import Path

mod = Path(__file__).resolve().parents[1] / 'MCO'
def read(folder):
    return (mod/'common'/folder/'mco.txt').read_text()

deposits = re.findall(r'^d_mco_(?:mining|research)_(\w+)_([246]) = \{[^}]*produces = \{ (\w+) = ([\d.]+)', read('deposits'), re.M)
assert len(deposits) == 18
for kind, base, resource, amount in deposits:
    assert resource in (kind, kind+'_research') and float(amount) == int(base)*0.625

ops = {'>=':operator.ge, '>':operator.gt, '<=':operator.le, '<':operator.lt, '=':operator.eq}
bands = re.findall(r'which = mco_margin value ([<>=]+) (-?\d+) \} \}\s+add_modifier = \{ modifier = mco_(\w+)',read('scripted_effects'))
assert len(bands)==7
for margin in range(-150,151):
    name = next(name for op, threshold, name in bands if ops[op](margin,int(threshold)))
    expected = (10 if margin>=25 else 5 if margin>=10 else 2 if margin>0 else
                0 if margin==0 else -5 if margin>-10 else -15 if margin>-25 else -30)
    if name=='even':
        assert expected==0
    else:
        block = read('static_modifiers').split('mco_output_'+name+' = {')[1].split('}')[0]
        for station in ('gatherers','researchers'):
            assert f'station_{station}_produces_mult = {expected/100}\n' in block
assert 'district_planet_modifier = { mco_cooling_capacity = 5 }' in read('zones')
events = (mod/'events/mco.txt').read_text().split('\ncountry_event = {')
for tech in ('asteroids','planets'):
    event, = [e for e in events if 'last_increased_tech = tech_mco_'+tech in e]
    assert 'title =' in event and 'begin_event_chain' in event and 'hide_window' not in event
    assert re.search(r'id = (mco\.\d+)',event)[1] in read('on_actions')
print('18 yields, 301 temperature margins and both unlock notifications checked')
