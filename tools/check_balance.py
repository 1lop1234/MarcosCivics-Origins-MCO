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
assert len(bands)==6
def output(cooling,heat):
    margin = 100*(cooling-heat)/max(1,heat)
    name = next((name for op, threshold, name in bands if ops[op](margin,int(threshold))),"even")
    if name=="even":
        return 0
    block = read('static_modifiers').split('mco_output_'+name+' = {')[1].split('}')[0]
    values = [float(x) for x in re.findall(r'station_(?:gatherers|researchers)_produces_mult = ([-.\d]+)',block)]
    assert len(values)==2 and values[0]==values[1]
    return round(values[0]*100)
for scale in (1,10,100):
    for v in range(201):
        expected = (10 if v>=150 else 5 if v>=125 else 2 if v>=110 else
                    0 if v>95 else -5 if v>85 else -15 if v>60 else -30)
        assert output(v*scale,100*scale)==expected
assert output(10000,10010)==0 and output(5,0)==10
assert 'divide_variable = { which = mco_margin value = mco_demand }' in read('scripted_effects')
assert 'district_planet_modifier = { mco_cooling_capacity = 5 }' in read('zones')
gates=(mod/'common/scripted_triggers/mco_progress.txt').read_text()
assert list(map(int,re.findall(r'planet_size <= (\d+)',gates)))==[3,5,10,15,20]
assert list(map(int,re.findall(r'mco_active value < (\d+)',gates)))==[1,2,3,5,8,12]
assert 'tech_mega_engineering' in read('technology')
print('18 starting yields, 605 thermal cases, size limits and project capacities checked')
