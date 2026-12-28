<!-- auto-generated; run: uv run python scripts/documentation/review_plan/generate.py -->

# Review plan

The CCNLs of one tax sector share its INPS and tax rules, so the plan groups them by sector: the shared rules are verified once for the group, and the CCNL of the first review round anchors it. Before rules derived from the same source are promoted for the other CCNLs of a group, at least one more CCNL of the group is reviewed in full.

Groups are ordered by the workers they cover, then by their weak (`assumed` or `missing`) rules; the CCNLs within a group follow the same order. *Aggregator* marks a CCNL whose main source is a table service rather than a contracting party or an official body: its rules are the first to re-source. Workers is the estimate each CCNL file declares: the CCNLs of one comparto (such as the four Istruzione e Ricerca sections) repeat its figure, so a group total overstates the workers and serves only to rank the groups.

| Group | CCNLs | Workers | Weak | Derived | Verified | Aggregator | Anchor |
|---|---:|---:|---:|---:|---:|---:|---|
| pubblica-amministrazione | 14 | 7 548 000 | 0 | 326 | 424 | 0 | `funzioni-centrali-aran` |
| terziario | 45 | 5 131 055 | 0 | 665 | 2969 | 3 | `commercio-confcommercio`, `sanita-privata-aiop-aris` |
| industria | 47 | 5 087 600 | 0 | 1264 | 4581 | 12 | `logistica-trasporto-confetra`, `metalmeccanico-federmeccanica` |
| lavoro-domestico | 3 | 1 800 000 | 0 | 23 | 119 | 0 | `lavoro-domestico-non-convivente` |
| artigianato | 8 | 1 244 505 | 0 | 126 | 819 | 1 | `metalmeccanico-artigianato` |
| agricoltura | 8 | 748 860 | 0 | 83 | 315 | 5 | `operai-agricoli-florovivaisti` |
| edilizia | 4 | 710 000 | 0 | 53 | 379 | 0 | `edilizia-ance` |
| credito | 3 | 348 000 | 0 | 20 | 508 | 0 | `bancari-abi` |
| spettacolo | 4 | 8 300 | 0 | 10 | 248 | 1 | none |
| enti-pubblici-economici | 1 | 4 000 | 0 | 9 | 61 | 0 | none |

## pubblica-amministrazione

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`afam-aran`](../contracts/afam-aran.md) | 1 200 000 | exploratory | 0 | 15 | 26 | party or official | none | none |
| [`enti-ricerca-aran`](../contracts/enti-ricerca-aran.md) | 1 200 000 | exploratory | 0 | 8 | 34 | party or official | none | none |
| [`istruzione-ricerca-aran`](../contracts/istruzione-ricerca-aran.md) | 1 200 000 | exploratory | 0 | 45 | 60 | party or official | none | none |
| [`universita-aran`](../contracts/universita-aran.md) | 1 200 000 | exploratory | 0 | 9 | 22 | party or official | none | none |
| [`universita-tecnologi-aran`](../contracts/universita-tecnologi-aran.md) | 1 200 000 | exploratory | 0 | 6 | 4 | party or official | none | none |
| [`sanita-aran`](../contracts/sanita-aran.md) | 580 000 | reviewed | 0 | 26 | 78 | party or official | maintainer | 2027-01-31 |
| [`funzioni-locali-aran`](../contracts/funzioni-locali-aran.md) | 400 000 | reviewed | 0 | 21 | 22 | party or official | maintainer | 2027-01-31 |
| [`funzioni-centrali-aran`](../contracts/funzioni-centrali-aran.md) (anchor) | 250 000 | reviewed | 0 | 5 | 52 | party or official | maintainer | 2027-12-31 |
| [`forze-polizia-ordinamento-civile`](../contracts/forze-polizia-ordinamento-civile.md) | 130 000 | exploratory | 0 | 130 | 73 | party or official | none | none |
| [`dirigenza-sanitaria-medico-veterinaria-aran`](../contracts/dirigenza-sanitaria-medico-veterinaria-aran.md) | 100 000 | exploratory | 0 | 7 | 40 | party or official | none | none |
| [`dirigenza-sanitaria-area-sanita-aran`](../contracts/dirigenza-sanitaria-area-sanita-aran.md) | 37 000 | exploratory | 0 | 10 | 5 | party or official | none | none |
| [`dirigenza-funzioni-centrali-aran`](../contracts/dirigenza-funzioni-centrali-aran.md) | 30 000 | exploratory | 0 | 16 | 6 | party or official | none | none |
| [`dirigenza-funzioni-locali-aran`](../contracts/dirigenza-funzioni-locali-aran.md) | 13 000 | exploratory | 0 | 11 | 2 | party or official | none | none |
| [`dirigenza-istruzione-ricerca-aran`](../contracts/dirigenza-istruzione-ricerca-aran.md) | 8 000 | exploratory | 0 | 17 | 0 | party or official | none | none |

