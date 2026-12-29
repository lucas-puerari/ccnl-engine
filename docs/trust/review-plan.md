<!-- auto-generated; run: uv run python scripts/documentation/review_plan/generate.py -->

# Review plan

CCNLs are grouped by tax sector because they share INPS and tax rules. A first contract anchors each group's review. Before promoting rules drawn from the same source for another contract, review one more contract in that group in full. Groups and contracts are ranked by workers covered, then by weak rules. Worker counts are CNEL figures or estimates; repeated counts for sections of one agreement make group totals unsuitable as unique worker totals. An aggregator uses a table service instead of a contracting party or official source and should be re-sourced first.

Groups are ordered by the workers they cover, then by their weak (`assumed` or `missing`) rules; the CCNLs within a group follow the same order. *Aggregator* marks a CCNL whose main source is a table service rather than a contracting party or an official body: its rules are the first to re-source. Workers is the number the CNEL prints for the code of the CCNL, or an estimate where it prints none: the CCNLs of one comparto (such as the four Istruzione e Ricerca sections) repeat its figure, so a group total overstates the workers and serves only to rank the groups.

| Group | CCNLs | Workers | Weak | Derived | Verified | Aggregator | Anchor |
|---|---:|---:|---:|---:|---:|---:|---|
| terziario | 45 | 7 956 610 | 0 | 697 | 2981 | 3 | `commercio-confcommercio`, `sanita-privata-aiop-aris` |
| pubblica-amministrazione | 14 | 7 809 255 | 0 | 326 | 424 | 0 | `funzioni-centrali-aran` |
| industria | 47 | 5 358 485 | 0 | 1262 | 4744 | 12 | `logistica-trasporto-confetra`, `metalmeccanico-federmeccanica` |
| lavoro-domestico | 3 | 2 413 392 | 0 | 23 | 119 | 0 | `lavoro-domestico-non-convivente` |
| artigianato | 8 | 1 280 694 | 0 | 126 | 822 | 1 | `metalmeccanico-artigianato` |
| edilizia | 4 | 892 391 | 0 | 53 | 379 | 0 | `edilizia-ance` |
| agricoltura | 8 | 749 675 | 0 | 83 | 315 | 5 | `operai-agricoli-florovivaisti` |
| credito | 3 | 384 920 | 0 | 20 | 521 | 0 | `bancari-abi` |
| spettacolo | 4 | 40 347 | 0 | 10 | 248 | 1 | none |
| enti-pubblici-economici | 1 | 4 000 | 0 | 9 | 61 | 0 | none |

