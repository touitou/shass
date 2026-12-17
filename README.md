# ש״ס

[קידושין יח ע״ב](https://touitou.github.io/shass/?daf=Kiddushin.18b) · 10 segments, 20 Rachi et 4 Tosfot. Capture de talmud.dev et références contrôlées sur Sefaria. Le mot de rappel מי reste hors sélection. Test avec `python test_kiddushin.py`.

## Nazir 22

[עמוד א](https://touitou.github.io/shass/?daf=22a#a3) · [עמוד ב](https://touitou.github.io/shass/?daf=22b#b4)

Le lecteur ouvre par défaut les pages nettes de [talmud.dev](https://talmud.dev/?tractate=Nazir&page=22a&lang=fr#daf), capturées à 5× en WebP sans perte, avec les polices Mekorot. La correspondance exploite les identifiants du lecteur et les positions des mots rendus, vérifiés contre les 46 références de Sefaria. Les appels de données de talmud.dev indiquent HebrewBooks pour le texte de base. Le logiciel de Shaun Regenbaum est sous licence MIT (vendor/talmud-MIT.txt). Cette licence ne s’étend pas aux contenus des éditeurs. La mise en page de talmud.dev diffère du fac-similé, notamment dans les marges et la répartition des Tosfot.

Le menu ••• permet de régler l’intensité de 8 à 55 % (24 % par défaut), de retrouver le scan de 1884 ou de charger les PDF originaux HebrewBooks 36100_41 et 36100_42. Les empreintes SHA-256 sont vérifiées avant l’affichage avec PDF.js 4.10.38 (Mozilla, Apache 2.0). Les fichiers restent en mémoire dans le navigateur et sont à rouvrir après rechargement. Les liens partagés depuis ce mode ouvrent Vilna 1884. Les liens Daf Yomi pointent vers les pages de l’éditeur.

Les deux faces sont consultables sans compte. Un clic sur la Guemara (jaune), Rachi (vert) ou Tosfot (bleu) sélectionne toute la famille de passages reliés. Maj + clic étend la sélection. Sur écran tactile, activer « Passages consécutifs » dans le menu. Échap efface, les flèches changent de face et + ou − modifient le zoom. Le menu permet de partager la sélection et d’ouvrir le PDF.

Dans les deux éditions imprimées, le premier Tosfot sur Nazir 22b se trouve physiquement en bas de 22a. Utiliser le bouton de renvoi qui apparaît pour passer d’un côté à l’autre. Les gloses marginales ne sont pas indexées. Aucun Ran ou Rabbénou Guershom n’a été ajouté à ces pages.

## Sources

- [Talmud Bavli, Vilna, Romm, 1884, vol. IX](https://archive.org/details/Talmud_Bavli_Vilna_images) dans la collection marquée [Public Domain Mark 1.0](https://creativecommons.org/publicdomain/mark/1.0/). Fichier Talmud_Bavli_Vilna_A_V09_Nedarim_Nazir_1884_images.pdf, MD5 1d1c39628fcf524241002633135d0523. Les pages PDF 289 et 290 (indices 288 et 289) ont été extraites avec leurs flux et masques originaux. Le rendu PyMuPDF de chaque extrait a été comparé pixel par pixel au volume complet sans différence. Le navigateur affiche des WebP en 3284 × 5263, qualité 94, avec les marges et une couche SVG. La compression WebP est avec perte. Les PDF restent disponibles.
- [Sefaria](https://www.sefaria.org/Nazir.22a), API texts et links. La version vocalisée William Davidson Edition est indiquée CC BY-NC. Les textes servent à la comparaison locale. Les fichiers publics de données contiennent les références, les scores et les coordonnées, sans transcription des éditions Sefaria. Vérifier les licences par version avant toute réutilisation du texte.
- Tesseract et [tessdata_best heb](https://github.com/tesseract-ocr/tessdata_best), Apache 2.0. Les PDF HebrewBooks ne sont pas hébergés dans ce dépôt.

## Contrôle du scan de 1884

Les 15 segments, 21 Rachi et 10 Tosfot correspondant aux références directes locales des deux pages sont indexés. Le découpage des lignes et des débuts de commentaire a été guidé manuellement dans engine/nazir22.py. Le moteur affine les bords sur l'encre, recalcule les coordonnées des mots après OCR et classe les références par similarité du texte hébreu normalisé. Sur ces 46 zones, la référence attendue arrive en tête avec au moins 21,5 points d’avance sur la suivante parmi les références de même type. Les similarités moyennes sont 97,0 pour la Guemara, 62,7 pour Rachi et 63,1 pour Tosfot. Ces valeurs mesurent la ressemblance textuelle et ne donnent pas une probabilité d’exactitude. Le modèle hébreu lit difficilement le כתב רש״י. La vérification visuelle des bornes reste nécessaire.

## Utilisation locale

Python 3.12, Tesseract 5 et le modèle hébreu sont nécessaires pour régénérer les zones. L’affichage statique fonctionne indépendamment de Python.

```sh
pip install -r requirements.txt
curl -fLsS https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/heb.traineddata -o heb.traineddata
export TESSDATA_PREFIX="$PWD"
python check.py
python generate.py Nazir 22
python generate.py --recheck Nazir 22
cmp staging/Nazir/22/candidate.json nazir22.json
python generate.py Berakhot 2a
python -m http.server 8080
```

Dans un second terminal, exécuter `playwright install chromium` puis `python test_reader.py`. La variable CHROME accepte un chemin d’exécutable. Le test couvre 390, 820 et 1280 px, zoom, sélection directe et inverse, lien, plage, effacement et renvoi entre les faces.

## Génération en cours de développement

Nazir 22 renvoie son URL directement. L’option --recheck régénère une proposition séparée. Les mots OCR restent dans cache/words.json. Le dépôt ne remplace jamais nazir22.json lors d’une génération.

Pour une autre page, par exemple `python generate.py בבא קמא כג`, le catalogue choisit un volume. Le moteur compare les deux faces avec l’index OCR du volume, conservé en cache. Il utilise HTTP Range pour récupérer la table PDF et les objets utiles. Pour Nazir 22, les plages totalisent 1 735 761 octets hors index et textes. Un serveur sans réponse 206, une structure PDF incompatible ou une recherche ambiguë interrompt la génération. La recherche suppose que les deux faces se suivent dans le volume.

Les propositions non validées vont dans staging avec le PDF et un fichier review.json. Berakhot 2a a donné cinq propositions de Guemara après filtrage spatial et aucun commentaire publiable automatiquement. Les autres volumes ne sont pas tous testés. Les commentaires qui chevauchent plusieurs segments demandent encore une vérification. Le lecteur public est limité à Nazir 22 et Kiddushin 18b. Les archives, calendriers, nouvelles publications autonomes et tâches planifiées restent à développer après validation de la détection générale.