## terziario

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`commercio-confcommercio`](../contracts/commercio-confcommercio.md) (anchor) | 800 000 | production | 0 | 13 | 105 | party or official | maintainer | 2027-03-31 |
| [`multiservizi-anip`](../contracts/multiservizi-anip.md) | 580 000 | exploratory | 0 | 16 | 143 | party or official | none | none |
| [`dmo-federdistribuzione`](../contracts/dmo-federdistribuzione.md) | 460 000 | production | 0 | 11 | 110 | party or official | maintainer | 2027-04-01 |
| [`cooperative-sociali`](../contracts/cooperative-sociali.md) | 380 000 | production | 0 | 59 | 80 | party or official | maintainer | 2027-01-31 |
| [`pubblici-esercizi-fipe-angem`](../contracts/pubblici-esercizi-fipe-angem.md) | 350 000 | production | 0 | 0 | 80 | party or official | maintainer | 2027-06-01 |
| [`pubblici-esercizi-fipe-angem-ristorazione-collettiva`](../contracts/pubblici-esercizi-fipe-angem-ristorazione-collettiva.md) | 350 000 | production | 0 | 5 | 72 | party or official | maintainer | 2027-06-01 |
| [`studi-professionali-confprofessioni`](../contracts/studi-professionali-confprofessioni.md) | 350 000 | production | 0 | 3 | 55 | party or official | maintainer | 2027-04-30 |
| [`terziario-confesercenti`](../contracts/terziario-confesercenti.md) | 230 000 | production | 0 | 7 | 129 | party or official | maintainer | 2027-03-31 |
| [`turismo-federalberghi`](../contracts/turismo-federalberghi.md) | 220 000 | production | 0 | 2 | 85 | party or official | maintainer | 2027-04-30 |
| [`turismo-federalberghi-alberghi-minori`](../contracts/turismo-federalberghi-alberghi-minori.md) | 220 000 | production | 0 | 2 | 75 | party or official | maintainer | 2027-04-30 |
| [`sanita-privata-aiop-aris`](../contracts/sanita-privata-aiop-aris.md) (anchor) | 150 000 | exploratory | 0 | 2 | 73 | party or official | maintainer | 2027-06-30 |
| [`uneba-uneba`](../contracts/uneba-uneba.md) | 130 000 | production | 0 | 1 | 71 | party or official | maintainer | 2027-02-28 |
| [`istituzioni-servizi-socio-assistenziali-anaste`](../contracts/istituzioni-servizi-socio-assistenziali-anaste.md) | 120 000 | production | 0 | 3 | 85 | party or official | maintainer | 2027-02-28 |
| [`vigilanza-privata-assiv`](../contracts/vigilanza-privata-assiv.md) | 85 000 | exploratory | 0 | 2 | 60 | party or official | none | none |
| [`distribuzione-cooperativa-ancc`](../contracts/distribuzione-cooperativa-ancc.md) | 63 000 | exploratory | 0 | 48 | 27 | aggregator | none | none |
| [`farmacie-private-h121`](../contracts/farmacie-private-h121.md) | 60 000 | exploratory | 0 | 39 | 18 | party or official | none | none |
| [`farmacie-rurali-sussidiate-h121`](../contracts/farmacie-rurali-sussidiate-h121.md) | 60 000 | exploratory | 0 | 39 | 18 | party or official | none | none |
| [`ortofrutticoli-agrumari`](../contracts/ortofrutticoli-agrumari.md) | 60 000 | exploratory | 0 | 0 | 66 | aggregator | none | none |
| [`scuole-private-agidae`](../contracts/scuole-private-agidae.md) | 50 000 | exploratory | 0 | 28 | 22 | party or official | none | none |
| [`vigilanza-privata-federdat-gpg`](../contracts/vigilanza-privata-federdat-gpg.md) | 45 000 | exploratory | 0 | 3 | 34 | party or official | none | none |
| [`autorimesse-ic35`](../contracts/autorimesse-ic35.md) | 41 000 | exploratory | 0 | 37 | 70 | party or official | none | none |
| [`industria-turistica-federturismo`](../contracts/industria-turistica-federturismo.md) | 40 000 | production | 0 | 5 | 71 | party or official | maintainer | 2027-04-30 |
| [`portieri-fabbricati-confedilizia`](../contracts/portieri-fabbricati-confedilizia.md) | 40 000 | production | 0 | 3 | 129 | party or official | maintainer | 2027-01-31 |
| [`vigilanza-privata-assiv-sf`](../contracts/vigilanza-privata-assiv-sf.md) | 40 000 | exploratory | 0 | 0 | 66 | party or official | none | none |
| [`impianti-sportivi-sport`](../contracts/impianti-sportivi-sport.md) | 35 533 | exploratory | 0 | 5 | 52 | party or official | none | none |
| [`scuole-materne-fism`](../contracts/scuole-materne-fism.md) | 30 000 | production | 0 | 1 | 106 | party or official | maintainer | 2027-01-31 |
| [`agenzie-viaggio-fiavet`](../contracts/agenzie-viaggio-fiavet.md) | 25 000 | exploratory | 0 | 9 | 64 | party or official | none | none |
| [`scuole-private-laiche-aninsei`](../contracts/scuole-private-laiche-aninsei.md) | 25 000 | exploratory | 0 | 67 | 45 | party or official | none | none |
| [`ced-assoced`](../contracts/ced-assoced.md) | 22 000 | exploratory | 0 | 4 | 66 | party or official | none | none |
| [`formazione-professionale`](../contracts/formazione-professionale.md) | 19 800 | exploratory | 0 | 33 | 7 | party or official | none | none |
| [`rsa-aiop`](../contracts/rsa-aiop.md) | 17 000 | exploratory | 0 | 4 | 95 | party or official | none | none |
| [`ooss-unsic-confsal`](../contracts/ooss-unsic-confsal.md) | 7 000 | exploratory | 0 | 13 | 24 | party or official | none | none |
| [`farmacie-municipalizzate-assofarm`](../contracts/farmacie-municipalizzate-assofarm.md) | 6 000 | exploratory | 0 | 13 | 86 | party or official | none | none |
| [`federcasa`](../contracts/federcasa.md) | 6 000 | exploratory | 0 | 36 | 6 | party or official | none | none |
| [`noleggio-autobus-conducente-anav`](../contracts/noleggio-autobus-conducente-anav.md) | 5 422 | exploratory | 0 | 34 | 50 | party or official | none | none |
| [`agenzie-marittime-i481`](../contracts/agenzie-marittime-i481.md) | 5 000 | exploratory | 0 | 32 | 13 | party or official | none | none |
| [`fiori-recisi-ancef`](../contracts/fiori-recisi-ancef.md) | 1 300 | exploratory | 0 | 6 | 42 | party or official | none | none |
| [`recapito-corrispondenza-fise`](../contracts/recapito-corrispondenza-fise.md) | 1 000 | exploratory | 0 | 12 | 44 | party or official | none | none |
| [`servizi-postali-appalto-fise`](../contracts/servizi-postali-appalto-fise.md) | 1 000 | exploratory | 0 | 26 | 37 | party or official | none | none |
| [`agenti-immobiliari-fiaip`](../contracts/agenti-immobiliari-fiaip.md) | none | exploratory | 0 | 2 | 45 | party or official | none | none |
| [`autoscuole-unasca`](../contracts/autoscuole-unasca.md) | none | production | 0 | 9 | 70 | party or official | maintainer | 2027-01-31 |
| [`aziende-termali-federterme`](../contracts/aziende-termali-federterme.md) | none | production | 0 | 0 | 106 | party or official | maintainer | 2027-01-31 |
| [`multiservizi-cooperative-confapi`](../contracts/multiservizi-cooperative-confapi.md) | none | production | 0 | 24 | 173 | party or official | maintainer | 2027-04-30 |
| [`turismo-confesercenti`](../contracts/turismo-confesercenti.md) | none | exploratory | 0 | 7 | 63 | aggregator | none | none |
| [`vigilanza-privata-federdat-sf`](../contracts/vigilanza-privata-federdat-sf.md) | none | exploratory | 0 | 0 | 31 | party or official | none | none |