## terziario

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`commercio-confcommercio`](../contracts/commercio-confcommercio.md) (anchor) | 2 353 179 | ai_verified | 0 | 13 | 105 | party or official | maintainer | 2027-03-31 |
| [`pubblici-esercizi-fipe-angem`](../contracts/pubblici-esercizi-fipe-angem.md) | 592 364 | ai_verified | 0 | 0 | 80 | party or official | maintainer | 2027-06-01 |
| [`pubblici-esercizi-fipe-angem-ristorazione-collettiva`](../contracts/pubblici-esercizi-fipe-angem-ristorazione-collettiva.md) | 592 364 | ai_verified | 0 | 5 | 72 | party or official | maintainer | 2027-06-01 |
| [`agenzie-viaggio-fiavet`](../contracts/agenzie-viaggio-fiavet.md) | 562 729 | draft | 0 | 9 | 64 | party or official | none | none |
| [`turismo-federalberghi`](../contracts/turismo-federalberghi.md) | 562 729 | ai_verified | 0 | 2 | 85 | party or official | maintainer | 2027-04-30 |
| [`turismo-federalberghi-alberghi-minori`](../contracts/turismo-federalberghi-alberghi-minori.md) | 562 729 | ai_verified | 0 | 2 | 75 | party or official | maintainer | 2027-04-30 |
| [`cooperative-sociali`](../contracts/cooperative-sociali.md) | 370 134 | ai_verified | 0 | 59 | 80 | party or official | maintainer | 2027-01-31 |
| [`multiservizi-anip`](../contracts/multiservizi-anip.md) | 368 373 | draft | 0 | 16 | 143 | party or official | none | none |
| [`multiservizi-cooperative-confapi`](../contracts/multiservizi-cooperative-confapi.md) | 368 373 | ai_verified | 0 | 24 | 173 | party or official | maintainer | 2027-04-30 |
| [`studi-professionali-confprofessioni`](../contracts/studi-professionali-confprofessioni.md) | 317 554 | ai_verified | 0 | 35 | 60 | party or official | maintainer | 2027-04-30 |
| [`dmo-federdistribuzione`](../contracts/dmo-federdistribuzione.md) | 195 873 | ai_verified | 0 | 11 | 110 | party or official | maintainer | 2027-04-01 |
| [`sanita-privata-aiop-aris`](../contracts/sanita-privata-aiop-aris.md) (anchor) | 146 397 | draft | 0 | 2 | 73 | party or official | maintainer | 2027-06-30 |
| [`uneba-uneba`](../contracts/uneba-uneba.md) | 134 985 | ai_verified | 0 | 1 | 71 | party or official | maintainer | 2027-02-28 |
| [`farmacie-private-h121`](../contracts/farmacie-private-h121.md) | 75 221 | draft | 0 | 39 | 18 | party or official | none | none |
| [`farmacie-rurali-sussidiate-h121`](../contracts/farmacie-rurali-sussidiate-h121.md) | 75 221 | draft | 0 | 39 | 18 | party or official | none | none |
| [`distribuzione-cooperativa-ancc`](../contracts/distribuzione-cooperativa-ancc.md) | 72 740 | draft | 0 | 48 | 27 | aggregator | none | none |
| [`terziario-confesercenti`](../contracts/terziario-confesercenti.md) | 65 227 | ai_verified | 0 | 7 | 129 | party or official | maintainer | 2027-03-31 |
| [`scuole-private-laiche-aninsei`](../contracts/scuole-private-laiche-aninsei.md) | 63 999 | draft | 0 | 67 | 45 | party or official | none | none |
| [`vigilanza-privata-assiv`](../contracts/vigilanza-privata-assiv.md) | 55 327 | draft | 0 | 2 | 67 | party or official | none | none |
| [`vigilanza-privata-assiv-sf`](../contracts/vigilanza-privata-assiv-sf.md) | 55 327 | draft | 0 | 0 | 66 | party or official | none | none |
| [`turismo-confesercenti`](../contracts/turismo-confesercenti.md) | 52 092 | draft | 0 | 7 | 63 | aggregator | none | none |
| [`scuole-materne-fism`](../contracts/scuole-materne-fism.md) | 39 233 | ai_verified | 0 | 1 | 106 | party or official | maintainer | 2027-01-31 |
| [`portieri-fabbricati-confedilizia`](../contracts/portieri-fabbricati-confedilizia.md) | 38 063 | ai_verified | 0 | 3 | 129 | party or official | maintainer | 2027-01-31 |
| [`scuole-private-agidae`](../contracts/scuole-private-agidae.md) | 35 484 | draft | 0 | 28 | 22 | party or official | none | none |
| [`autorimesse-ic35`](../contracts/autorimesse-ic35.md) | 33 077 | draft | 0 | 37 | 70 | party or official | none | none |
| [`impianti-sportivi-sport`](../contracts/impianti-sportivi-sport.md) | 27 029 | draft | 0 | 5 | 52 | party or official | none | none |
| [`industria-turistica-federturismo`](../contracts/industria-turistica-federturismo.md) | 26 127 | ai_verified | 0 | 5 | 71 | party or official | maintainer | 2027-04-30 |
| [`ced-assoced`](../contracts/ced-assoced.md) | 19 712 | draft | 0 | 4 | 66 | party or official | none | none |
| [`formazione-professionale`](../contracts/formazione-professionale.md) | 18 203 | draft | 0 | 33 | 7 | party or official | none | none |
| [`rsa-aiop`](../contracts/rsa-aiop.md) | 11 594 | draft | 0 | 4 | 95 | party or official | none | none |
| [`istituzioni-servizi-socio-assistenziali-anaste`](../contracts/istituzioni-servizi-socio-assistenziali-anaste.md) | 10 962 | ai_verified | 0 | 3 | 85 | party or official | maintainer | 2027-02-28 |
| [`ortofrutticoli-agrumari`](../contracts/ortofrutticoli-agrumari.md) | 9 160 | draft | 0 | 0 | 66 | aggregator | none | none |
| [`autoscuole-unasca`](../contracts/autoscuole-unasca.md) | 8 548 | ai_verified | 0 | 9 | 70 | party or official | maintainer | 2027-01-31 |
| [`farmacie-municipalizzate-assofarm`](../contracts/farmacie-municipalizzate-assofarm.md) | 5 401 | draft | 0 | 13 | 86 | party or official | none | none |
| [`ooss-unsic-confsal`](../contracts/ooss-unsic-confsal.md) | 5 272 | draft | 0 | 13 | 24 | party or official | none | none |
| [`agenzie-marittime-i481`](../contracts/agenzie-marittime-i481.md) | 5 018 | draft | 0 | 32 | 13 | party or official | none | none |
| [`aziende-termali-federterme`](../contracts/aziende-termali-federterme.md) | 3 950 | ai_verified | 0 | 0 | 106 | party or official | maintainer | 2027-01-31 |
| [`agenti-immobiliari-fiaip`](../contracts/agenti-immobiliari-fiaip.md) | 3 795 | draft | 0 | 2 | 45 | party or official | none | none |
| [`servizi-postali-appalto-fise`](../contracts/servizi-postali-appalto-fise.md) | 3 759 | draft | 0 | 26 | 37 | party or official | none | none |
| [`recapito-corrispondenza-fise`](../contracts/recapito-corrispondenza-fise.md) | 3 105 | draft | 0 | 12 | 44 | party or official | none | none |
| [`noleggio-autobus-conducente-anav`](../contracts/noleggio-autobus-conducente-anav.md) | 2 987 | draft | 0 | 34 | 50 | party or official | none | none |
| [`fiori-recisi-ancef`](../contracts/fiori-recisi-ancef.md) | 1 341 | draft | 0 | 6 | 42 | party or official | none | none |
| [`federcasa`](../contracts/federcasa.md) | 661 | draft | 0 | 36 | 6 | party or official | none | none |
| [`vigilanza-privata-federdat-gpg`](../contracts/vigilanza-privata-federdat-gpg.md) | 596 | draft | 0 | 3 | 34 | party or official | none | none |
| [`vigilanza-privata-federdat-sf`](../contracts/vigilanza-privata-federdat-sf.md) | 596 | draft | 0 | 0 | 31 | party or official | none | none |

