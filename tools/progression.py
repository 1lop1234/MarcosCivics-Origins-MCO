"""Generate linked techs, guide entries, notifications and choice effects from one catalog."""
from pathlib import Path

# key, title, tier, base cost, prerequisite keys, unlock text
BASE = [
 ('asteroids','Larger Asteroids',1,1000,'','Digitize asteroids of any size. You can now clear Collapsed Archives.'),
 ('planets','Barren Worlds I',1,1500,'asteroids','Digitize barren and cold barren planets and moons up to size 5. Try the small moon of your home gas giant. Resolve anomalies first.'),
 ('rock10','Barren Worlds II',1,2000,'planets','The barren world size limit rises to 10.'),
 ('rock15','Barren Worlds III',2,3500,'rock10','The barren world size limit rises to 15.'),
 ('rock20','Barren Worlds IV',2,5000,'rock15','The barren world size limit rises to 20. Your size 16 home system target now qualifies.'),
 ('rockall','Barren Worlds V',3,8000,'rock20','Digitize barren and cold barren worlds of any size.'),
 ('gas','Gas Giant Compression',4,14000,'rockall','Digitize gas giants. Allow one quarter per size and plan cooling before starting.'),
 ('stars','Stellar Digitization I',5,20000,'gas tech_mega_engineering','Digitize class T, M and K stars. The original star remains in the system as a Digital Echo.'),
 ('bright','Stellar Digitization II',5,26000,'stars','Digitize class G, F, A and B stars and red giants.'),
 ('remnants','Stellar Remnants',5,32000,'bright','Digitize neutron stars and pulsars.'),
 ('holes','Singularity Digitization',5,40000,'remnants','Digitize black holes.'),
 ('focus','Focused Archives',3,6000,'asteroids tech_cruisers','Choose research or basic resources. Each cycle adds 2 heat.'),
 ('precise','Precision Archives',4,11000,'focus tech_battleships','Choose one science or basic resource. Each cycle adds 3 heat.'),
 ('industry','Industrial Archives',4,14000,'precise','Select alloys or consumer goods. Each cycle adds 4 heat.'),
 ('strategic','Strategic Archives',5,18000,'industry','Select gases, crystals or motes once you know their respective extraction technology. Each cycle adds 5 heat.'),
 ('cold1','Industrial Cooling',2,3000,'asteroids','Each cooling district now supplies 10 cooling.'),
 ('cold2','Cryogenic Cooling',3,7000,'cold1','Each cooling district now supplies 20 cooling.'),
 ('cold3','Advanced Cooling',4,14000,'cold2','Each cooling district now supplies 40 cooling.'),
]
SLOTS = [2,3,5,8,12]
for i,cap in enumerate(SLOTS,1):
    BASE.append((f'parallel{i}',f'Parallel Digitization {i}',i,[1500,3500,7500,14000,24000][i-1],
                 'asteroids' if i==1 else f'parallel{i-1}',f'Run up to {cap} projects simultaneously.'))
ACOT = [
 ('dm','Dark Matter Archives',5,22000,'strategic tech_mine_dark_matter','Choose Dark Matter for 6 heat per cycle.'),
 ('de','Dark Energy Archives',5,32000,'dm tech_mine_dark_energy','Choose Dark Energy for 8 heat per cycle.'),
 ('se','Stellarite Archives',5,50000,'de tech_dark_matter_power_core_se tech_acot_stellarite_mastery','Choose Stellarite for 12 heat per cycle.'),
 ('light','Light Matter Archives',5,65000,'se tech_dark_matter_power_core_oe','Choose Light Matter for 14 heat per cycle.'),
 ('cold4','Dark Matter Cooling',5,24000,'cold3 dm','Each cooling district now supplies 80 cooling.'),
 ('cold5','Dark Energy Cooling',5,34000,'cold4 de','Each cooling district now supplies 160 cooling.'),
 ('cold6','Stellarite Cooling',5,52000,'cold5 se','Each cooling district now supplies 320 cooling.'),
 ('servers_dm','Dark Matter Servers',5,26000,'dm','Server Halls now boost both station types by 10% in total.'),
 ('servers_de','Dark Energy Servers',5,36000,'servers_dm de','Server Halls now boost both station types by 15% in total.'),
]
# Mode, name, tech, heat, deposit resource, base yield, harvesting requirement.
RARE = [
 ('alloys','Alloys','industry',4,'alloys',1.25,''),
 ('goods','Consumer Goods','industry',4,'consumer_goods',1.875,''),
 ('gas','Exotic Gases','strategic',5,'exotic_gases',0.625,'tech_mine_exotic_gases'),
 ('motes','Volatile Motes','strategic',5,'volatile_motes',0.625,'tech_mine_volatile_motes'),
 ('crystals','Rare Crystals','strategic',5,'rare_crystals',0.625,'tech_mine_rare_crystals'),
]
EXOTIC = [
 ('dm','Dark Matter','dm',6,'sr_dark_matter',0.625,''),
 ('de','Dark Energy','de',8,'acot_sr_dark_energy',0.625,''),
 ('light','Light Matter','light',14,'acot_sr_light_matter',0.625,''),
 ('se','Stellarite','se',12,'acot_sr_stellarite',0.625,''),
]

