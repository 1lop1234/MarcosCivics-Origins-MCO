"""Check the MCO playtest and build a launcher-ready ZIP using Python 3."""
import re
import sys
import shutil
import tempfile
from progression import generate, BASE, ACOT, RARE, EXOTIC
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
mod = root / "MCO"
acot = "--acot" in sys.argv
suffix = "_ACOT" if acot else ""
stage = tempfile.TemporaryDirectory()
source = mod
mod = shutil.copytree(source, Path(stage.name)/"MCO")
generate(mod, acot)
if not acot:
    for path in mod.rglob("*"):
        if path.is_file():
            assert path.read_bytes() == (source/path.relative_to(mod)).read_bytes(), "Run python3 tools/progression.py"
files = [root / "MCO.mod", *sorted(p for p in mod.rglob("*") if p.is_file())]
scripts = []
for path in files:
    if path.suffix not in {".txt", ".mod", ".asset", ".gfx"}:
        continue
    data = path.read_text(encoding="utf-8-sig")
    clean = re.sub(r'"[^"\n]*"|#[^\n]*', '', data)
    depth = 0
    for i, line in enumerate(clean.splitlines(), 1):
        assert '"' not in line, (path, i)
        for brace in re.findall('[{}]', line):
            depth += 1 if brace == '{' else -1
            assert depth >= 0, (path, i)
    assert depth == 0, path
    scripts.append(clean)

all_code = "\n".join(scripts)
keys = []
for path in (mod/"localisation/english").glob("*.yml"):
    loc = path.read_text(encoding="utf-8")
    assert loc.startswith("\ufeffl_english:")
    found = re.findall(r'^ ([\w.]+):0 ".*"$', loc, re.M)
    assert len(found) == len(loc.splitlines())-1
    keys.extend(found)
assert len(set(keys)) == len(keys)
for key in re.findall(r'(?:title|desc|name|custom_tooltip|fail_text)\s*=\s*(mco[\w.]+)', all_code):
    assert key in keys, key
events = re.findall(r'(?m)^country_event\s*=\s*\{\s*id\s*=\s*(mco\.\d+)', all_code)
assert len(events) == len(set(events)) == (30 if acot else 26)
assert set(re.findall(r'mco\.\d+', all_code)) == set(events)
for key in re.findall(r'(?:add_deposit|modifier|initializer|change_pc|add_research_option)\s*=\s*((?:\w+_)?mco\w*)', all_code):
    if key in {"d_mco_research_", "d_mco_mining_"}:
        continue
    assert re.search(r'(?m)^'+key+r'\s*=\s*\{',all_code), key
assert (root/"MCO.mod").read_text() == (mod/"descriptor.mod").read_text() + 'path="mod/MCO"\n'
yields = re.findall(r"YIELD = (\w+)", all_code)
assert len(set(yields)) == 9 + len(RARE) + (len(EXOTIC) if acot else 0)
for value in yields:
    for station in ("mining", "research"):
        key = f"d_mco_{station}_{value}"
        assert key in keys and key+" = {" in all_code, key
for chain in ("mco_basics", "mco_large", "mco_planets"):
    assert chain+"_title" in keys and chain+"_desc" in keys
    assert "event_chain = "+chain in all_code
visible = [e for e in re.split(r"(?m)^country_event = ", all_code) if "title =" in e]
assert len(visible) == (27 if acot else 23) and all("picture =" in e for e in visible)
# Scripted effects parse square brackets as macro syntax. Log dynamic values in events.
for path in (mod/"common/scripted_effects").glob("*.txt"):
    assert not re.search(r'log\s*=\s*"[^"\n]*\[', path.read_text()), path
zones = (mod/"common/zones/mco.txt").read_text()
for name, block in re.findall(r"^(zone_mco_\w+) = \{(.*?)^\}", zones, re.M | re.S):
    assert "included_buildings =" in block, name
    assert name in keys and name+"_desc" in keys, name
assert len(re.findall(r"^district_mco_", (mod/"common/districts/mco.txt").read_text(), re.M)) == 8
catalog = BASE + (ACOT if acot else [])
assert set(re.findall(r"tech_mco_\w+",all_code)) == {"tech_mco_"+t[0] for t in catalog}
assert acot == ("acot_sr_" in all_code)
for key, _, tier, _, req, _ in catalog:
    name="tech_mco_"+key
    assert name in keys and name+"_desc" in keys
    assert "has_technology = "+name in all_code, name
    for dependency in req.split():
        if not dependency.startswith("tech_"):
            assert any(t[0]==dependency and t[2]<=tier for t in catalog)
# Resolve the particle chain from the ambient object to the DDS masks.
gfx = mod/"gfx/particles"
visual_code = "\n".join(p.read_text() for p in files if p.suffix in {".asset", ".gfx"} or p.parent.name == "ambient_objects")
vfx = (mod/"common/scripted_effects/mco_visuals.txt").read_text()
for phase, days in (("scan",90),("echo",-1)):
    assert len(re.findall(rf"STAGE = {phase} SCALE = [0-9.]+ DAYS = {days} ",vfx)) == 3
    for link, ref in (("entity","entity"),("particle","effect"),("type","particles")):
        key = f'"mco_{phase}_{ref}"'
        assert f'{link} = {key}' in visual_code and f'name = {key}' in visual_code
    assert f'name = "mco_{phase}_object"' in visual_code
    particle = (gfx/"mco"/f"{phase}.asset").read_text()
    masks = re.findall(r'file = "([^"]+\.dds)"',particle)
    assert len(masks) == 3
    for mask in masks:
        raw = (mod/mask).read_bytes()
        side = 64 if mask.endswith("bit.dds") else 512
        assert raw[:4] == b"DDS " and len(raw) == 128 + 4*side**2
        assert int.from_bytes(raw[12:16],"little") == int.from_bytes(raw[16:20],"little") == side
        assert min(raw[131::4]) == 0 and max(raw[131::4]) > 200
assert all_code.count("mco_scan = yes") == 2
assert "has_planet_flag = mco_projected" in vfx
out = root / f"dist/MCO-0.2.0{suffix}.zip"
out.parent.mkdir(exist_ok=True)
# Isolate the diagnostic package from earlier launcher paths.
folder = "MCO_020"+suffix
entries = {f"{folder}/{p.relative_to(mod).as_posix()}": p.read_bytes()
           for p in files if p.is_relative_to(mod)}
if acot:
    descriptor = folder+"/descriptor.mod"
    entries[descriptor] = entries[descriptor].replace(b'0.2.0"', b'0.2.0 ACOT"', 1)
entries[folder+".mod"] = entries[folder+"/descriptor.mod"] + f'path="mod/{folder}"\n'.encode()
with ZipFile(out, "w", ZIP_DEFLATED) as archive:
    for name, data in entries.items():
        archive.writestr(name, data)
with ZipFile(out) as archive:
    assert archive.testzip() is None
    for name, data in entries.items():
        assert archive.read(name) == data
    origin = archive.read(folder+"/common/governments/civics/mco.txt").decode()
    assert "origin_mco_librarium = {" in origin and "is_origin = yes" in origin
    assert "origin_mco_librarium" in keys and "mco_start_NAME" in keys
    assert "initializers = { mco_start }" in origin
    assert archive.read(folder+"/common/solar_system_initializers/mco.txt").startswith(b"mco_start = {")
    assert "mcoload.1.name" in keys and "mcoload.1.desc" in keys
print(f"{out}: {len(files)} files, {len(events)} gameplay events plus load check, {len(keys)} English keys")