## industria

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`metalmeccanico-federmeccanica`](../contracts/metalmeccanico-federmeccanica.md) (anchor) | 1 700 000 | production | 0 | 18 | 106 | party or official | maintainer | 2027-06-01 |
| [`logistica-trasporto-confetra`](../contracts/logistica-trasporto-confetra.md) (anchor) | 430 000 | production | 0 | 3 | 201 | party or official | maintainer | 2027-06-01 |
| [`logistica-trasporto-confetra-viaggiante`](../contracts/logistica-trasporto-confetra-viaggiante.md) | 430 000 | production | 0 | 29 | 183 | party or official | maintainer | 2027-06-01 |
| [`metalmeccanico-confapi`](../contracts/metalmeccanico-confapi.md) | 350 000 | production | 0 | 15 | 106 | party or official | maintainer | 2027-05-01 |
| [`chimica-farmaceutica-federchimica`](../contracts/chimica-farmaceutica-federchimica.md) | 210 000 | production | 0 | 3 | 429 | party or official | maintainer | 2027-04-30 |
| [`tessile-smi`](../contracts/tessile-smi.md) | 160 000 | exploratory | 0 | 3 | 59 | party or official | none | none |
| [`alimentari-federalimentare`](../contracts/alimentari-federalimentare.md) | 145 000 | reviewed | 0 | 10 | 290 | party or official | maintainer | 2027-04-30 |
| [`autoferrotranvieri-internavigatori`](../contracts/autoferrotranvieri-internavigatori.md) | 120 000 | exploratory | 0 | 138 | 115 | party or official | none | none |
| [`poste-italiane-k700`](../contracts/poste-italiane-k700.md) | 117 000 | exploratory | 0 | 50 | 21 | party or official | none | none |
| [`telecomunicazioni-asstel`](../contracts/telecomunicazioni-asstel.md) | 110 000 | exploratory | 0 | 40 | 29 | party or official | none | none |
| [`metalmeccanico-confimi-pmi`](../contracts/metalmeccanico-confimi-pmi.md) | 100 000 | exploratory | 0 | 22 | 49 | aggregator | none | none |
| [`gomma-plastica-federazione-gomma-plastica`](../contracts/gomma-plastica-federazione-gomma-plastica.md) | 90 000 | exploratory | 0 | 0 | 133 | party or official | none | none |
| [`legno-arredamento-federlegno`](../contracts/legno-arredamento-federlegno.md) | 90 000 | exploratory | 0 | 98 | 36 | aggregator | none | none |
| [`calzaturiero-assocalzaturifici`](../contracts/calzaturiero-assocalzaturifici.md) | 75 000 | exploratory | 0 | 2 | 53 | aggregator | none | none |
| [`trasporto-ferroviario-agens`](../contracts/trasporto-ferroviario-agens.md) | 75 000 | exploratory | 0 | 28 | 59 | aggregator | none | none |
| [`grafica-editoria-aieg`](../contracts/grafica-editoria-aieg.md) | 70 000 | exploratory | 0 | 113 | 11 | party or official | none | none |
| [`gas-acqua-utilitalia`](../contracts/gas-acqua-utilitalia.md) | 65 000 | exploratory | 0 | 15 | 60 | party or official | none | none |
| [`igiene-ambientale-utilitalia`](../contracts/igiene-ambientale-utilitalia.md) | 65 000 | exploratory | 0 | 41 | 140 | aggregator | none | none |
| [`elettrico-elettricita-futura`](../contracts/elettrico-elettricita-futura.md) | 60 000 | exploratory | 0 | 1 | 85 | aggregator | none | none |
| [`chimica-affini-pmi-unionchimica`](../contracts/chimica-affini-pmi-unionchimica.md) | 56 000 | production | 0 | 4 | 89 | aggregator | maintainer | 2027-05-01 |
| [`tessile-pmi-uniontessile`](../contracts/tessile-pmi-uniontessile.md) | 48 000 | exploratory | 0 | 0 | 62 | aggregator | none | none |
| [`trasporto-aereo-assaeroporti`](../contracts/trasporto-aereo-assaeroporti.md) | 40 000 | exploratory | 0 | 39 | 67 | party or official | none | none |
| [`energia-petrolio-confindustria`](../contracts/energia-petrolio-confindustria.md) | 38 000 | exploratory | 0 | 34 | 154 | party or official | none | none |
| [`alimentari-pmi-unionalimentari`](../contracts/alimentari-pmi-unionalimentari.md) | 35 000 | exploratory | 0 | 43 | 273 | party or official | none | none |
| [`carta-cartone-assocarta`](../contracts/carta-cartone-assocarta.md) | 35 000 | exploratory | 0 | 59 | 26 | aggregator | none | none |
| [`metalmeccanica-cooperative`](../contracts/metalmeccanica-cooperative.md) | 28 000 | exploratory | 0 | 6 | 67 | party or official | none | none |
| [`vetro-meccanizzato-assovetro`](../contracts/vetro-meccanizzato-assovetro.md) | 28 000 | exploratory | 0 | 1 | 411 | aggregator | none | none |
| [`cemento-calce-gesso-industria`](../contracts/cemento-calce-gesso-industria.md) | 25 000 | exploratory | 0 | 31 | 68 | party or official | none | none |
| [`ceramica-industria-confindustria`](../contracts/ceramica-industria-confindustria.md) | 23 000 | exploratory | 0 | 9 | 64 | party or official | none | none |
| [`ceramica-sanitaria-stoviglieria-confindustria`](../contracts/ceramica-sanitaria-stoviglieria-confindustria.md) | 23 000 | exploratory | 0 | 14 | 73 | party or official | none | none |
| [`concia-unic`](../contracts/concia-unic.md) | 22 600 | reviewed | 0 | 1 | 70 | party or official | maintainer | 2027-01-31 |
| [`informatica-pmi-unimatica`](../contracts/informatica-pmi-unimatica.md) | 20 000 | production | 0 | 1 | 87 | party or official | maintainer | 2027-05-01 |
| [`occhiali-occhialeria-industria`](../contracts/occhiali-occhialeria-industria.md) | 20 000 | exploratory | 0 | 7 | 97 | party or official | none | none |
| [`panificazione-assipan`](../contracts/panificazione-assipan.md) | 20 000 | exploratory | 0 | 16 | 39 | party or official | none | none |
| [`lapidei-industria`](../contracts/lapidei-industria.md) | 18 000 | exploratory | 0 | 25 | 65 | aggregator | none | none |
| [`orafi-argentieri-industria-federorafi`](../contracts/orafi-argentieri-industria-federorafi.md) | 18 000 | exploratory | 0 | 31 | 46 | party or official | none | none |
| [`laterizi-industria-f021`](../contracts/laterizi-industria-f021.md) | 17 000 | exploratory | 0 | 62 | 62 | party or official | none | none |
| [`lavanderie-industriali-assosistema`](../contracts/lavanderie-industriali-assosistema.md) | 17 000 | exploratory | 0 | 52 | 49 | party or official | none | none |
| [`pelli-cuoio-industria-assopellettieri`](../contracts/pelli-cuoio-industria-assopellettieri.md) | 17 000 | exploratory | 0 | 2 | 50 | party or official | none | none |
| [`alimentaristi-cooperative-e016`](../contracts/alimentaristi-cooperative-e016.md) | 15 000 | exploratory | 0 | 28 | 63 | aggregator | none | none |
| [`autostrade-trafori`](../contracts/autostrade-trafori.md) | 15 000 | exploratory | 0 | 93 | 66 | party or official | none | none |
| [`funivie-anef`](../contracts/funivie-anef.md) | 15 000 | exploratory | 0 | 12 | 43 | party or official | none | none |
| [`marittimi-industria-armatoriale`](../contracts/marittimi-industria-armatoriale.md) | 15 000 | exploratory | 0 | 11 | 42 | party or official | none | none |
| [`anas`](../contracts/anas.md) | 7 000 | exploratory | 0 | 18 | 41 | party or official | none | none |
| [`materiali-costruzione-lapidei-confapi`](../contracts/materiali-costruzione-lapidei-confapi.md) | 5 000 | exploratory | 0 | 9 | 101 | party or official | none | none |
| [`attivita-minerarie-assorisorse`](../contracts/attivita-minerarie-assorisorse.md) | 3 000 | exploratory | 0 | 2 | 93 | party or official | none | none |
| [`tabacco-apti`](../contracts/tabacco-apti.md) | 2 000 | exploratory | 0 | 25 | 48 | party or official | none | none |