## pubblica-amministrazione

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`afam-aran`](../contracts/afam-aran.md) | 1 254 737 | draft | 0 | 15 | 26 | party or official | none | none |
| [`enti-ricerca-aran`](../contracts/enti-ricerca-aran.md) | 1 254 737 | draft | 0 | 8 | 34 | party or official | none | none |
| [`istruzione-ricerca-aran`](../contracts/istruzione-ricerca-aran.md) | 1 254 737 | draft | 0 | 45 | 60 | party or official | none | none |
| [`universita-aran`](../contracts/universita-aran.md) | 1 254 737 | draft | 0 | 9 | 22 | party or official | none | none |
| [`universita-tecnologi-aran`](../contracts/universita-tecnologi-aran.md) | 1 254 737 | draft | 0 | 6 | 4 | party or official | none | none |
| [`sanita-aran`](../contracts/sanita-aran.md) | 537 450 | draft | 0 | 26 | 78 | party or official | maintainer | 2027-01-31 |
| [`funzioni-locali-aran`](../contracts/funzioni-locali-aran.md) | 382 820 | draft | 0 | 21 | 22 | party or official | maintainer | 2027-01-31 |
| [`funzioni-centrali-aran`](../contracts/funzioni-centrali-aran.md) (anchor) | 192 966 | draft | 0 | 5 | 52 | party or official | maintainer | 2027-12-31 |
| [`forze-polizia-ordinamento-civile`](../contracts/forze-polizia-ordinamento-civile.md) | 133 775 | draft | 0 | 130 | 73 | party or official | none | none |
| [`dirigenza-sanitaria-area-sanita-aran`](../contracts/dirigenza-sanitaria-area-sanita-aran.md) | 133 021 | draft | 0 | 10 | 5 | party or official | none | none |
| [`dirigenza-sanitaria-medico-veterinaria-aran`](../contracts/dirigenza-sanitaria-medico-veterinaria-aran.md) | 133 021 | draft | 0 | 7 | 40 | party or official | none | none |
| [`dirigenza-funzioni-locali-aran`](../contracts/dirigenza-funzioni-locali-aran.md) | 8 222 | draft | 0 | 11 | 2 | party or official | none | none |
| [`dirigenza-istruzione-ricerca-aran`](../contracts/dirigenza-istruzione-ricerca-aran.md) | 8 126 | draft | 0 | 17 | 0 | party or official | none | none |
| [`dirigenza-funzioni-centrali-aran`](../contracts/dirigenza-funzioni-centrali-aran.md) | 6 169 | draft | 0 | 16 | 6 | party or official | none | none |

