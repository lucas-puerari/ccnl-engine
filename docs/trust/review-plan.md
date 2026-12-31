<!-- auto-generated; run: uv run python scripts/documentation/review_plan/generate.py -->

# Piano dei controlli { #review-plan }

I CCNL sono divisi per settore fiscale perché condividono le regole INPS e fiscali. Un primo contratto fa da riferimento al controllo del gruppo. Prima di promuovere le regole tratte dalla stessa fonte per un altro contratto, occorre controllare per intero un altro contratto del gruppo. Gruppi e contratti seguono il numero di lavoratori coperti, poi le regole deboli. I numeri dei lavoratori vengono dal CNEL o da stime. Se le sezioni di un accordo ripetono lo stesso numero, il totale del gruppo non indica lavoratori distinti. Un aggregatore usa un servizio di tabelle invece di una parte firmataria o una fonte ufficiale. Le sue regole vanno ricondotte per prime alla fonte.

I gruppi sono ordinati per lavoratori coperti, poi per regole deboli (`assumed` o `missing`). Anche i CCNL di ogni gruppo seguono questo ordine. *Aggregatore* indica un servizio di tabelle come fonte principale, non una parte firmataria o un ente ufficiale. Le sue regole vanno ricondotte per prime alla fonte. Il numero dei lavoratori è quello pubblicato dal CNEL per il codice del CCNL o, se manca, una stima. I CCNL di uno stesso comparto, come le quattro sezioni di Istruzione e Ricerca, ripetono lo stesso numero. Il totale del gruppo serve solo per ordinare i gruppi.

| Gruppo | CCNL | Lavoratori | Regole deboli | Derivate | Verificate | Aggregatore | Riferimento |
|---|---:|---:|---:|---:|---:|---:|---|
| terziario | 45 | 7 956 610 | 0 | 744 | 2996 | 3 | `commercio-confcommercio`, `sanita-privata-aiop-aris` |
| pubblica-amministrazione | 14 | 7 809 255 | 0 | 493 | 423 | 0 | `funzioni-centrali-aran` |
| industria | 47 | 5 358 485 | 0 | 1280 | 4852 | 12 | `logistica-trasporto-confetra`, `metalmeccanico-federmeccanica` |
| lavoro-domestico | 3 | 2 413 392 | 0 | 23 | 119 | 0 | `lavoro-domestico-non-convivente` |
| artigianato | 8 | 1 280 694 | 0 | 126 | 822 | 1 | `metalmeccanico-artigianato` |
| edilizia | 4 | 892 391 | 0 | 53 | 379 | 0 | `edilizia-ance` |
| agricoltura | 8 | 749 675 | 0 | 83 | 315 | 5 | `operai-agricoli-florovivaisti` |
| credito | 3 | 384 920 | 0 | 38 | 542 | 0 | `bancari-abi` |
| spettacolo | 4 | 40 347 | 0 | 10 | 248 | 1 | nessuno |
| enti-pubblici-economici | 1 | 4 000 | 0 | 9 | 61 | 0 | nessuno |

## terziario