## lavoro-domestico

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`lavoro-domestico-convivente`](../contracts/lavoro-domestico-convivente.md) | 900 000 | production | 0 | 16 | 47 | party or official | maintainer | 2027-01-31 |
| [`lavoro-domestico-non-convivente`](../contracts/lavoro-domestico-non-convivente.md) (anchor) | 900 000 | production | 0 | 2 | 48 | party or official | maintainer | 2027-01-31 |
| [`lavoro-domestico-convivente-orario-ridotto`](../contracts/lavoro-domestico-convivente-orario-ridotto.md) | none | production | 0 | 5 | 24 | party or official | maintainer | 2027-01-31 |

## artigianato

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`edilizia-artigianato-cna`](../contracts/edilizia-artigianato-cna.md) | 350 000 | production | 0 | 17 | 117 | party or official | maintainer | 2027-02-28 |
| [`metalmeccanico-artigianato`](../contracts/metalmeccanico-artigianato.md) (anchor) | 350 000 | production | 0 | 41 | 177 | party or official | maintainer | 2027-01-31 |
| [`tessile-moda-artigianato-confartigianato`](../contracts/tessile-moda-artigianato-confartigianato.md) | 120 000 | exploratory | 0 | 8 | 89 | aggregator | none | none |
| [`acconciatura-estetica-confartigianato`](../contracts/acconciatura-estetica-confartigianato.md) | 95 000 | production | 0 | 2 | 50 | party or official | maintainer | 2027-01-31 |
| [`legno-lapidei-artigianato-confartigianato`](../contracts/legno-lapidei-artigianato-confartigianato.md) | 95 000 | exploratory | 0 | 1 | 164 | party or official | none | none |
| [`panificazione-artigianato-confartigianato`](../contracts/panificazione-artigianato-confartigianato.md) | 90 000 | exploratory | 0 | 51 | 11 | party or official | maintainer | 2027-01-31 |
| [`pulizia-artigianato-confartigianato`](../contracts/pulizia-artigianato-confartigianato.md) | 84 505 | production | 0 | 0 | 141 | party or official | maintainer | 2027-02-01 |
| [`comunicazione-artigianato-confartigianato`](../contracts/comunicazione-artigianato-confartigianato.md) | 60 000 | production | 0 | 6 | 70 | party or official | maintainer | 2027-01-31 |

