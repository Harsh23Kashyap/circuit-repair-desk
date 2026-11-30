import json
import shutil
from pathlib import Path
from project_data import measured_data

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / 'website'
OUT = WEB / 'dist'

def build():
    data = measured_data()
    OUT.mkdir(exist_ok=True)
    (OUT / 'data.json').write_text(json.dumps(data, separators=(',', ':')) + '\n')
    page = (WEB / 'template.html').read_text().replace('@@CSS@@', (WEB / 'style.css').read_text()).replace('@@EDITOR@@', (WEB / 'editor.html').read_text())
    assert '@@' not in page
    (OUT / 'index.html').write_text(page)
    for name in ['app.js', 'icon.svg']:
        shutil.copyfile(WEB / name, OUT / name)
    for name in ['PROTOCOL-PART1.md','PROTOCOL-PART2.md','PROTOCOL-PART3.md','VCD-AMENDMENT.md','FINDINGS.md','QUALITY.md','THIRD_PARTY_NOTICES.md']:
        if (ROOT / name).exists():
            shutil.copyfile(ROOT / name, OUT / name)
    (OUT / '404.html').write_text('<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Circuit Repair Desk — page not found</title><style id="ui-page-styles">' + (WEB / 'style.css').read_text() + '</style></head><body><main id="ui-content" class="wrap section"><h1>No saved check at this path</h1><p>The repair evidence is in the workbench.</p><a class="primary" href="/circuit-repair-desk/">Open Circuit Repair Desk</a></main>' + (WEB / 'editor.html').read_text() + '</body></html>')
    print('Built actual evidence:', len(data['census']['cases']), 'pairs;',len(data['repair']['rows']),'repair comparisons')

if __name__ == '__main__':
    build()