| CCNL | Lavoratori | Stato della verifica | Regole deboli | Derivate | Verificate | Fonte | Responsabile | Prossimo controllo |
|---|---:|---|---:|---:|---:|---|---|---|
| [`commercio-confcommercio`](../contracts/commercio-confcommercio.md) (riferimento) | 2 353 179 | ai_verified | 0 | 13 | 105 | parte firmataria o fonte ufficiale | maintainer | 2027-03-31 |
| [`pubblici-esercizi-fipe-angem`](../contracts/pubblici-esercizi-fipe-angem.md) | 592 364 | ai_verified | 0 | 0 | 80 | parte firmataria o fonte ufficiale | maintainer | 2027-06-01 |
| [`pubblici-esercizi-fipe-angem-ristorazione-collettiva`](../contracts/pubblici-esercizi-fipe-angem-ristorazione-collettiva.md) | 592 364 | ai_verified | 0 | 5 | 72 | parte firmataria o fonte ufficiale | maintainer | 2027-06-01 |
| [`agenzie-viaggio-fiavet`](../contracts/agenzie-viaggio-fiavet.md) | 562 729 | draft | 0 | 21 | 72 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`turismo-federalberghi`](../contracts/turismo-federalberghi.md) | 562 729 | ai_verified | 0 | 2 | 85 | parte firmataria o fonte ufficiale | maintainer | 2027-04-30 |
| [`turismo-federalberghi-alberghi-minori`](../contracts/turismo-federalberghi-alberghi-minori.md) | 562 729 | ai_verified | 0 | 2 | 75 | parte firmataria o fonte ufficiale | maintainer | 2027-04-30 |
| [`cooperative-sociali`](../contracts/cooperative-sociali.md) | 370 134 | ai_verified | 0 | 59 | 80 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |
| [`multiservizi-anip`](../contracts/multiservizi-anip.md) | 368 373 | draft | 0 | 16 | 143 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`multiservizi-cooperative-confapi`](../contracts/multiservizi-cooperative-confapi.md) | 368 373 | ai_verified | 0 | 24 | 173 | parte firmataria o fonte ufficiale | maintainer | 2027-04-30 |
| [`studi-professionali-confprofessioni`](../contracts/studi-professionali-confprofessioni.md) | 317 554 | ai_verified | 0 | 35 | 60 | parte firmataria o fonte ufficiale | maintainer | 2027-04-30 |
| [`dmo-federdistribuzione`](../contracts/dmo-federdistribuzione.md) | 195 873 | ai_verified | 0 | 11 | 110 | parte firmataria o fonte ufficiale | maintainer | 2027-04-01 |
| [`sanita-privata-aiop-aris`](../contracts/sanita-privata-aiop-aris.md) (riferimento) | 146 397 | draft | 0 | 44 | 73 | parte firmataria o fonte ufficiale | maintainer | 2027-06-30 |
| [`uneba-uneba`](../contracts/uneba-uneba.md) | 134 985 | ai_verified | 0 | 1 | 71 | parte firmataria o fonte ufficiale | maintainer | 2027-02-28 |
| [`farmacie-private-h121`](../contracts/farmacie-private-h121.md) | 75 221 | draft | 0 | 38 | 19 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`farmacie-rurali-sussidiate-h121`](../contracts/farmacie-rurali-sussidiate-h121.md) | 75 221 | draft | 0 | 38 | 19 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`distribuzione-cooperativa-ancc`](../contracts/distribuzione-cooperativa-ancc.md) | 72 740 | draft | 0 | 47 | 28 | aggregatore | nessuno | nessuno |
| [`terziario-confesercenti`](../contracts/terziario-confesercenti.md) | 65 227 | ai_verified | 0 | 7 | 129 | parte firmataria o fonte ufficiale | maintainer | 2027-03-31 |
| [`scuole-private-laiche-aninsei`](../contracts/scuole-private-laiche-aninsei.md) | 63 999 | draft | 0 | 66 | 46 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`vigilanza-privata-assiv`](../contracts/vigilanza-privata-assiv.md) | 55 327 | ai_verified | 0 | 2 | 67 | parte firmataria o fonte ufficiale | maintainer | 2027-02-28 |
| [`vigilanza-privata-assiv-sf`](../contracts/vigilanza-privata-assiv-sf.md) | 55 327 | draft | 0 | 0 | 66 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`turismo-confesercenti`](../contracts/turismo-confesercenti.md) | 52 092 | draft | 0 | 7 | 63 | aggregatore | nessuno | nessuno |
| [`scuole-materne-fism`](../contracts/scuole-materne-fism.md) | 39 233 | ai_verified | 0 | 1 | 106 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |
| [`portieri-fabbricati-confedilizia`](../contracts/portieri-fabbricati-confedilizia.md) | 38 063 | ai_verified | 0 | 3 | 129 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |
| [`scuole-private-agidae`](../contracts/scuole-private-agidae.md) | 35 484 | draft | 0 | 27 | 23 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`autorimesse-ic35`](../contracts/autorimesse-ic35.md) | 33 077 | draft | 0 | 36 | 71 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`impianti-sportivi-sport`](../contracts/impianti-sportivi-sport.md) | 27 029 | draft | 0 | 5 | 52 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`industria-turistica-federturismo`](../contracts/industria-turistica-federturismo.md) | 26 127 | ai_verified | 0 | 5 | 71 | parte firmataria o fonte ufficiale | maintainer | 2027-04-30 |
| [`ced-assoced`](../contracts/ced-assoced.md) | 19 712 | draft | 0 | 4 | 66 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`formazione-professionale`](../contracts/formazione-professionale.md) | 18 203 | draft | 0 | 32 | 8 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`rsa-aiop`](../contracts/rsa-aiop.md) | 11 594 | draft | 0 | 4 | 95 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`istituzioni-servizi-socio-assistenziali-anaste`](../contracts/istituzioni-servizi-socio-assistenziali-anaste.md) | 10 962 | ai_verified | 0 | 3 | 85 | parte firmataria o fonte ufficiale | maintainer | 2027-02-28 |
| [`ortofrutticoli-agrumari`](../contracts/ortofrutticoli-agrumari.md) | 9 160 | draft | 0 | 0 | 66 | aggregatore | nessuno | nessuno |
| [`autoscuole-unasca`](../contracts/autoscuole-unasca.md) | 8 548 | ai_verified | 0 | 9 | 70 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |
| [`farmacie-municipalizzate-assofarm`](../contracts/farmacie-municipalizzate-assofarm.md) | 5 401 | draft | 0 | 13 | 86 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`ooss-unsic-confsal`](../contracts/ooss-unsic-confsal.md) | 5 272 | draft | 0 | 13 | 24 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`agenzie-marittime-i481`](../contracts/agenzie-marittime-i481.md) | 5 018 | draft | 0 | 32 | 13 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`aziende-termali-federterme`](../contracts/aziende-termali-federterme.md) | 3 950 | ai_verified | 0 | 0 | 106 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |
| [`agenti-immobiliari-fiaip`](../contracts/agenti-immobiliari-fiaip.md) | 3 795 | draft | 0 | 2 | 45 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`servizi-postali-appalto-fise`](../contracts/servizi-postali-appalto-fise.md) | 3 759 | draft | 0 | 26 | 37 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`recapito-corrispondenza-fise`](../contracts/recapito-corrispondenza-fise.md) | 3 105 | draft | 0 | 12 | 44 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`noleggio-autobus-conducente-anav`](../contracts/noleggio-autobus-conducente-anav.md) | 2 987 | draft | 0 | 34 | 50 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`fiori-recisi-ancef`](../contracts/fiori-recisi-ancef.md) | 1 341 | draft | 0 | 6 | 42 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`federcasa`](../contracts/federcasa.md) | 661 | draft | 0 | 36 | 6 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`vigilanza-privata-federdat-gpg`](../contracts/vigilanza-privata-federdat-gpg.md) | 596 | draft | 0 | 3 | 34 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`vigilanza-privata-federdat-sf`](../contracts/vigilanza-privata-federdat-sf.md) | 596 | draft | 0 | 0 | 31 | parte firmataria o fonte ufficiale | nessuno | nessuno |

