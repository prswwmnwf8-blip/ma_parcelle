#!/usr/bin/env python3
"""Récupère une parcelle cadastrale et ses voisines auprès de l'IGN (Géoplateforme).

Source : IGN Parcellaire Express (PCI), service WFS public de data.geopf.fr, sans clé.
Sortie : donnees/<idu>.json, lu par index.html.

Exemple :
    python3 outils/recuperer_parcelle.py --insee 17397 --section D --numero 1300

Seule la bibliothèque standard de Python est utilisée.
"""
import argparse
import datetime
import json
import math
import pathlib
import sys
import urllib.parse
import urllib.request

WFS = "https://data.geopf.fr/wfs/ows"
COUCHE = "CADASTRALPARCELS.PARCELLAIRE_EXPRESS:parcelle"
PAGE = 1000


def wfs(**params):
    q = {"SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature",
         "TYPENAMES": COUCHE, "OUTPUTFORMAT": "application/json", **params}
    url = WFS + "?" + urllib.parse.urlencode(q)
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


def section_code(s):
    """'D' -> '0D', 'ZP' -> 'ZP' (le PCI code la section sur deux caractères)."""
    s = s.strip().upper()
    return s.rjust(2, "0")


def arrondi(coords):
    if isinstance(coords[0], (int, float)):
        return [round(coords[0], 6), round(coords[1], 6)]
    return [arrondi(c) for c in coords]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--insee", required=True, help="code INSEE de la commune, ex. 17397")
    ap.add_argument("--section", required=True, help="section cadastrale, ex. D ou 0D")
    ap.add_argument("--numero", required=True, help="numéro de parcelle, ex. 1300")
    ap.add_argument("--rayon", type=float, default=350, help="rayon des voisines en mètres (défaut 350)")
    ap.add_argument("--sortie", default=None, help="fichier de sortie (défaut donnees/<idu>.json)")
    a = ap.parse_args()

    sec, num = section_code(a.section), a.numero.strip().rjust(4, "0")
    filtre = f"code_insee='{a.insee}' AND section='{sec}' AND numero='{num}'"
    cible = wfs(CQL_FILTER=filtre)["features"]
    if not cible:
        sys.exit(f"Parcelle introuvable : {a.insee} {sec} {num}")
    cible = cible[0]
    pr = cible["properties"]

    # Centre approximatif de la parcelle et emprise de recherche
    pts = [p for poly in cible["geometry"]["coordinates"] for ring in poly for p in ring]
    lon0 = sum(p[0] for p in pts) / len(pts)
    lat0 = sum(p[1] for p in pts) / len(pts)
    dlat = a.rayon / 110574
    dlon = a.rayon / (111320 * math.cos(math.radians(lat0)))
    bbox = f"{lat0 - dlat},{lon0 - dlon},{lat0 + dlat},{lon0 + dlon},urn:ogc:def:crs:EPSG::4326"

    feats, start = [], 0
    while True:
        page = wfs(BBOX=bbox, COUNT=PAGE, STARTINDEX=start)["features"]
        feats += page
        if len(page) < PAGE:
            break
        start += PAGE

    parcelles = []
    vus = set()
    for f in feats:
        p = f["properties"]
        if p["idu"] in vus:
            continue
        vus.add(p["idu"])
        parcelles.append({"s": p["section"], "n": p["numero"], "c": p["contenance"],
                          "g": arrondi(f["geometry"]["coordinates"])})
    parcelles.sort(key=lambda p: (p["s"], p["n"]))

    sortie = {
        "idu": pr["idu"],
        "commune": pr["nom_com"],
        "code_insee": pr["code_insee"],
        "departement": pr["code_dep"],
        "section": pr["section"],
        "numero": pr["numero"],
        "feuille": pr["feuille"],
        "contenance": pr["contenance"],
        "source": "IGN Parcellaire Express (Géoplateforme, data.geopf.fr)",
        "date": datetime.date.today().isoformat(),
        "rayon_m": a.rayon,
        "parcelles": parcelles,
    }
    racine = pathlib.Path(__file__).resolve().parent.parent
    chemin = pathlib.Path(a.sortie) if a.sortie else racine / "donnees" / f"{pr['idu']}.json"
    # On conserve le point d'exemple éventuellement ajouté à la main dans l'ancien fichier
    if chemin.exists():
        ancien = json.loads(chemin.read_text(encoding="utf-8"))
        if "exemple" in ancien:
            sortie["exemple"] = ancien["exemple"]
    chemin.write_text(json.dumps(sortie, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{pr['nom_com']} {pr['section']} {int(pr['numero'])} : {len(parcelles)} parcelles -> {chemin}")


if __name__ == "__main__":
    main()
