"""Builds the Steam desktop app folder from the current Raineurysm version.
Run from the repo root: python3 raineurysm-steam/build-raineurysm-steam-v1.py"""
import json, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
current = json.load(open(os.path.join(root, 'raineurysm-version.json'), encoding='utf-8'))['current']
src = open(os.path.join(root, current), encoding='utf-8').read()
# Steam does not allow outside payment links, so the donate button is hidden in this build.
hide_donate = '<style>.mtg-donate{display:none!important}</style>\n'
app_dir = os.path.join(root, 'raineurysm-steam', 'app')
os.makedirs(app_dir, exist_ok=True)
open(os.path.join(app_dir, 'index.html'), 'w', encoding='utf-8').write(src.replace('</head>', hide_donate + '</head>', 1))
print('built raineurysm-steam/app from', current)