## pubblica-amministrazione

| CCNL | Lavoratori | Stato della verifica | Regole deboli | Derivate | Verificate | Fonte | Responsabile | Prossimo controllo |
|---|---:|---|---:|---:|---:|---|---|---|
| [`afam-aran`](../contracts/afam-aran.md) | 1 254 737 | draft | 0 | 19 | 26 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`enti-ricerca-aran`](../contracts/enti-ricerca-aran.md) | 1 254 737 | draft | 0 | 26 | 34 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`istruzione-ricerca-aran`](../contracts/istruzione-ricerca-aran.md) | 1 254 737 | draft | 0 | 62 | 60 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`universita-aran`](../contracts/universita-aran.md) | 1 254 737 | draft | 0 | 23 | 22 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`universita-tecnologi-aran`](../contracts/universita-tecnologi-aran.md) | 1 254 737 | draft | 0 | 9 | 4 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`sanita-aran`](../contracts/sanita-aran.md) | 537 450 | draft | 0 | 56 | 77 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |
| [`funzioni-locali-aran`](../contracts/funzioni-locali-aran.md) | 382 820 | draft | 0 | 23 | 22 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |
| [`funzioni-centrali-aran`](../contracts/funzioni-centrali-aran.md) (riferimento) | 192 966 | draft | 0 | 12 | 52 | parte firmataria o fonte ufficiale | maintainer | 2027-12-31 |
| [`forze-polizia-ordinamento-civile`](../contracts/forze-polizia-ordinamento-civile.md) | 133 775 | draft | 0 | 130 | 73 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`dirigenza-sanitaria-area-sanita-aran`](../contracts/dirigenza-sanitaria-area-sanita-aran.md) | 133 021 | draft | 0 | 52 | 5 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`dirigenza-sanitaria-medico-veterinaria-aran`](../contracts/dirigenza-sanitaria-medico-veterinaria-aran.md) | 133 021 | draft | 0 | 37 | 40 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`dirigenza-funzioni-locali-aran`](../contracts/dirigenza-funzioni-locali-aran.md) | 8 222 | draft | 0 | 11 | 2 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`dirigenza-istruzione-ricerca-aran`](../contracts/dirigenza-istruzione-ricerca-aran.md) | 8 126 | draft | 0 | 17 | 0 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`dirigenza-funzioni-centrali-aran`](../contracts/dirigenza-funzioni-centrali-aran.md) | 6 169 | draft | 0 | 16 | 6 | parte firmataria o fonte ufficiale | nessuno | nessuno |

