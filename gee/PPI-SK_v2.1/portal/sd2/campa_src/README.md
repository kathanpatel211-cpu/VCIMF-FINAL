# CAMPA land bank, Sabarkantha Division

The source KMLs are as shared by the field staff (31 files; one Goral file is an identical copy and is skipped).

To rebuild `../campa.json`:

```bash
python locate.py kml ..        # range, beat and FRPIM phase of each plot -> located.json
python build_campa.py kml located.json ../campa.json
```

Then rebuild the portal with `build.py`, and run `make_server_package.py`.

## Division file (CAMPA_FINAL, Dec 2026)

`kml_final/` holds the 45 further KMLs/KMZs of the division CAMPA_FINAL set (its inner "CAMPA sub division 2.zip" is identical to `kml/`).
`campa_sd2_30.json` is the 30-plot Sub-division 2 file above. To rebuild the 76-plot `../campa.json` (CAMPA-01..30 unchanged, 31..76 added):

```bash
python add_campa_final.py
```

Notes: the small "x Ha CA Proposal" files map about 1-2 ha each; the figure in their file names is not the mapped area.
Four plots (Kala x2, two CA proposals near Raigadh) lie 20-130 m outside the FRPIM forest blocks and are assigned to the nearest range.
"Nana baval he-20 Campa" largely overlaps CAMPA-23 Nana Baval (32.7 ha).

## Additional Raigadh file (new_campa, Dec 2026)

`kml_extra/` holds 11 further plots, all in Raigadh (CAMPA-77..87). `add_campa_final.py` numbers them after `kml_final/`, so earlier ids do not change.
"a hamirgadh campa ha.30 2027.28.kml" is really a KMZ (zipped); the script detects this.
