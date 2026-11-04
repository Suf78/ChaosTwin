# SUMO network files

Commit one `.net.xml` per sample clip here.
Generate using:
  osmWebWizard.py  (fastest for real junctions)
or draw manually in netedit, then trim unused edges.

For the sublane model add to netconvert call:
  --default.lanewidth 3.5 --no-internal-links false