## agricoltura

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`operai-agricoli-florovivaisti`](../contracts/operai-agricoli-florovivaisti.md) (anchor) | 600 000 | production | 0 | 8 | 33 | aggregator | maintainer | 2027-01-31 |
| [`impiegati-tecnici-agricoli`](../contracts/impiegati-tecnici-agricoli.md) | 80 000 | production | 0 | 19 | 32 | aggregator | maintainer | 2027-02-28 |
| [`cooperative-consorzi-agricoli`](../contracts/cooperative-consorzi-agricoli.md) | 60 000 | exploratory | 0 | 5 | 52 | party or official | maintainer | 2027-02-01 |
| [`contoterzismo-caiagromec`](../contracts/contoterzismo-caiagromec.md) | 4 000 | exploratory | 0 | 22 | 34 | party or official | none | none |
| [`consorzi-agrari-assocap`](../contracts/consorzi-agrari-assocap.md) | 2 000 | exploratory | 0 | 18 | 48 | aggregator | none | none |
| [`organizzazioni-allevatori-aia`](../contracts/organizzazioni-allevatori-aia.md) | 2 000 | exploratory | 0 | 7 | 53 | aggregator | none | none |
| [`sistemazioni-idraulico-forestali-impiegati`](../contracts/sistemazioni-idraulico-forestali-impiegati.md) | 430 | exploratory | 0 | 2 | 33 | aggregator | none | none |
| [`sistemazioni-idraulico-forestali-operai`](../contracts/sistemazioni-idraulico-forestali-operai.md) | 430 | exploratory | 0 | 2 | 30 | party or official | none | none |