def tech(key):
    return key if key.startswith('tech_') else 'tech_mco_'+key

def generate(mod, acot=False):
    def write(name, text):
        p=mod/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(text.replace("\n  \n","\n"),encoding='utf-8')
    loc=['l_english:']
    def label(key,text):
        loc.append(f' {key}:0 "{text}"')
    techs=BASE+(ACOT if acot else [])
    rare=RARE+(EXOTIC if acot else [])
    research=events=chains=''
    for i,(key,title,tier,cost,req,description) in enumerate(techs,100):
        chain='mco_'+{'asteroids':'large'}.get(key,key)
        number=f'mco.{i}'
        picture='GFX_evt_asteroid_approaching_planet' if key=='asteroids' else 'GFX_evt_alien_planet'
        prerequisites=' '.join(map(tech,req.split()))
        research+=f'''{tech(key)} = {{
 area = engineering
 icon = "tech_space_mining_{tier}"
 category = {{ voidcraft }}
 tier = {tier}
 cost = {cost}
 weight = 100
 prerequisites = {{ {prerequisites} }}
 potential = {{ has_origin = origin_mco_librarium }}
}}
'''
        label(tech(key),title)
        label(tech(key)+'_desc',description)
        if key.startswith('parallel'):
            continue
        if key.startswith('cold') or key.startswith('servers'):
            continue
        label(chain+'_title','Librarium - '+title)
        label(chain+'_desc',description)
        label(number+'.name',title)
        label(number+'.desc',description)
        chains+=f'''{chain} = {{
 icon = "gfx/interface/icons/situation_log/situation_log_main_quest.dds"
 picture = {picture}
 situation_log_category = developments
}}
'''
        events+=f'''country_event = {{
 id = {number}
 is_triggered_only = yes
 trigger = {{
  has_origin = origin_mco_librarium
  last_increased_tech = {tech(key)}
  NOT = {{ has_event_chain = {chain} }}
 }}
 title = {number}.name
 desc = {number}.desc
 picture = {picture}
 immediate = {{
  begin_event_chain = {{ event_chain = {chain} target = root }}
  {'add_research_option = tech_mco_planets' if key=='asteroids' else ''}
 }}
 option = {{ name = OK }}
}}
'''
    import re
    actions=' '.join(re.findall(r'^ id = (mco\.\d+)',events,re.M))
    write('common/technology/mco.txt',research)
    write('common/on_actions/mco_unlocks.txt','on_tech_increased = { events = { '+actions+' } }\n')
    write('common/event_chains/mco_unlocks.txt',chains)
    slots='mco_slot_available = {\n OR = {\n  NOT = { is_variable_set = mco_active }\n  check_variable = { which = mco_active value < 1 }\n'
    for i,cap in enumerate(SLOTS,1):
        slots+=f'  AND = {{ has_technology = tech_mco_parallel{i} check_variable = {{ which = mco_active value < {cap} }} }}\n'
    slots+=' }\n}\n'
    targets='''mco_eligible = {
 OR = {
  AND = {
   mco_rock = yes
   OR = { planet_size <= 3 $EMPIRE$ = { has_technology = tech_mco_asteroids } }
  }
  AND = {
   NOT = { exists = owner }
   is_terraforming = no
   has_anomaly = no
   OR = {
    AND = {
     OR = { is_planet_class = pc_barren is_planet_class = pc_barren_cold }
     OR = {
'''
    for k,limit in zip(['planets','rock10','rock15','rock20'],[5,10,15,20]):
        targets+=f'      AND = {{ planet_size <= {limit} $EMPIRE$ = {{ has_technology = {tech(k)} }} }}\n'
    targets+='''      $EMPIRE$ = { has_technology = tech_mco_rockall }
     }
    }
'''
    for k,classes in [('gas','gas_giant'),('stars','t_star m_star k_star'),('bright','g_star f_star a_star b_star m_giant_star'),('remnants','neutron_star pulsar'),('holes','black_hole')]:
        group=' '.join('is_planet_class = pc_'+x for x in classes.split())
        targets+=f'    AND = {{ OR = {{ {group} }} $EMPIRE$ = {{ has_technology = {tech(k)} }} }}\n'
    write('common/scripted_triggers/mco_progress.txt',slots+targets+'   }\n  }\n }\n}\n')
    effects='''mco_count_cooling = {
 export_modifier_to_variable = { modifier = mco_cooling_capacity variable = mco_current }
'''
    for i in range(6 if acot else 3,0,-1):
        effects+=f' {"if" if i==(6 if acot else 3) else "else_if"} = {{ limit = {{ owner = {{ has_technology = tech_mco_cold{i} }} }} multiply_variable = {{ which = mco_current value = {2**i} }} }}\n'
    effects+=' change_variable = { which = mco_current value = 5 }\n}\n'
    if acot:
        z=mod/'common/zones/mco.txt'
        z.write_text(z.read_text().replace('zone_mco_servers = {','''zone_mco_servers = {
 triggered_country_modifier = {
  potential = { owner = { has_technology = tech_mco_servers_dm } }
  station_gatherers_produces_mult = 0.05
  station_researchers_produces_mult = 0.05
 }
 triggered_country_modifier = {
  potential = { owner = { has_technology = tech_mco_servers_de } }
  station_gatherers_produces_mult = 0.05
  station_researchers_produces_mult = 0.05
 }'''))
    modes=[('random','Random','',1,''),('science','Random research','focus',2,''),('basic','Random resources','focus',2,'')]
    sciences=['physics','society','engineering']
    basics=['minerals','energy','food']
    modes.extend((k,k.title(),'precise',3,'') for k in sciences+basics)
    deposits=''
    for mode,title,gate,heat,resource,amount,needed in rare:
        modes.append((mode,title,gate,heat,needed))
        for station in ['mining','research']:
            key=f'd_mco_{station}_{mode}'
            label(key,f'Archived {title} (+{amount})')
            label(key+'_desc','Recovered during digitization.')
            deposits+=f'''{key} = {{
 station = shipclass_{station}_station
 is_for_colonizable = no
 resources = {{ category = orbital_{station}_deposits produces = {{ {resource} = {amount} }} }}
 drop_weight = {{ weight = 0 }}
}}
'''
    write('common/deposits/mco_advanced.txt',deposits)
    events+='''country_event = {
 id = mco.10
 title = mco.10.name
 desc = mco.10.desc
 picture = GFX_evt_asteroid_approaching_planet
 is_triggered_only = yes
'''
    label('mco.10.name','Start Digitization')
    label('mco.10.desc','Spend 100 Energy Credits once. Choose what to archive every 90 days. Random gives 65% research and 35% basic resources. Each successful cycle expands the capital by one.')
    effects+='mco_clear_mode = {\n'
    for mode,title,gate,heat,needed in modes:
        label('mco_pick_'+mode,f'{title} (+{heat} heat per cycle)')
        condition=' '.join('has_technology = '+tech(x) for x in (gate,needed) if x)
        events+=' option = {\n  name = mco_pick_'+mode+'\n'
        if condition:
            events+='  trigger = { '+condition+' }\n'
        events+=f'  hidden_effect = {{ mco_begin = {{ MODE = {mode} HEAT = {heat} }} }}\n }}\n'
        effects+=f' remove_planet_flag = mco_mode_{mode}\n'
    write('events/mco_progress.txt',events+'}\n')
    effects+='''}
mco_science_station = {
 if = { limit = { has_planet_flag = mco_unassigned } set_planet_flag = mco_research }
}
mco_choose_yield = {
'''
    for i,(mode,*_) in enumerate(modes[1:]):
        effects+=f' {"if" if i==0 else "else_if"} = {{\n  limit = {{ has_planet_flag = mco_mode_{mode} }}\n'
        if mode in ('science','basic'):
            effects+=f'  mco_random_{mode} = yes\n'
        elif mode in basics:
            effects+=f'  mco_give_{mode} = yes\n'
        elif mode in sciences:
            effects+=f'  mco_science_station = yes\n  mco_add_yield = {{ YIELD = {mode}_6 }}\n'
        else:
            effects+=f'  mco_add_yield = {{ YIELD = {mode} }}\n'
        effects+=' }\n'
    effects+=''' else = {
  random_list = {
   65 = { mco_random_science = yes }
   35 = { mco_random_basic = yes }
  }
 }
 remove_planet_flag = mco_unassigned
}
mco_random_science = {
 mco_science_station = yes
 random_list = {
'''
    for k in sciences:
        effects+=f'  1 = {{ mco_add_yield = {{ YIELD = {k}_6 }} }}\n'
    effects+=' }\n}\nmco_random_basic = {\n random_list = {\n'
    for k in basics:
        effects+=f'  1 = {{ mco_give_{k} = yes }}\n'
    effects+=' }\n}\n'
    for k in basics:
        effects+=f'''mco_give_{k} = {{
 if = {{
  limit = {{
   event_target:mco_empire = {{
    OR = {{ is_machine_empire = yes owner_species = {{ OR = {{ is_lithoid = yes is_robotic = yes }} }} }}
   }}
  }}
  mco_add_yield = {{ YIELD = {k}_{2 if k=="food" else 6} }}
 }}
 else = {{ mco_add_yield = {{ YIELD = {k}_4 }} }}
}}
'''
    write('common/scripted_effects/mco_progress.txt',effects)
    write('localisation/english/mco_progress_l_english.yml','\ufeff'+'\n'.join(loc)+'\n')

if __name__=='__main__':
    generate(Path(__file__).resolve().parents[1]/'MCO')