## industria

| CCNL | Lavoratori | Stato della verifica | Regole deboli | Derivate | Verificate | Fonte | Responsabile | Prossimo controllo |
|---|---:|---|---:|---:|---:|---|---|---|
| [`metalmeccanico-federmeccanica`](../contracts/metalmeccanico-federmeccanica.md) (riferimento) | 1 584 560 | ai_verified | 0 | 18 | 106 | parte firmataria o fonte ufficiale | maintainer | 2027-06-01 |
| [`logistica-trasporto-confetra`](../contracts/logistica-trasporto-confetra.md) (riferimento) | 531 762 | ai_verified | 0 | 3 | 201 | parte firmataria o fonte ufficiale | maintainer | 2027-06-01 |
| [`logistica-trasporto-confetra-viaggiante`](../contracts/logistica-trasporto-confetra-viaggiante.md) | 531 762 | ai_verified | 0 | 29 | 183 | parte firmataria o fonte ufficiale | maintainer | 2027-06-01 |
| [`metalmeccanico-confapi`](../contracts/metalmeccanico-confapi.md) | 383 068 | ai_verified | 0 | 15 | 106 | parte firmataria o fonte ufficiale | maintainer | 2027-05-01 |
| [`chimica-farmaceutica-federchimica`](../contracts/chimica-farmaceutica-federchimica.md) | 215 950 | ai_verified | 0 | 3 | 429 | parte firmataria o fonte ufficiale | maintainer | 2027-04-30 |
| [`alimentari-federalimentare`](../contracts/alimentari-federalimentare.md) | 210 296 | draft | 0 | 11 | 290 | parte firmataria o fonte ufficiale | maintainer | 2027-04-30 |
| [`gomma-plastica-federazione-gomma-plastica`](../contracts/gomma-plastica-federazione-gomma-plastica.md) | 161 320 | ai_verified | 0 | 0 | 137 | parte firmataria o fonte ufficiale | maintainer | 2027-02-28 |
| [`tessile-smi`](../contracts/tessile-smi.md) | 157 917 | ai_verified | 0 | 1 | 297 | parte firmataria o fonte ufficiale | maintainer | 2027-02-28 |
| [`telecomunicazioni-asstel`](../contracts/telecomunicazioni-asstel.md) | 132 714 | draft | 0 | 40 | 29 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`igiene-ambientale-utilitalia`](../contracts/igiene-ambientale-utilitalia.md) | 123 298 | draft | 0 | 57 | 124 | aggregatore | nessuno | nessuno |
| [`legno-arredamento-federlegno`](../contracts/legno-arredamento-federlegno.md) | 112 376 | draft | 0 | 99 | 36 | aggregatore | nessuno | nessuno |
| [`autoferrotranvieri-internavigatori`](../contracts/autoferrotranvieri-internavigatori.md) | 111 699 | draft | 0 | 138 | 115 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`poste-italiane-k700`](../contracts/poste-italiane-k700.md) | 109 180 | draft | 0 | 50 | 21 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`trasporto-ferroviario-agens`](../contracts/trasporto-ferroviario-agens.md) | 71 518 | draft | 0 | 28 | 59 | aggregatore | nessuno | nessuno |
| [`grafica-editoria-aieg`](../contracts/grafica-editoria-aieg.md) | 65 528 | draft | 0 | 113 | 11 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`elettrico-elettricita-futura`](../contracts/elettrico-elettricita-futura.md) | 60 735 | draft | 0 | 1 | 123 | aggregatore | nessuno | nessuno |
| [`carta-cartone-assocarta`](../contracts/carta-cartone-assocarta.md) | 56 049 | draft | 0 | 59 | 26 | aggregatore | nessuno | nessuno |
| [`gas-acqua-utilitalia`](../contracts/gas-acqua-utilitalia.md) | 55 914 | draft | 0 | 15 | 60 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`tessile-pmi-uniontessile`](../contracts/tessile-pmi-uniontessile.md) | 53 767 | draft | 0 | 1 | 62 | aggregatore | nessuno | nessuno |
| [`chimica-affini-pmi-unionchimica`](../contracts/chimica-affini-pmi-unionchimica.md) | 50 006 | ai_verified | 0 | 4 | 89 | aggregatore | maintainer | 2027-05-01 |
| [`trasporto-aereo-assaeroporti`](../contracts/trasporto-aereo-assaeroporti.md) | 46 026 | draft | 0 | 39 | 67 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`panificazione-assipan`](../contracts/panificazione-assipan.md) | 43 149 | draft | 0 | 16 | 39 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`calzaturiero-assocalzaturifici`](../contracts/calzaturiero-assocalzaturifici.md) | 42 620 | draft | 0 | 2 | 53 | aggregatore | nessuno | nessuno |
| [`energia-petrolio-confindustria`](../contracts/energia-petrolio-confindustria.md) | 36 172 | draft | 0 | 34 | 157 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`metalmeccanico-confimi-pmi`](../contracts/metalmeccanico-confimi-pmi.md) | 34 141 | draft | 0 | 22 | 49 | aggregatore | nessuno | nessuno |
| [`alimentari-pmi-unionalimentari`](../contracts/alimentari-pmi-unionalimentari.md) | 31 744 | draft | 0 | 42 | 274 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`pelli-cuoio-industria-assopellettieri`](../contracts/pelli-cuoio-industria-assopellettieri.md) | 29 482 | draft | 0 | 3 | 50 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`vetro-meccanizzato-assovetro`](../contracts/vetro-meccanizzato-assovetro.md) | 28 035 | draft | 0 | 1 | 411 | aggregatore | nessuno | nessuno |
| [`ceramica-industria-confindustria`](../contracts/ceramica-industria-confindustria.md) | 26 969 | draft | 0 | 8 | 65 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`ceramica-sanitaria-stoviglieria-confindustria`](../contracts/ceramica-sanitaria-stoviglieria-confindustria.md) | 26 969 | draft | 0 | 14 | 74 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`marittimi-industria-armatoriale`](../contracts/marittimi-industria-armatoriale.md) | 26 670 | draft | 0 | 11 | 42 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`lapidei-industria`](../contracts/lapidei-industria.md) | 22 667 | draft | 0 | 25 | 65 | aggregatore | nessuno | nessuno |
| [`informatica-pmi-unimatica`](../contracts/informatica-pmi-unimatica.md) | 21 147 | ai_verified | 0 | 1 | 87 | parte firmataria o fonte ufficiale | maintainer | 2027-05-01 |
| [`occhiali-occhialeria-industria`](../contracts/occhiali-occhialeria-industria.md) | 20 640 | draft | 0 | 7 | 97 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`concia-unic`](../contracts/concia-unic.md) | 19 318 | draft | 0 | 1 | 70 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |
| [`laterizi-industria-f021`](../contracts/laterizi-industria-f021.md) | 16 535 | draft | 0 | 62 | 62 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`alimentaristi-cooperative-e016`](../contracts/alimentaristi-cooperative-e016.md) | 15 290 | draft | 0 | 28 | 63 | aggregatore | nessuno | nessuno |
| [`orafi-argentieri-industria-federorafi`](../contracts/orafi-argentieri-industria-federorafi.md) | 14 074 | draft | 0 | 32 | 46 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`autostrade-trafori`](../contracts/autostrade-trafori.md) | 13 687 | draft | 0 | 93 | 66 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`lavanderie-industriali-assosistema`](../contracts/lavanderie-industriali-assosistema.md) | 13 251 | draft | 0 | 52 | 49 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`metalmeccanica-cooperative`](../contracts/metalmeccanica-cooperative.md) | 13 145 | draft | 0 | 6 | 67 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`materiali-costruzione-lapidei-confapi`](../contracts/materiali-costruzione-lapidei-confapi.md) | 12 342 | draft | 0 | 9 | 101 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`cemento-calce-gesso-industria`](../contracts/cemento-calce-gesso-industria.md) | 9 963 | draft | 0 | 31 | 68 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`anas`](../contracts/anas.md) | 6 753 | draft | 0 | 18 | 41 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`funivie-anef`](../contracts/funivie-anef.md) | 6 364 | draft | 0 | 12 | 43 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`attivita-minerarie-assorisorse`](../contracts/attivita-minerarie-assorisorse.md) | 1 670 | draft | 0 | 2 | 93 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`tabacco-apti`](../contracts/tabacco-apti.md) | 243 | draft | 0 | 24 | 49 | parte firmataria o fonte ufficiale | nessuno | nessuno |

