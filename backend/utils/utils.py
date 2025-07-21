# Utility to parse a CSV file into a structured JSON format.

import csv
import json

def parse_csv_to_json(input_path, output_path):
    items = []
    with open(input_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            # 1) Core fields
            objet      = row['objet'].strip()
            definition = row['definition'].strip()
            dossier    = row['dossier'].strip().lower() in ('1','true','yes','y', 'True')

            # 2) List fields: split on whitespace
            mots_cles = row.get('mots_cles','').strip()
            in_refs   = row.get('in','').strip()
            pt_refs   = row.get('pt','').strip()
            principes = row.get('principes','').strip()

            payload = {
                "objet":      objet,
                "definition": definition,
                "dossier":    dossier,
                "mots_cles":  mots_cles.split()   if mots_cles  else [],
                "in_refs":    in_refs.split()     if in_refs    else [],
                "pt_refs":    pt_refs.split()     if pt_refs    else [],
                "principes":  principes.split()   if principes  else []
            }
            items.append(payload)

    # Write out JSON
    with open(output_path, 'w', encoding='utf-8') as jf:
        json.dump(items, jf, ensure_ascii=False, indent=2)
    print(f"Wrote {len(items)} records to {output_path}")
    return items

if __name__ == "__main__":
    in_csv = "./model.csv"
    out_json = "./model.json"
    parse_csv_to_json(in_csv, out_json)
