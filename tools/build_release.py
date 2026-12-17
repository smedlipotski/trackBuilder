"""Validate bundled payloads and create an offline Cinema 4D distribution."""
import ast
import base64
import csv
import json
from pathlib import Path
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
script = ROOT / 'F1_Circuit_Splines.py'
source = script.read_text(encoding='utf-8')
tree = ast.parse(source)
values = {}
for node in tree.body:
    if isinstance(node, ast.Assign):
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id in ('DATA_B85', 'MONTREAL_ENV_B85'):
                values[target.id] = ast.literal_eval(node.value)
def decode(name):
    return json.loads(zlib.decompress(base64.b85decode(values[name])).decode('utf-8'))
tracks = decode('DATA_B85')
assert len(tracks) == 19
for name, entry in tracks.items():
    for folder, key in [('tracks', 'track'), ('racelines', 'race')]:
        path = ROOT / 'source_data' / folder / (name + '.csv')
        with path.open(encoding='utf-8') as handle:
            rows = [list(map(float, row)) for row in csv.reader(line for line in handle if line.strip() and not line.startswith('#'))]
        assert rows == entry[key], f'Embedded data differs from {path}'
assert decode('MONTREAL_ENV_B85') == json.loads((ROOT / 'Montreal_Environment_Data.json').read_text())
files = [script, ROOT/'README.md', ROOT/'LICENSE', ROOT/'GPL3.txt', ROOT/'DATA_LICENSE_LGPL3.txt', ROOT/'NOTICE.md']
files += list((ROOT/'source_data').rglob('*')) + list((ROOT/'docs').rglob('*'))
files += [ROOT/name for name in ['Montreal_Environment_Data.json','Montreal_Alignment.json','Montreal_Environment_Preview.png','Lap_Record_Sources.json']]
output = ROOT/'dist'/'F1_Circuit_Splines.zip'
output.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(files):
        if path.is_file():
            archive.write(path, Path('F1_Circuit_Splines') / path.relative_to(ROOT))
with zipfile.ZipFile(output) as archive:
    assert archive.testzip() is None
print(f'Validated 19 track datasets and Montreal payload; created {output}')