## lavoro-domestico

| CCNL | Lavoratori | Stato della verifica | Regole deboli | Derivate | Verificate | Fonte | Responsabile | Prossimo controllo |
|---|---:|---|---:|---:|---:|---|---|---|
| [`lavoro-domestico-convivente`](../contracts/lavoro-domestico-convivente.md) | 804 464 | ai_verified | 0 | 16 | 47 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |
| [`lavoro-domestico-convivente-orario-ridotto`](../contracts/lavoro-domestico-convivente-orario-ridotto.md) | 804 464 | ai_verified | 0 | 5 | 24 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |
| [`lavoro-domestico-non-convivente`](../contracts/lavoro-domestico-non-convivente.md) (riferimento) | 804 464 | ai_verified | 0 | 2 | 48 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |

## artigianato

| CCNL | Lavoratori | Stato della verifica | Regole deboli | Derivate | Verificate | Fonte | Responsabile | Prossimo controllo |
|---|---:|---|---:|---:|---:|---|---|---|
| [`metalmeccanico-artigianato`](../contracts/metalmeccanico-artigianato.md) (riferimento) | 513 858 | ai_verified | 0 | 41 | 177 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |
| [`edilizia-artigianato-cna`](../contracts/edilizia-artigianato-cna.md) | 178 173 | ai_verified | 0 | 17 | 117 | parte firmataria o fonte ufficiale | maintainer | 2027-02-28 |
| [`tessile-moda-artigianato-confartigianato`](../contracts/tessile-moda-artigianato-confartigianato.md) | 143 396 | draft | 0 | 8 | 89 | aggregatore | nessuno | nessuno |
| [`acconciatura-estetica-confartigianato`](../contracts/acconciatura-estetica-confartigianato.md) | 129 883 | ai_verified | 0 | 2 | 50 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |
| [`panificazione-artigianato-confartigianato`](../contracts/panificazione-artigianato-confartigianato.md) | 116 360 | draft | 0 | 51 | 11 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |
| [`pulizia-artigianato-confartigianato`](../contracts/pulizia-artigianato-confartigianato.md) | 94 732 | ai_verified | 0 | 0 | 141 | parte firmataria o fonte ufficiale | maintainer | 2027-02-01 |
| [`legno-lapidei-artigianato-confartigianato`](../contracts/legno-lapidei-artigianato-confartigianato.md) | 75 633 | ai_verified | 0 | 1 | 167 | parte firmataria o fonte ufficiale | maintainer | 2027-02-28 |
| [`comunicazione-artigianato-confartigianato`](../contracts/comunicazione-artigianato-confartigianato.md) | 28 659 | ai_verified | 0 | 6 | 70 | parte firmataria o fonte ufficiale | maintainer | 2027-01-31 |