## industria

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`metalmeccanico-federmeccanica`](../contracts/metalmeccanico-federmeccanica.md) (anchor) | 1 584 560 | ai_verified | 0 | 18 | 106 | party or official | maintainer | 2027-06-01 |
| [`logistica-trasporto-confetra`](../contracts/logistica-trasporto-confetra.md) (anchor) | 531 762 | ai_verified | 0 | 3 | 201 | party or official | maintainer | 2027-06-01 |
| [`logistica-trasporto-confetra-viaggiante`](../contracts/logistica-trasporto-confetra-viaggiante.md) | 531 762 | ai_verified | 0 | 29 | 183 | party or official | maintainer | 2027-06-01 |
| [`metalmeccanico-confapi`](../contracts/metalmeccanico-confapi.md) | 383 068 | ai_verified | 0 | 15 | 106 | party or official | maintainer | 2027-05-01 |
| [`chimica-farmaceutica-federchimica`](../contracts/chimica-farmaceutica-federchimica.md) | 215 950 | ai_verified | 0 | 3 | 429 | party or official | maintainer | 2027-04-30 |
| [`alimentari-federalimentare`](../contracts/alimentari-federalimentare.md) | 210 296 | draft | 0 | 10 | 290 | party or official | maintainer | 2027-04-30 |
| [`gomma-plastica-federazione-gomma-plastica`](../contracts/gomma-plastica-federazione-gomma-plastica.md) | 161 320 | draft | 0 | 0 | 134 | party or official | none | none |
| [`tessile-smi`](../contracts/tessile-smi.md) | 157 917 | draft | 0 | 1 | 221 | party or official | none | none |
| [`telecomunicazioni-asstel`](../contracts/telecomunicazioni-asstel.md) | 132 714 | draft | 0 | 40 | 29 | party or official | none | none |
| [`igiene-ambientale-utilitalia`](../contracts/igiene-ambientale-utilitalia.md) | 123 298 | draft | 0 | 41 | 140 | aggregator | none | none |
| [`legno-arredamento-federlegno`](../contracts/legno-arredamento-federlegno.md) | 112 376 | draft | 0 | 98 | 36 | aggregator | none | none |
| [`autoferrotranvieri-internavigatori`](../contracts/autoferrotranvieri-internavigatori.md) | 111 699 | draft | 0 | 138 | 115 | party or official | none | none |
| [`poste-italiane-k700`](../contracts/poste-italiane-k700.md) | 109 180 | draft | 0 | 50 | 21 | party or official | none | none |
| [`trasporto-ferroviario-agens`](../contracts/trasporto-ferroviario-agens.md) | 71 518 | draft | 0 | 28 | 59 | aggregator | none | none |
| [`grafica-editoria-aieg`](../contracts/grafica-editoria-aieg.md) | 65 528 | draft | 0 | 113 | 11 | party or official | none | none |
| [`elettrico-elettricita-futura`](../contracts/elettrico-elettricita-futura.md) | 60 735 | draft | 0 | 1 | 85 | aggregator | none | none |
| [`carta-cartone-assocarta`](../contracts/carta-cartone-assocarta.md) | 56 049 | draft | 0 | 59 | 26 | aggregator | none | none |
| [`gas-acqua-utilitalia`](../contracts/gas-acqua-utilitalia.md) | 55 914 | draft | 0 | 15 | 60 | party or official | none | none |
| [`tessile-pmi-uniontessile`](../contracts/tessile-pmi-uniontessile.md) | 53 767 | draft | 0 | 0 | 62 | aggregator | none | none |
| [`chimica-affini-pmi-unionchimica`](../contracts/chimica-affini-pmi-unionchimica.md) | 50 006 | ai_verified | 0 | 4 | 89 | aggregator | maintainer | 2027-05-01 |
| [`trasporto-aereo-assaeroporti`](../contracts/trasporto-aereo-assaeroporti.md) | 46 026 | draft | 0 | 39 | 67 | party or official | none | none |
| [`panificazione-assipan`](../contracts/panificazione-assipan.md) | 43 149 | draft | 0 | 16 | 39 | party or official | none | none |
| [`calzaturiero-assocalzaturifici`](../contracts/calzaturiero-assocalzaturifici.md) | 42 620 | draft | 0 | 2 | 53 | aggregator | none | none |
| [`energia-petrolio-confindustria`](../contracts/energia-petrolio-confindustria.md) | 36 172 | draft | 0 | 34 | 154 | party or official | none | none |
| [`metalmeccanico-confimi-pmi`](../contracts/metalmeccanico-confimi-pmi.md) | 34 141 | draft | 0 | 22 | 49 | aggregator | none | none |
| [`alimentari-pmi-unionalimentari`](../contracts/alimentari-pmi-unionalimentari.md) | 31 744 | draft | 0 | 43 | 273 | party or official | none | none |
| [`pelli-cuoio-industria-assopellettieri`](../contracts/pelli-cuoio-industria-assopellettieri.md) | 29 482 | draft | 0 | 2 | 50 | party or official | none | none |
| [`vetro-meccanizzato-assovetro`](../contracts/vetro-meccanizzato-assovetro.md) | 28 035 | draft | 0 | 1 | 411 | aggregator | none | none |
| [`ceramica-industria-confindustria`](../contracts/ceramica-industria-confindustria.md) | 26 969 | draft | 0 | 9 | 64 | party or official | none | none |
| [`ceramica-sanitaria-stoviglieria-confindustria`](../contracts/ceramica-sanitaria-stoviglieria-confindustria.md) | 26 969 | draft | 0 | 14 | 73 | party or official | none | none |
| [`marittimi-industria-armatoriale`](../contracts/marittimi-industria-armatoriale.md) | 26 670 | draft | 0 | 11 | 42 | party or official | none | none |
| [`lapidei-industria`](../contracts/lapidei-industria.md) | 22 667 | draft | 0 | 25 | 65 | aggregator | none | none |
| [`informatica-pmi-unimatica`](../contracts/informatica-pmi-unimatica.md) | 21 147 | ai_verified | 0 | 1 | 87 | party or official | maintainer | 2027-05-01 |
| [`occhiali-occhialeria-industria`](../contracts/occhiali-occhialeria-industria.md) | 20 640 | draft | 0 | 7 | 97 | party or official | none | none |
| [`concia-unic`](../contracts/concia-unic.md) | 19 318 | draft | 0 | 1 | 70 | party or official | maintainer | 2027-01-31 |
| [`laterizi-industria-f021`](../contracts/laterizi-industria-f021.md) | 16 535 | draft | 0 | 62 | 62 | party or official | none | none |
| [`alimentaristi-cooperative-e016`](../contracts/alimentaristi-cooperative-e016.md) | 15 290 | draft | 0 | 28 | 63 | aggregator | none | none |
| [`orafi-argentieri-industria-federorafi`](../contracts/orafi-argentieri-industria-federorafi.md) | 14 074 | draft | 0 | 31 | 46 | party or official | none | none |
| [`autostrade-trafori`](../contracts/autostrade-trafori.md) | 13 687 | draft | 0 | 93 | 66 | party or official | none | none |
| [`lavanderie-industriali-assosistema`](../contracts/lavanderie-industriali-assosistema.md) | 13 251 | draft | 0 | 52 | 49 | party or official | none | none |
| [`metalmeccanica-cooperative`](../contracts/metalmeccanica-cooperative.md) | 13 145 | draft | 0 | 6 | 67 | party or official | none | none |
| [`materiali-costruzione-lapidei-confapi`](../contracts/materiali-costruzione-lapidei-confapi.md) | 12 342 | draft | 0 | 9 | 101 | party or official | none | none |
| [`cemento-calce-gesso-industria`](../contracts/cemento-calce-gesso-industria.md) | 9 963 | draft | 0 | 31 | 68 | party or official | none | none |
| [`anas`](../contracts/anas.md) | 6 753 | draft | 0 | 18 | 41 | party or official | none | none |
| [`funivie-anef`](../contracts/funivie-anef.md) | 6 364 | draft | 0 | 12 | 43 | party or official | none | none |
| [`attivita-minerarie-assorisorse`](../contracts/attivita-minerarie-assorisorse.md) | 1 670 | draft | 0 | 2 | 93 | party or official | none | none |
| [`tabacco-apti`](../contracts/tabacco-apti.md) | 243 | draft | 0 | 25 | 48 | party or official | none | none |

