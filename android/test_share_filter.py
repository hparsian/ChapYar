"""Check the declared Android share targets without emulating a device."""
from pathlib import Path
import xml.etree.ElementTree as ET

android = '{http://schemas.android.com/apk/res/android}'
root = ET.parse(Path(__file__).with_name('AndroidManifest.xml'))
activity = root.find("./application/activity[@%sname='.MainActivity']" % android)
assert activity.get(android+'exported') == 'true'
for action in ('SEND', 'SEND_MULTIPLE'):
    types = set()
    for rule in activity.findall('intent-filter'):
        if not any(a.get(android+'name') == 'android.intent.action.'+action
                   for a in rule.findall('action')):
            continue
        assert any(c.get(android+'name') == 'android.intent.category.DEFAULT'
                   for c in rule.findall('category'))
        types.update(d.get(android+'mimeType') for d in rule.findall('data'))
    assert types == {'image/*', 'application/pdf', 'application/octet-stream'}, (action, types)
