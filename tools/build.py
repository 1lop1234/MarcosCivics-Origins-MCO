"""Check the MCO playtest and build a launcher-ready ZIP using Python 3."""
import re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
mod = root / "MCO"
files = [root / "MCO.mod", *sorted(p for p in mod.rglob("*") if p.is_file())]
scripts = []
for path in files:
    if path.suffix not in {".txt", ".mod"}:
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
loc = (mod / "localisation/english/mco_l_english.yml").read_bytes()
assert loc.startswith(b'\xef\xbb\xbfl_english:')
keys = re.findall(r'^ ([\w.]+):0 ".*"$', loc.decode("utf-8-sig"), re.M)
assert len(keys) == len(set(keys)) == len(loc.splitlines())-1
for key in re.findall(r'(?:title|desc|name|custom_tooltip|fail_text)\s*=\s*(mco[\w.]+)', all_code):
    assert key in keys, key
events = re.findall(r'(?m)^country_event\s*=\s*\{\s*id\s*=\s*(mco\.\d+)', all_code)
assert len(events) == len(set(events)) == 7
assert set(re.findall(r'mco\.\d+', all_code)) == set(events)
for key in re.findall(r'(?:add_deposit|modifier|initializer|change_pc|add_research_option)\s*=\s*((?:\w+_)?mco\w*)', all_code):
    if key in {"d_mco_research_", "d_mco_mining_"}:
        continue
    assert re.search(r'(?m)^'+key+r'\s*=\s*\{',all_code), key
assert (root/"MCO.mod").read_text() == (mod/"descriptor.mod").read_text() + 'path="mod/MCO"\n'
yields = re.findall(r"YIELD = (\w+)", all_code)
assert len(yields) == 9
for value in yields:
    for station in ("mining", "research"):
        key = f"d_mco_{station}_{value}"
        assert key in keys and key+" = {" in all_code, key
for chain in ("mco_basics", "mco_large"):
    assert chain+"_title" in keys and chain+"_desc" in keys
    assert "event_chain = "+chain in all_code
visible = [e for e in re.split(r"(?m)^country_event = ", all_code) if "title =" in e]
assert len(visible) == 4 and all("picture =" in e for e in visible)
out = root / "dist/MCO-0.1.1.zip"
out.parent.mkdir(exist_ok=True)
with ZipFile(out, "w", ZIP_DEFLATED) as archive:
    for path in files:
        archive.write(path, path.relative_to(root))
with ZipFile(out) as archive:
    assert archive.testzip() is None
    for path in files:
        assert archive.read(path.relative_to(root).as_posix()) == path.read_bytes()
print(f"{out}: {len(files)} files, {len(events)} events, {len(keys)} English keys")