## lavoro-domestico

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`lavoro-domestico-convivente`](../contracts/lavoro-domestico-convivente.md) | 804 464 | ai_verified | 0 | 16 | 47 | party or official | maintainer | 2027-01-31 |
| [`lavoro-domestico-convivente-orario-ridotto`](../contracts/lavoro-domestico-convivente-orario-ridotto.md) | 804 464 | ai_verified | 0 | 5 | 24 | party or official | maintainer | 2027-01-31 |
| [`lavoro-domestico-non-convivente`](../contracts/lavoro-domestico-non-convivente.md) (anchor) | 804 464 | ai_verified | 0 | 2 | 48 | party or official | maintainer | 2027-01-31 |

## artigianato

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`metalmeccanico-artigianato`](../contracts/metalmeccanico-artigianato.md) (anchor) | 513 858 | ai_verified | 0 | 41 | 177 | party or official | maintainer | 2027-01-31 |
| [`edilizia-artigianato-cna`](../contracts/edilizia-artigianato-cna.md) | 178 173 | ai_verified | 0 | 17 | 117 | party or official | maintainer | 2027-02-28 |
| [`tessile-moda-artigianato-confartigianato`](../contracts/tessile-moda-artigianato-confartigianato.md) | 143 396 | draft | 0 | 8 | 89 | aggregator | none | none |
| [`acconciatura-estetica-confartigianato`](../contracts/acconciatura-estetica-confartigianato.md) | 129 883 | ai_verified | 0 | 2 | 50 | party or official | maintainer | 2027-01-31 |
| [`panificazione-artigianato-confartigianato`](../contracts/panificazione-artigianato-confartigianato.md) | 116 360 | draft | 0 | 51 | 11 | party or official | maintainer | 2027-01-31 |
| [`pulizia-artigianato-confartigianato`](../contracts/pulizia-artigianato-confartigianato.md) | 94 732 | ai_verified | 0 | 0 | 141 | party or official | maintainer | 2027-02-01 |
| [`legno-lapidei-artigianato-confartigianato`](../contracts/legno-lapidei-artigianato-confartigianato.md) | 75 633 | draft | 0 | 1 | 167 | party or official | none | none |
| [`comunicazione-artigianato-confartigianato`](../contracts/comunicazione-artigianato-confartigianato.md) | 28 659 | ai_verified | 0 | 6 | 70 | party or official | maintainer | 2027-01-31 |

