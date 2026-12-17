"""Refreshes VanDrishti_SD2_Server/public from the built portal (vandrishti_sd2.html) and its data files.
Run after build.py:  python make_server_package.py"""
import os, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(HERE, '..', 'VanDrishti_SD2_Server', 'public')
s = open(os.path.join(HERE, 'vandrishti_sd2.html'), encoding='utf-8').read()
for a, b in [('https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js', 'lib/three.min.js'), ('https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js', 'lib/leaflet.js'),
             ('https://cdn.jsdelivr.net/npm/@turf/turf@6.5.0/turf.min.js', 'lib/turf.min.js'), ('https://cdn.jsdelivr.net/npm/jszip@3.10.1/dist/jszip.min.js', 'lib/jszip.min.js')]:
    assert s.count(a) == 1, a; s = s.replace(a, b)
head = '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<link rel="icon" href="logo.webp">\n<script src="vd-server.js"></script>\n'
open(os.path.join(P, 'index.html'), 'w', encoding='utf-8').write(head + s)
for f in ['blocks.json', 'ranges.json', 'samples.json', 'campa.json', 'logo.webp', 'thumb.jpg']: shutil.copy(os.path.join(HERE, f), os.path.join(P, f))
print('server package refreshed:', P)