## edilizia

| CCNL | Lavoratori | Stato della verifica | Regole deboli | Derivate | Verificate | Fonte | Responsabile | Prossimo controllo |
|---|---:|---|---:|---:|---:|---|---|---|
| [`edilizia-ance`](../contracts/edilizia-ance.md) (riferimento) | 366 342 | ai_verified | 0 | 10 | 60 | parte firmataria o fonte ufficiale | maintainer | 2027-02-28 |
| [`edilizia-ance-impiegati`](../contracts/edilizia-ance-impiegati.md) | 366 342 | ai_verified | 0 | 22 | 103 | parte firmataria o fonte ufficiale | maintainer | 2027-02-28 |
| [`edilizia-cooperative-ancpl`](../contracts/edilizia-cooperative-ancpl.md) | 90 000 | ai_verified | 0 | 4 | 121 | parte firmataria o fonte ufficiale | maintainer | 2027-02-28 |
| [`edilizia-pmi-confapi-aniem`](../contracts/edilizia-pmi-confapi-aniem.md) | 69 707 | ai_verified | 0 | 17 | 95 | parte firmataria o fonte ufficiale | maintainer | 2027-02-28 |

## agricoltura

| CCNL | Lavoratori | Stato della verifica | Regole deboli | Derivate | Verificate | Fonte | Responsabile | Prossimo controllo |
|---|---:|---|---:|---:|---:|---|---|---|
| [`operai-agricoli-florovivaisti`](../contracts/operai-agricoli-florovivaisti.md) (riferimento) | 600 000 | ai_verified | 0 | 8 | 33 | aggregatore | maintainer | 2027-01-31 |
| [`impiegati-tecnici-agricoli`](../contracts/impiegati-tecnici-agricoli.md) | 80 000 | ai_verified | 0 | 19 | 32 | aggregatore | maintainer | 2027-02-28 |
| [`cooperative-consorzi-agricoli`](../contracts/cooperative-consorzi-agricoli.md) | 60 000 | draft | 0 | 5 | 52 | parte firmataria o fonte ufficiale | maintainer | 2027-02-01 |
| [`contoterzismo-caiagromec`](../contracts/contoterzismo-caiagromec.md) | 4 000 | draft | 0 | 22 | 34 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`consorzi-agrari-assocap`](../contracts/consorzi-agrari-assocap.md) | 2 133 | draft | 0 | 18 | 48 | aggregatore | nessuno | nessuno |
| [`organizzazioni-allevatori-aia`](../contracts/organizzazioni-allevatori-aia.md) | 1 822 | draft | 0 | 7 | 53 | aggregatore | nessuno | nessuno |
| [`sistemazioni-idraulico-forestali-impiegati`](../contracts/sistemazioni-idraulico-forestali-impiegati.md) | 860 | draft | 0 | 2 | 33 | aggregatore | nessuno | nessuno |
| [`sistemazioni-idraulico-forestali-operai`](../contracts/sistemazioni-idraulico-forestali-operai.md) | 860 | draft | 0 | 2 | 30 | parte firmataria o fonte ufficiale | nessuno | nessuno |