## edilizia

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`edilizia-ance`](../contracts/edilizia-ance.md) (anchor) | 366 342 | ai_verified | 0 | 10 | 60 | party or official | maintainer | 2027-02-28 |
| [`edilizia-ance-impiegati`](../contracts/edilizia-ance-impiegati.md) | 366 342 | ai_verified | 0 | 22 | 103 | party or official | maintainer | 2027-02-28 |
| [`edilizia-cooperative-ancpl`](../contracts/edilizia-cooperative-ancpl.md) | 90 000 | ai_verified | 0 | 4 | 121 | party or official | maintainer | 2027-02-28 |
| [`edilizia-pmi-confapi-aniem`](../contracts/edilizia-pmi-confapi-aniem.md) | 69 707 | ai_verified | 0 | 17 | 95 | party or official | maintainer | 2027-02-28 |

## agricoltura

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`operai-agricoli-florovivaisti`](../contracts/operai-agricoli-florovivaisti.md) (anchor) | 600 000 | ai_verified | 0 | 8 | 33 | aggregator | maintainer | 2027-01-31 |
| [`impiegati-tecnici-agricoli`](../contracts/impiegati-tecnici-agricoli.md) | 80 000 | ai_verified | 0 | 19 | 32 | aggregator | maintainer | 2027-02-28 |
| [`cooperative-consorzi-agricoli`](../contracts/cooperative-consorzi-agricoli.md) | 60 000 | draft | 0 | 5 | 52 | party or official | maintainer | 2027-02-01 |
| [`contoterzismo-caiagromec`](../contracts/contoterzismo-caiagromec.md) | 4 000 | draft | 0 | 22 | 34 | party or official | none | none |
| [`consorzi-agrari-assocap`](../contracts/consorzi-agrari-assocap.md) | 2 133 | draft | 0 | 18 | 48 | aggregator | none | none |
| [`organizzazioni-allevatori-aia`](../contracts/organizzazioni-allevatori-aia.md) | 1 822 | draft | 0 | 7 | 53 | aggregator | none | none |
| [`sistemazioni-idraulico-forestali-impiegati`](../contracts/sistemazioni-idraulico-forestali-impiegati.md) | 860 | draft | 0 | 2 | 33 | aggregator | none | none |
| [`sistemazioni-idraulico-forestali-operai`](../contracts/sistemazioni-idraulico-forestali-operai.md) | 860 | draft | 0 | 2 | 30 | party or official | none | none |

