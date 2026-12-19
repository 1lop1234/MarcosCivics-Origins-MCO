"""Librarium district catalog. Emit a self-contained set for either edition."""
from pathlib import Path

# Key, title, job icon, normal output, workforce heat, full job energy, optional input.
SERVERS = [
    ('servers','Astral Server Optimization','physicist',.01,.01,1,3,''),
    ('mining','Resource Indexing','engineer',.02,0,1,3,''),
    ('science','Scientific Indexing','physicist',0,.02,1,3,''),
    ('thermal','Thermal Optimization','engineer',0,0,-5,3,''),
    ('compression','Archive Compression','physicist',0,0,1,4,''),
]
ACOT_SERVERS = [
    ('dm','Dark Matter Processing','physicist',.015,.015,3,5,'sr_dark_matter'),
    ('de','Dark Energy Processing','physicist',.02,.02,5,8,'acot_sr_dark_energy'),
    ('se','Stellarite Processing','physicist',.03,.03,8,12,'acot_sr_stellarite'),
]
# Advanced tier, monthly energy, supplementary fuel, monthly fuel
COOLING = [(0,2,'',0),(1,4,'',0),(2,8,'exotic_gases',.1),(3,16,'rare_crystals',.2),
           (4,24,'sr_dark_matter',.25),(5,32,'acot_sr_dark_energy',.25),(6,48,'acot_sr_stellarite',.25)]