## credito

| CCNL | Lavoratori | Stato della verifica | Regole deboli | Derivate | Verificate | Fonte | Responsabile | Prossimo controllo |
|---|---:|---|---:|---:|---:|---|---|---|
| [`bancari-abi`](../contracts/bancari-abi.md) (riferimento) | 291 295 | draft | 0 | 20 | 435 | parte firmataria o fonte ufficiale | maintainer | 2027-03-31 |
| [`assicurazioni-ania`](../contracts/assicurazioni-ania.md) | 57 281 | draft | 0 | 9 | 64 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`bcc-credito-cooperativo`](../contracts/bcc-credito-cooperativo.md) | 36 344 | draft | 0 | 9 | 43 | parte firmataria o fonte ufficiale | maintainer | 2027-06-30 |

## spettacolo

| CCNL | Lavoratori | Stato della verifica | Regole deboli | Derivate | Verificate | Fonte | Responsabile | Prossimo controllo |
|---|---:|---|---:|---:|---:|---|---|---|
| [`radiotelevisive-radiofonico`](../contracts/radiotelevisive-radiofonico.md) | 12 941 | draft | 0 | 0 | 35 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`radiotelevisive-televisivo`](../contracts/radiotelevisive-televisivo.md) | 12 941 | draft | 0 | 1 | 52 | parte firmataria o fonte ufficiale | nessuno | nessuno |
| [`cinema-audiovisivi-industria`](../contracts/cinema-audiovisivi-industria.md) | 8 038 | draft | 0 | 3 | 87 | aggregatore | nessuno | nessuno |
| [`esercizi-cinematografici-anec`](../contracts/esercizi-cinematografici-anec.md) | 6 427 | draft | 0 | 6 | 74 | parte firmataria o fonte ufficiale | nessuno | nessuno |

## enti-pubblici-economici

| CCNL | Lavoratori | Stato della verifica | Regole deboli | Derivate | Verificate | Fonte | Responsabile | Prossimo controllo |
|---|---:|---|---:|---:|---:|---|---|---|
| [`consorzi-di-bonifica-snebi`](../contracts/consorzi-di-bonifica-snebi.md) | 4 000 | draft | 0 | 9 | 61 | parte firmataria o fonte ufficiale | nessuno | nessuno |
