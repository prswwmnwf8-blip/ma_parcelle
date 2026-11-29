# Ma parcelle

Application web de terrain pour **se repérer sur une parcelle cadastrale** avec le GPS du téléphone : on y voit si l'on est dans la parcelle, à quelle distance se trouve la limite la plus proche et dans quelle direction aller vers chaque angle.

Parcelle par défaut : **0D 1300, Saint-Savinien (17)**, 2 828 m².

> ⚠️ Le cadastre n'est pas un bornage. Seule une limite fixée par un géomètre-expert fait foi. L'application donne une indication pour s'orienter, à vérifier sur place.

## Contenu

| Chemin | Rôle |
|---|---|
| `index.html` | L'application, en un seul fichier, sans dépendance ni compilation |
| `sw.js` | Service worker : garde la page et les données en mémoire pour un usage sans réseau |
| `donnees/<idu>.json` | Une parcelle et ses voisines (contours IGN) |
| `outils/recuperer_parcelle.py` | Script qui télécharge une parcelle auprès de l'IGN et écrit le fichier de données |

## Utilisation

- Adresse de base : la parcelle par défaut (`173970000D1300`).
- Autre parcelle : `index.html?p=<identifiant>`, par exemple `?p=173970000D1298`. Le fichier `donnees/<identifiant>.json` doit exister.
- Sur le terrain, ouvrez la page **une première fois avec du réseau** : elle reste ensuite disponible hors ligne.
- Boussole : le bouton « Activer la boussole » fait tourner les flèches de guidage selon la direction du téléphone (tenu à plat, haut de l'écran devant soi) et indique « droit devant », « à droite », etc. Sur iPhone, Safari demande une autorisation. La carte tourne aussi pour que le haut de l'écran soit la direction du téléphone ; le bouton « N » à droite de la carte remet le nord en haut.
- Recalage : placez-vous sur un angle reconnaissable (borne, coin de clôture), choisissez-le, puis appuyez sur « Je suis ici ». Le décalage mesuré entre GPS et plan est retiré de toutes les positions suivantes et mémorisé sur le téléphone.
- Points relevés : nommez le point (borne, piquet, clôture…) et appuyez sur « Relever ce point ». Avec le GPS, la position est moyennée pendant 10 s (restez immobile) ; le recalage est appliqué. Les points sont dessinés sur la carte (P1, P2…) et gardés dans le téléphone.
- Export pour un géomètre : **CSV** (Lambert-93, CC46 et WGS84, séparateur point-virgule et virgule décimale pour Excel en français), **GeoJSON** (QGIS, avec le contour de la parcelle) et **KML** (Google Earth). Les angles cadastraux peuvent être ajoutés (`ANG-A`…), marqués comme non mesurés. Sur téléphone, « Partager… » envoie les trois fichiers par mail ou messagerie.

Le GPS du téléphone ne fonctionne que si la page est servie en **https** (GitHub Pages par exemple), pas en ouvrant le fichier localement.

## Ajouter une parcelle

```bash
python3 outils/recuperer_parcelle.py --insee 17397 --section D --numero 1300
```

Options : `--rayon` (mètres de voisinage, 350 par défaut) et `--sortie` (chemin du fichier). Le script n'utilise que la bibliothèque standard de Python et interroge le service WFS public de l'IGN (`data.geopf.fr`, couche `CADASTRALPARCELS.PARCELLAIRE_EXPRESS:parcelle`), qui ne demande pas de clé.

Un champ facultatif `exemple` (point de départ de la simulation) peut être ajouté à la main dans le fichier JSON. Il est conservé quand le script régénère le fichier :

```json
"exemple": {"systeme": "cc46", "x": 1417250.50, "y": 5193022.58, "libelle": "le point de la fiche cadastrale"}
```

## Systèmes de coordonnées

| Code | Nom | Usage |
|---|---|---|
| EPSG:4326 | WGS84, latitude/longitude | GPS du téléphone, données IGN |
| EPSG:2154 | Lambert-93 | Projection légale nationale |
| EPSG:3946 | RGF93 CC46 (conique conforme zone 46) | Zone de Saint-Savinien, utilisée sur la fiche cadastrale |
| EPSG:25830 | UTM zone 30N | Cartes et GPS de randonnée |

Les conversions sont codées directement dans `index.html` (ellipsoïde GRS80), sans bibliothèque. RGF93 et WGS84 diffèrent de moins d'un mètre, ce qui est négligeable face à la précision d'un GPS de téléphone (5 à 15 m sous les arbres).

À Saint-Savinien, la longitude est **ouest** : `-0.6437` ou `0.6437 O`. Sans le signe, on se retrouve à une centaine de kilomètres à l'est.

## Mise en ligne (GitHub Pages)

Le dépôt doit être public pour un hébergement gratuit. Dans GitHub, ouvrez **Settings**, puis **Pages**. Dans **Source**, choisissez *Deploy from a branch*, la branche `main` et le dossier `/ (root)`, puis cliquez sur **Save**. L'adresse est alors de la forme `https://<compte>.github.io/ma_parcelle/`.
