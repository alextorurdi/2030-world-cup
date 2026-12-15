TIMOR-LESTE PAGE — THE 211 FILES
=================================

Upload the CONTENTS of this package to the root of your repository.

CORE FILES
----------
associations/timor-leste.html
data/profiles/timor-leste.json
timor-leste-profile.css
timor-leste-profile.js
timor-leste-board-entry.json

SOURCE IMAGES
-------------
TIMOR-LESTE.wps exposes 109 source images:

- 1 direct pbs.twimg.com media URL
- 108 X /status/.../photo/N URLs

The WPS does not expose the original pbs.twimg.com basename for those
108 X photo links. The profile therefore initially uses logical asset:// keys.

Run once from repository root:

    pip install requests gallery-dl
    python download-timor-leste-images.py

The downloader:
1. resolves each source tweet;
2. downloads the exact media;
3. strips only its temporary order prefix;
4. keeps the real original X-media basename and extension;
5. writes the files into assets/timor-leste/source/;
6. rewrites data/profiles/timor-leste.json with the final local paths.

After it succeeds, commit the rewritten JSON and downloaded images.

You may then delete:
download-timor-leste-images.py
timor-leste-image-manifest.json
assets/timor-leste/source/.gitkeep

MAIN BOARD
----------
Update the existing Timor-Leste object in associations.json if present.

"code": "TLS"
"status": "active"
"logo": "./assets/logos/afc/023.png"
"page": "./associations/timor-leste.html"

The source says "2030 Status: In contention"; active maps to the board's in-race status.

IMPORTANT:
#023 is The 211 Files issue number. If your actual FFTL crest has another filename
under assets/logos/afc/, change only the logo path.

HISTORICAL XI
-------------
Formation: 4-3-3

GK Ramos Maxanches (2014–2016)
RB Alfredo Esteves (2004–2008)
CB Adelino Trindade (2010–2018)
CB Filomeno Junior (2018–)
LB Nelson Viegas (2016–)
DM Eusebio de Almeida (2007–2015)
CM Nataniel Reis (2014–2018)
CM Anggisu Barbosa (2008–2016)
RW Paulo Gali Freitas (2018–)
CF João Pedro (2018–)
LW Rufino Gama (2016–2022)

SOURCE FIDELITY
---------------
The page follows TIMOR-LESTE.wps, including the 2025 ASEAN accession context,
the 2017 eligibility-scandal framing, the supplied 2026 domestic and international
chronology and the March 2027 opening of the 2030 qualifying road.