## edilizia

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`edilizia-ance`](../contracts/edilizia-ance.md) (anchor) | 550 000 | production | 0 | 10 | 60 | party or official | maintainer | 2027-02-28 |
| [`edilizia-cooperative-ancpl`](../contracts/edilizia-cooperative-ancpl.md) | 90 000 | production | 0 | 4 | 121 | party or official | maintainer | 2027-02-28 |
| [`edilizia-pmi-confapi-aniem`](../contracts/edilizia-pmi-confapi-aniem.md) | 70 000 | production | 0 | 17 | 95 | party or official | maintainer | 2027-02-28 |
| [`edilizia-ance-impiegati`](../contracts/edilizia-ance-impiegati.md) | none | production | 0 | 22 | 103 | party or official | maintainer | 2027-02-28 |

## credito

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`bancari-abi`](../contracts/bancari-abi.md) (anchor) | 270 000 | exploratory | 0 | 2 | 401 | party or official | maintainer | 2027-03-31 |
| [`assicurazioni-ania`](../contracts/assicurazioni-ania.md) | 45 000 | exploratory | 0 | 9 | 64 | party or official | none | none |
| [`bcc-credito-cooperativo`](../contracts/bcc-credito-cooperativo.md) | 33 000 | exploratory | 0 | 9 | 43 | party or official | maintainer | 2027-06-30 |

## spettacolo

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`esercizi-cinematografici-anec`](../contracts/esercizi-cinematografici-anec.md) | 6 000 | exploratory | 0 | 6 | 74 | party or official | none | none |
| [`cinema-audiovisivi-industria`](../contracts/cinema-audiovisivi-industria.md) | 2 300 | exploratory | 0 | 3 | 87 | aggregator | none | none |
| [`radiotelevisive-radiofonico`](../contracts/radiotelevisive-radiofonico.md) | none | exploratory | 0 | 0 | 35 | party or official | none | none |
| [`radiotelevisive-televisivo`](../contracts/radiotelevisive-televisivo.md) | none | exploratory | 0 | 1 | 52 | party or official | none | none |

## enti-pubblici-economici

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`consorzi-di-bonifica-snebi`](../contracts/consorzi-di-bonifica-snebi.md) | 4 000 | exploratory | 0 | 9 | 61 | party or official | none | none |
