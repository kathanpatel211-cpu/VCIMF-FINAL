# CAMPA land bank, Sub-division 2

The source KMLs are as shared by the field staff (31 files; one Goral file is an identical copy and is skipped).

To rebuild `../campa.json`:

```bash
python locate.py kml ..        # range, beat and FRPIM phase of each plot -> located.json
python build_campa.py kml located.json ../campa.json
```

Then rebuild the portal with `build.py`, and run `make_server_package.py`.
