# Utility to parse a CSV file.
import sys

sys.path.append("..")
import csv
from typing import List
from app.db.schemas.definitions import DetailedDefinition


def parse_csv(file)-> List[DetailedDefinition]:
    items = []
    contents = file.read().decode("utf-8")
    reader = csv.DictReader(contents.splitlines())
    for row in reader:
        # 1) Core fields
        objet      = row['objet'].strip()
        definition = row['definition'].strip()

        # 2) List fields: split on whitespace
        mots_cles = row.get('mots_cles','').strip()
        in_refs   = row.get('in','').strip()
        pt_refs   = row.get('pt','').strip()
        principes = row.get('principes','').strip()

        payload = {
            "objet":      objet,
            "definition": definition,
            "dossier":    True,
            "mots_cles":  mots_cles.split()   if mots_cles  else [],
            "in_refs":    in_refs.split()     if in_refs    else [],
            "pt_refs":    pt_refs.split()     if pt_refs    else [],
            "principes":  principes.split()   if principes  else []
        }

        items.append(DetailedDefinition(**payload))

    return items

if __name__ == "__main__":
    in_csv = "./model.csv"
    out_json = "./model.json"

    parsed = parse_csv(in_csv)
    print(parsed)