def generate_economy(mod: Path, acot: bool):
    def write(folder, text):
        target=mod/'common'/folder/'mco.txt'
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text("\n".join(line.rstrip() for line in text.splitlines())+"\n",encoding='utf-8')
    loc=['l_english:']
    def label(key,text):
        loc.append(f' {key}:0 "{text}"')
    slots,zones,districts,jobs=[],[],[],[]
    def slot(key,title,start):
        slots.append(f'''slot_mco_{key} = {{
 start = zone_mco_{start}
 included_zone_sets = {{ mco_{key} }}
}}
''')
        label('slot_mco_'+key,title)
    def zone(group,key,title,icon,description,body='',condition='',buildings=1):
        zones.append(f'''zone_mco_{key} = {{
 icon = GFX_district_specialization_{icon}
 base_buildtime = 180
 zone_sets = {{ mco_{group} }}
 potential = {{ is_planet_class = pc_mco_librarium {condition} }}
 resources = {{ category = planet_zones cost = {{ minerals = 300 }} }}
 max_buildings = {buildings}
 included_buildings = {{ all }}
{body}
}}
''')
        label('zone_mco_'+key,title)
        label('zone_mco_'+key+'_desc',description)
    def district(key,title,icon,slot_keys,cost,energy,description,body='',resources='',cap=False,wide=False):
        layout='custom_gui = planet_district_entry_width_3\n district_width = 3' if wide else 'district_width = 1'
        districts.append(f'''district_mco_{key} = {{
 icon = district_{icon}
 gridbox = district_{icon}
 district_background = district_{icon}
 {layout}
 base_buildtime = {360 if cost>=600 else 240}
 {'is_uncapped = { always = no }' if cap else 'is_uncapped = {}'}
 zone_slots = {{ {slot_keys} }}
 show_on_uncolonized = {{ uses_district_set = mco_librarium }}
 potential = {{ exists = owner uses_district_set = mco_librarium }}
 resources = {{
  category = planet_districts
  cost = {{ minerals = {cost} }}
  {'upkeep = { energy = '+str(energy)+' }' if energy else ''}
{resources}
 }}
{body}
}}
''')
        label('district_mco_'+key,title)
        label('district_mco_'+key+'_plural',title)
        label('district_mco_'+key+'_desc',description)
    slot('services','Residential Services','services')
    zone('services','services','Civic Services','urban','Provides local amenities.', ' district_planet_modifier = { planet_amenities_add = 100 }')
    for key,title,check,job in [
        ('assembly','Assembly Lines','is_machine_empire = yes','replicator'),
        ('brood','Brood Chambers','is_hive_empire = yes','spawning_drone'),
        ('clinics','Population Clinics','is_gestalt = no','healthcare')]:
        zone('services',key,title,'healthcare','Adds 50 workforce positions per residential level.',
             f' district_planet_modifier = {{ job_{job}_add = 50 }}',f'owner = {{ {check} }}')
    district('residential','Residential Arcology','city','slot_city_government slot_city_01 slot_city_02 slot_mco_services',
             800,5,'Housing, government, two urban specializations and a municipal service.',
             ' planet_modifier = { planet_housing_add = 1500 }',wide=True)
    for key,title,icon,slotkey,script in [
        ('power','Grid Arcologies','generator','energy','technicians'),
        ('mines','Extraction Arcologies','mining','minerals','miners'),
        ('farms','Cultivation Arcologies','farming','food','farmers')]:
        district(key,title,icon,f'slot_{slotkey} slot_{slotkey}_urban',300,1,
                 'Provides basic production jobs appropriate to the inhabitants.',
                 f''' planet_modifier = {{ planet_housing_add = 200 }}
 inline_script = {{ script = jobs/{script}_add AMOUNT = @base_rural_district_jobs }}''')
    slot('cooling','Cooling','pumps')
    zone('cooling','pumps','Coolant Pumps','healthcare','Circulates coolant through the archives. Towers retain basic cooling during shortages.')
    tiers=COOLING[:7 if acot else 4]
    charges=[]
    triggers=['mco_powered = { owner = { NOT = { has_deficit = energy } } }']
    for tier,energy,resource,amount in reversed(tiers):
        if tier:
            fuel=f'NOT = {{ has_deficit = {resource} }}' if resource else ''
            triggers.append(f'mco_can_cool_{tier} = {{ mco_powered = yes owner = {{ has_technology = tech_mco_cold{tier} {fuel} }} }}')
        checks=[f'NOT = {{ mco_can_cool_{t} = yes }}' for t,*_ in tiers if t>tier]
        if tier:
            checks.append(f'mco_can_cool_{tier} = yes')
        supply=f'{resource} = {amount}' if resource else ''
        charges.append('  upkeep = { trigger = { '+' '.join(checks)+f' }} energy = {energy} {supply} }}')
    district('cooling','Cooling Towers','generator','slot_mco_cooling',400,0,
             'Provides 5 base cooling per level. The best available technology with fuel sets output and upkeep.',
             ' planet_modifier = { mco_cooling_capacity = 5 }','\n'.join(charges))
    slot('servers','Processing','servers')
    district('servers','Server Halls','arcology_housing','slot_mco_servers',600,1,
             'Each level supports 100 workforce. Output and job upkeep scale with employment. Limit 20.',
             ' planet_modifier = { planet_housing_add = 100 }',cap=True)
    for key,title,icon,mining,science,heat,power,fuel in SERVERS+(ACOT_SERVERS if acot else []):
        values=[]
        if mining: values.append(f'station_gatherers_produces_mult = {mining}')
        if science: values.append(f'station_researchers_produces_mult = {science}')
        if key=='compression': values.append('empire_size_districts_mult = -0.005')
        supply=f'{fuel} = 0.25' if fuel else ''
        gate={'dm':'servers_dm','de':'servers_de','se':'se'}.get(key)
        condition=f'owner = {{ has_technology = tech_mco_{gate} }}' if gate else ''
        bonus={'thermal':'Removes 5 heat per full job.',
               'compression':'Reduces empire size from districts by 0.5% per full job.'}.get(
               key,f'Mining stations +{mining*100:g}%, research stations +{science*100:g}% per full job.')
        parts=[]
        for role,category,check in [
            ('specialist','specialist','is_gestalt = no'),
            ('machine','complex_drone','is_machine_empire = yes'),
            ('hive','complex_drone','is_hive_empire = yes')]:
            gestalt=category=='complex_drone'
            name=f'mco_{key}_{role}'
            parts.append(f''' triggered_district_planet_modifier = {{
  potential = {{ owner = {{ {check} }} }}
  job_{name}_add = 100
 }}''')
            active='mco_powered = yes'+(f' owner = {{ NOT = {{ has_deficit = {fuel} }} }}' if fuel else '')
            output=' triggered_country_modifier = { potential = { '+active+' } '+' '.join(values)+' }' if values else ''
            field='mco_thermal_relief' if heat<0 else 'mco_processor_heat'
            jobs.append(f'''{name} = {{
 category = {category}
 swappable_data = {{
  default = {{
   icon = {icon}
   building_icon = building_research_lab_1
   condition_string = {'DRONE' if gestalt else 'SPECIALIST'}_JOB_TRIGGER
  }}
 }}
 possible_precalc = can_fill_{'drone' if gestalt else 'specialist'}_job
 possible = {{ {'can_think' if gestalt else 'complex_specialist_job_check_trigger'} = yes }}
 resources = {{
  category = planet_jobs
  upkeep = {{ energy = {power} {supply} }}
 }}
 triggered_planet_modifier = {{ potential = {{ {active} }} {field} = {abs(heat)} }}
{output}
 weight = {{ weight = @{category}_job_weight }}
}}
''')
            job={'specialist':'Astral Server Optimizer','machine':'Astral Server Unit','hive':'Astral Server Drone'}[role]
            if key!='servers': job+=' - '+title
            label('job_'+name,job)
            label('job_'+name+'_plural',job+'s' if key=='servers' else job)
            label('job_'+name+'_desc',bonus)
            label('mod_job_'+name+'_add',job+' Jobs')
        zone('servers',key,title,'physics',bonus+' Requires occupied jobs.','\n'.join(parts),condition)
    # Benefits are evaluated on the host district, so an empty row produces nothing.
    slot('archives','Automated Archives','archive')
    production=[]
    for key,title,icon,res,quantity in [
        ('archive','Cultural Archive','culture_worker','unity',4),
        ('trade','Commercial Archive','urban','trade',6)]:
        zone('archives',key,title,icon,f'Produces {quantity} {res} per district. Industrial Archives adds 50% output, 2 energy upkeep and 1 heat.',
             buildings=2)
        condition=f'has_zone = {{ zone = zone_mco_{key} }} mco_powered = yes'
        production.extend([
            f'  produces = {{ trigger = {{ {condition} }} {res} = {quantity} }}',
            f'  produces = {{ trigger = {{ {condition} owner = {{ has_technology = tech_mco_industry }} }} {res} = {quantity//2} }}'])
    district('archives','Automated Archives','arcology_leisure','slot_mco_archives',600,4,
             'Automated cultural or commercial output. Energy shortages stop production.',
             ''' planet_modifier = { mco_machine_heat = 2 }
 triggered_planet_modifier = {
  potential = { owner = { has_technology = tech_mco_industry } }
  modifier = { mco_machine_heat = 1 }
 }''','\n'.join(production)+'''
  upkeep = { trigger = { owner = { has_technology = tech_mco_industry } } energy = 2 }''')
    slot('simulation','Simulation Chambers','fleet')
    district('simulation','Simulation Chambers','city','slot_mco_simulation',900,6,
             'Six districts maximum. Each consumes 6 energy and creates 3 heat. A shortage suspends simulations.',
             ' planet_modifier = { mco_machine_heat = 3 }',
             '  upkeep = { trigger = { has_zone = { zone = zone_mco_command } } energy = 4 }',cap=True)
    for key,title,icon,bonus,desc in [
        ('fleet','Strategic Simulation','duelist','country_naval_cap_add = 4','+4 naval capacity'),
        ('tactics','Tactical Simulation','trophy_hunter','ship_fire_rate_mult = 0.005','+0.5% fire rate'),
        ('diplomacy','Diplomatic Simulation','bureaucrat','diplo_weight_mult = 0.01','+1% diplomatic weight'),
        ('admin','Administrative Archive','urban','empire_size_districts_mult = -0.01','-1% empire size from districts')]:
        zone('simulation',key,title,icon,desc+' per powered district.',
             f' triggered_district_country_modifier = {{ potential = {{ mco_powered = yes }} {bonus} }}')
    for key,stat in [('encrypt','encryption'),('decrypt','decryption')]:
        body='\n'.join(f''' triggered_country_modifier = {{
  potential = {{ mco_powered = yes num_districts = {{ type = district_mco_simulation value >= {n} }} }}
  intel_{stat}_add = 1
 }}''' for n in [3,6])
        zone('simulation',key,stat.title()+' Array','physics','One level at three powered districts and another at six.',body)
    zone('simulation','command','Advanced Command Simulation','duelist',
         'Each powered district provides 4 naval capacity and 0.5% fire rate for 4 additional energy and 2 extra heat.',
         """ triggered_district_country_modifier = {
  potential = { mco_powered = yes }
  country_naval_cap_add = 4
  ship_fire_rate_mult = 0.005
 }
 district_planet_modifier = { mco_machine_heat = 2 }
""",
         'owner = { has_technology = tech_mco_strategic }')
    write('districts','\n'.join(districts))
    write('zone_slots','\n'.join(slots))
    write('zones','\n'.join(zones))
    write('pop_jobs','\n'.join(jobs))
    (mod/'common/scripted_triggers/mco_power.txt').write_text('\n'.join(triggers)+'\n')
    fields={'mco_cooling_capacity':'Cooling Capacity','mco_processor_heat':'Server Heat',
            'mco_machine_heat':'Automation Heat','mco_thermal_relief':'Thermal Relief'}
    modifiers=[]
    for key,title in fields.items():
        label('mod_'+key,title)
        good='no' if key.endswith('heat') else 'yes'
        modifiers.append(f'{key} = {{ category = planet good = {good} icon = mod_planet_max_districts_add }}')
    write('scripted_modifiers','\n'.join(modifiers)+'\n')
    for key,title in [('servers','Server Halls'),('simulation','Simulation Chambers')]:
        label('mod_district_mco_'+key+'_max_add','Maximum '+title)
    (mod/'localisation/english/mco_economy_l_english.yml').write_text('\ufeff'+'\n'.join(loc)+'\n',encoding='utf-8')
