"""Inspect the actual release packages. No Stellaris runtime required."""
from pathlib import Path
import re
from zipfile import ZipFile

dist = Path(__file__).resolve().parents[1] / 'dist'


def check(acot):
    package = dist / ('MCO-0.2.0_ACOT.zip' if acot else 'MCO-0.2.0.zip')
    with ZipFile(package) as archive:
        files = {name.split('/', 1)[1]: archive.read(name).decode('utf-8-sig')
                 for name in archive.namelist() if name.endswith(('.txt', '.yml')) and '/' in name}

    districts = files['common/districts/mco.txt']
    zones = files['common/zones/mco.txt']
    slots = files['common/zone_slots/mco.txt']
    jobs = files['common/pop_jobs/mco.txt']
    planet = files['common/planet_classes/mco.txt']
    effects = files['common/scripted_effects/mco_progress.txt']
    conversion = files['common/scripted_effects/mco_economy.txt']
    triggers = files['common/scripted_triggers/mco_power.txt']
    loc = files['localisation/english/mco_economy_l_english.yml']
    assert 'default_starting_district' not in districts
    assert 'starting_district = district_mco_residential' in planet
    assert districts.count('potential = { exists = owner uses_district_set = mco_librarium }') == 8
    assert districts.count('is_uncapped = { always = no }') == 2
    assert 'district_mco_servers_max_add = 20' in planet
    assert 'district_mco_simulation_max_add = 6' in planet
    for row in ('residential', 'power', 'mines', 'farms'):
        assert 'ROW = district_mco_' + row in conversion
    used = set(re.findall(r'slot_mco_\w+', districts))
    assert len(used) == 5 and used == set(re.findall(r'^(slot_mco_\w+) =', slots, re.M))
    for start in re.findall(r'start = (\w+)', slots):
        assert start + ' = {' in zones
    for group in re.findall(r'zone_sets = \{ (\w+) ', zones):
        assert 'slot_' + group in used
    names = set(re.findall(r'^(mco_\w+) =', jobs, re.M))
    assert names == set(re.findall(r'job_(mco_\w+)_add = 100', zones))
    assert len(names) == (24 if acot else 15)
    for name in names:
        assert 'job_' + name + ':0' in loc
        stem = name.rsplit('_', 1)[0]
        assert all(stem + '_' + role in names for role in ('machine', 'hive', 'specialist'))
    assert jobs.count('triggered_planet_modifier = { potential = { mco_powered = yes') == len(names)
    assert 'has_deficit = energy' in triggers
    assert 'zone_mco_command' in districts and 'tech_mco_strategic' in zones
    assert ('acot_sr_' in ''.join(files.values())) == acot

    # Exhaust all combinations of eligible tiers. Exactly one upkeep must
    # match, and it must charge the same tier as the heat display uses.
    levels = 6 if acot else 3
    rules = re.findall(r'mco_can_cool_(\d+) = yes .*?mco_per_tower value = (\d+) .*?mco_current value = (\d+)', effects)
    assert [(int(t), int(out), int(mult)) for t, out, mult in rules] == [
        (t, 5 << t, 1 << t) for t in range(levels, 0, -1)]
    charges = districts.split('district_mco_cooling = {')[1].split('\n}')[0]
    rows = re.findall(r'upkeep = \{ trigger = \{ (.*?) \} energy = (\d+)', charges)
    assert len(rows) == levels + 1
    for mask in range(1 << levels):
        enabled = {i + 1 for i in range(levels) if mask & (1 << i)}
        billed = []
        for condition, cost in rows:
            tests = re.findall(r'(NOT = \{ )?mco_can_cool_(\d+) = yes', condition)
            if all((int(t) in enabled) != bool(negated) for negated, t in tests):
                billed.append(int(cost))
        assert billed == [[2, 4, 8, 16, 24, 32, 48][max(enabled, default=0)]]
    print(package.name, len(names), 'jobs,', 1 << levels, 'cooling combinations passed')


if __name__ == '__main__':
    check(False)
    check(True)