## credito

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`bancari-abi`](../contracts/bancari-abi.md) (anchor) | 291 295 | draft | 0 | 2 | 414 | party or official | maintainer | 2027-03-31 |
| [`assicurazioni-ania`](../contracts/assicurazioni-ania.md) | 57 281 | draft | 0 | 9 | 64 | party or official | none | none |
| [`bcc-credito-cooperativo`](../contracts/bcc-credito-cooperativo.md) | 36 344 | draft | 0 | 9 | 43 | party or official | maintainer | 2027-06-30 |

## spettacolo

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`radiotelevisive-radiofonico`](../contracts/radiotelevisive-radiofonico.md) | 12 941 | draft | 0 | 0 | 35 | party or official | none | none |
| [`radiotelevisive-televisivo`](../contracts/radiotelevisive-televisivo.md) | 12 941 | draft | 0 | 1 | 52 | party or official | none | none |
| [`cinema-audiovisivi-industria`](../contracts/cinema-audiovisivi-industria.md) | 8 038 | draft | 0 | 3 | 87 | aggregator | none | none |
| [`esercizi-cinematografici-anec`](../contracts/esercizi-cinematografici-anec.md) | 6 427 | draft | 0 | 6 | 74 | party or official | none | none |

## enti-pubblici-economici

| CCNL | Workers | Readiness | Weak | Derived | Verified | Source | Owner | Next review |
|---|---:|---|---:|---:|---:|---|---|---|
| [`consorzi-di-bonifica-snebi`](../contracts/consorzi-di-bonifica-snebi.md) | 4 000 | draft | 0 | 9 | 61 | party or official | none | none |
