# CCNL Cooperative e Consorzi Agricoli

!!! warning "Bozza"
    Gli importi non hanno ancora superato un secondo controllo.

| Lavoratori | circa 60.000 |
|---|---|
| **Codice CNEL** | A016 |
| **Ultimo rinnovo** | 19 luglio 2024 |
| **Verifica** | [📝 Bozza](../start/how-far-to-trust-it.md) |
| **Clausole con risposta** | 33 su 141 |
| **Ultimo controllo** | 31 dicembre 2026 |

## Minimo per livello

Gli importi sono mensili, a tempo pieno e lordi (prima di tasse e contributi).

| Livello | Dal 1° maggio 2026 | Dal 1° febbraio 2027 | Aumento dal 1° febbraio 2027 | Errore? |
|---|---:|---:|---:|---|
| **1** | 2.269,24 € | 2.303,40 € | +34,16 € | [Segnala](https://github.com/lucas-puerari/italian-payroll-engine/issues/new?template=wrong-amount.yml&ccnl=CCNL+Cooperative+e+Consorzi+Agricoli&level=1&shown=2269.24+from+2026-05-01%3B+2303.40+from+2027-02-01&details=contract+page%2C+rules+2026.2) |
| **2** | 2.040,06 € | 2.070,77 € | +30,71 € | [Segnala](https://github.com/lucas-puerari/italian-payroll-engine/issues/new?template=wrong-amount.yml&ccnl=CCNL+Cooperative+e+Consorzi+Agricoli&level=2&shown=2040.06+from+2026-05-01%3B+2070.77+from+2027-02-01&details=contract+page%2C+rules+2026.2) |
| **3** | 1.877,79 € | 1.906,06 € | +28,27 € | [Segnala](https://github.com/lucas-puerari/italian-payroll-engine/issues/new?template=wrong-amount.yml&ccnl=CCNL+Cooperative+e+Consorzi+Agricoli&level=3&shown=1877.79+from+2026-05-01%3B+1906.06+from+2027-02-01&details=contract+page%2C+rules+2026.2) |
| **4** | 1.746,02 € | 1.772,31 € | +26,29 € | [Segnala](https://github.com/lucas-puerari/italian-payroll-engine/issues/new?template=wrong-amount.yml&ccnl=CCNL+Cooperative+e+Consorzi+Agricoli&level=4&shown=1746.02+from+2026-05-01%3B+1772.31+from+2027-02-01&details=contract+page%2C+rules+2026.2) |
| **5** | 1.660,38 € | 1.685,38 € | +25,00 € | [Segnala](https://github.com/lucas-puerari/italian-payroll-engine/issues/new?template=wrong-amount.yml&ccnl=CCNL+Cooperative+e+Consorzi+Agricoli&level=5&shown=1660.38+from+2026-05-01%3B+1685.38+from+2027-02-01&details=contract+page%2C+rules+2026.2) |
| **6** | 1.612,28 € | 1.636,55 € | +24,27 € | [Segnala](https://github.com/lucas-puerari/italian-payroll-engine/issues/new?template=wrong-amount.yml&ccnl=CCNL+Cooperative+e+Consorzi+Agricoli&level=6&shown=1612.28+from+2026-05-01%3B+1636.55+from+2027-02-01&details=contract+page%2C+rules+2026.2) |
| **7** | 1.495,88 € | 1.518,40 € | +22,52 € | [Segnala](https://github.com/lucas-puerari/italian-payroll-engine/issues/new?template=wrong-amount.yml&ccnl=CCNL+Cooperative+e+Consorzi+Agricoli&level=7&shown=1495.88+from+2026-05-01%3B+1518.40+from+2027-02-01&details=contract+page%2C+rules+2026.2) |
| **np** | 1.261,82 € | 1.280,82 € | +19,00 € | [Segnala](https://github.com/lucas-puerari/italian-payroll-engine/issues/new?template=wrong-amount.yml&ccnl=CCNL+Cooperative+e+Consorzi+Agricoli&level=np&shown=1261.82+from+2026-05-01%3B+1280.82+from+2027-02-01&details=contract+page%2C+rules+2026.2) |

Vale la colonna «Dal …» con la data più recente già passata.

## Scatti di anzianità

Uno scatto ogni 24 mesi, al massimo 12.

Lo scatto è un aumento che arriva con gli anni nella stessa azienda.

| Livello | Scatto al mese | Dal |
|---|---:|---|
| **np** | 0,00 € | 1° aprile 2024 |
| **2** | 29,44 € | 1° gennaio 1987 |
| **1** | 33,05 € | 1° gennaio 1987 |

## Mensilità

Le mensilità sono le paghe mensili di un anno. Qui sono 14 all'anno: 12 mesi più la tredicesima e la quattordicesima.

## Ferie

22 giorni di ferie all'anno, a tempo pieno.

In casi particolari, per esempio con un'altra settimana di lavoro, i giorni possono essere diversi.

## Scadenza del contratto

La data di scadenza non è nei dati di questa pagina.

[Controlla la tua busta paga](../../demo/payslip.html) · [Simula un anno](../../demo/simulator.html)

## Cosa prevede il contratto

??? info "Come leggere le clausole"
    Una clausola è una regola del contratto. Qui ci sono quelle che toccano la paga, raggruppate per argomento, con l'articolo da cui vengono. Una clausola calcolata entra nel conto quando serve: la malattia, per esempio, conta se la indichi.

    Nella colonna «Nel calcolo»:

    - **calcolata:** il motore applica la regola.
    - **calcolata: il contratto non prevede importi:** la regola dice che non spetta nulla in più.
    - **non cambia la busta paga:** il contratto non la applica a quel caso, o non porta un importo da calcolare.
    - **calcolata, lettura da confermare:** il motore la calcola, ma la nostra lettura del testo non è confermata.
    - **non ancora calcolata:** la regola vale, ma il motore non la calcola.
    - **lettura da completare:** il testo di quella clausola è ancora da leggere.

    Una clausola ha una risposta quando è calcolata con una lettura confermata, o quando non cambia la busta paga. Quelle che non cambiano la busta paga non sono contate tra le «calcolate».

??? note "Paga base: 16 clausole, 4 calcolate"
    | Argomento | Articolo | Nel calcolo |
    |---|---|---|
    | Elemento perequativo | Art. 3 | non ancora calcolata |
    | Minimo tabellare (2 clausole) | All. n. 1 | calcolata |
    | Minimo tabellare | All. n. 1 | non ancora calcolata |
    | Minimo tabellare | Art. 48 | calcolata, lettura da confermare |
    | Minimo tabellare | Art. 48 | non ancora calcolata |
    | Minimo tabellare | Art. 56 | non ancora calcolata |
    | Minimo tabellare | Art. 60 | calcolata, lettura da confermare |
    | Minimo tabellare (2 clausole) | Art. 60 | non ancora calcolata |
    | Minimo tabellare | Preambolo | non ancora calcolata |
    | Retribuzione nel periodo di prova | Art. 44 | non ancora calcolata |
    | Retribuzione nel periodo di prova | Art. 55 | non ancora calcolata |
    | Retribuzione per interruzione del lavoro | All. 9 | non ancora calcolata |
    | Retribuzione per interruzione del lavoro (2 clausole) | Art. 59 | non ancora calcolata |

??? note "Scatti e premi di anzianità: 6 clausole, 4 calcolate"
    | Argomento | Articolo | Nel calcolo |
    |---|---|---|
    | Scatti di anzianità (2 clausole) | Art. 49 | calcolata |
    | Scatti di anzianità | Art. 49 | non ancora calcolata |
    | Scatti di anzianità (2 clausole) | Art. 61 | calcolata |
    | Scatti di anzianità | Art. 61 | non ancora calcolata |

??? note "Inquadramento e apprendistato: 5 clausole, 4 calcolate"
    | Argomento | Articolo | Nel calcolo |
    |---|---|---|
    | Apprendistato (4 clausole) | Art. 24 | calcolata |
    | Mansioni superiori | Art. 21 | non ancora calcolata |

??? note "Tredicesima, quattordicesima e premi: 3 clausole, 0 calcolate"
    | Argomento | Articolo | Nel calcolo |
    |---|---|---|
    | Premio di risultato | Art. 3 | non ancora calcolata |
    | Quattordicesima | Art. 34 | non ancora calcolata |
    | Tredicesima | Art. 34 | non ancora calcolata |

??? note "Orario, straordinari e turni: 10 clausole, 10 calcolate"
    | Argomento | Articolo | Nel calcolo |
    |---|---|---|
    | Indennità di turno | Art. 58 | calcolata, lettura da confermare |
    | Lavoro notturno | Art. 46 | calcolata, lettura da confermare |
    | Lavoro notturno (3 clausole) | Art. 58 | calcolata, lettura da confermare |
    | Straordinario (2 clausole) | Art. 46 | calcolata, lettura da confermare |
    | Straordinario (2 clausole) | Art. 58 | calcolata, lettura da confermare |
    | Straordinario | Artt. 28, 46 e 58, PDF pp. 67, 94 e 107 | calcolata |

??? note "Domeniche e festività: 7 clausole, 4 calcolate"
    | Argomento | Articolo | Nel calcolo |
    |---|---|---|
    | Domeniche e festività (3 clausole) | Art. 28 | non ancora calcolata |
    | Domeniche e festività (2 clausole) | Art. 46 | calcolata |
    | Domeniche e festività (2 clausole) | Art. 58 | calcolata, lettura da confermare |

??? note "Ferie, permessi e congedi: 25 clausole, 1 calcolata"
    | Argomento | Articolo | Nel calcolo |
    |---|---|---|
    | Aspettativa non retribuita | Art. 13 | non ancora calcolata |
    | Aspettativa non retribuita (2 clausole) | Art. 30 | non ancora calcolata |
    | Ferie | All. 7 | non ancora calcolata |
    | Ferie (3 clausole) | Art. 29 | non ancora calcolata |
    | Ferie | Art. 60 | calcolata, lettura da confermare |
    | Permessi retribuiti | All. 6 | non ancora calcolata |
    | Permessi retribuiti | Art. 12 | non ancora calcolata |
    | Permessi retribuiti | Art. 22 | non ancora calcolata |
    | Permessi retribuiti (9 clausole) | Art. 30 | non ancora calcolata |
    | Permessi retribuiti | Art. 31 | non ancora calcolata |
    | Permessi retribuiti | Art. 32 | non ancora calcolata |
    | Permessi retribuiti | Art. 7 | non ancora calcolata |
    | Permessi retribuiti (2 clausole) | Art. 8 | non ancora calcolata |

??? note "Malattia e infortunio: 21 clausole, 19 calcolate"
    | Argomento | Articolo | Nel calcolo |
    |---|---|---|
    | Infortunio sul lavoro (3 clausole) | Art. 50 | calcolata |
    | Infortunio sul lavoro | Art. 50 | non ancora calcolata |
    | Infortunio sul lavoro (3 clausole) | Art. 62 | calcolata |
    | Infortunio sul lavoro | Art. 62 | non ancora calcolata |
    | Infortunio sul lavoro (2 clausole) | Art. 63 | calcolata |
    | Malattia | Art. 12 | calcolata |
    | Malattia (2 clausole) | Art. 50 | calcolata |
    | Malattia (2 clausole) | Art. 62 | calcolata |
    | Malattia (4 clausole) | Art. 62 | calcolata, lettura da confermare |
    | Malattia (2 clausole) | Art. 63 | calcolata |

??? note "Maternità, paternità e famiglia: 2 clausole, 0 calcolate"
    | Argomento | Articolo | Nel calcolo |
    |---|---|---|
    | Congedo di maternità (2 clausole) | Art. 30bis | non ancora calcolata |

??? note "Indennità, trasferte e rimborsi: 11 clausole, 2 calcolate"
    | Argomento | Articolo | Nel calcolo |
    |---|---|---|
    | Indennità di cassa | Art. 20bis | non ancora calcolata |
    | Indennità di funzione | Art. 45 | calcolata |
    | Indennità di funzione | Art. 45 | calcolata, lettura da confermare |
    | Indennità di trasferimento | Art. 15 | non ancora calcolata |
    | Indennità di trasporto | Art. 3 | non ancora calcolata |
    | Indennità per lavori nocivi | Art. 3 | non ancora calcolata |
    | Indennità professionale | Art. 20 | non ancora calcolata |
    | Rimborso spese di trasferta | Art. 15 | non ancora calcolata |
    | Rimborso spese di trasferta | Art. 3 | non ancora calcolata |
    | Vitto e alloggio | Art. 18 | non ancora calcolata |
    | Vitto e alloggio | Art. 60 | non ancora calcolata |

??? note "Part-time e contratti a termine: 8 clausole, 1 calcolata"
    | Argomento | Articolo | Nel calcolo |
    |---|---|---|
    | Lavoro supplementare | Art. 23 | non ancora calcolata |
    | Lavoro supplementare | Art. 46 | non ancora calcolata |
    | Lavoro supplementare | Art. 58 | non ancora calcolata |
    | Part-time | Art. 23 | non ancora calcolata |
    | Retribuzione a tempo determinato | All. 9 | non ancora calcolata |
    | Retribuzione a tempo determinato | Art. 56 | non ancora calcolata |
    | Retribuzione a tempo determinato | Art. 60 | calcolata |
    | Retribuzione a tempo determinato | Art. 60 | non ancora calcolata |

??? note "Fondi, previdenza e welfare: 12 clausole, 0 calcolate"
    | Argomento | Articolo | Nel calcolo |
    |---|---|---|
    | Enti bilaterali (2 clausole) | All. 5 | non ancora calcolata |
    | Enti bilaterali | All. 6 | non ancora calcolata |
    | Enti bilaterali | Art. 11 | non ancora calcolata |
    | Enti bilaterali (3 clausole) | Art. 12 | non ancora calcolata |
    | Previdenza complementare (4 clausole) | Art. 12 | non ancora calcolata |
    | Sostegno alla retribuzione | Art. 64 | non ancora calcolata |

??? note "Fine del rapporto e TFR: 15 clausole, 5 calcolate"
    | Argomento | Articolo | Nel calcolo |
    |---|---|---|
    | Indennizzo per cessazione anticipata | Art. 37 | non ancora calcolata |
    | Preavviso | Art. 39 | calcolata |
    | Preavviso (2 clausole) | Art. 39 | calcolata, lettura da confermare |
    | Preavviso (2 clausole) | Art. 39 | non ancora calcolata |
    | Trattamento di fine rapporto | All. 8 | non ancora calcolata |
    | Trattamento di fine rapporto (3 clausole) | Art. 36 | non ancora calcolata |
    | Trattamento di fine rapporto (2 clausole) | Art. 53 | non ancora calcolata |
    | Trattamento di fine rapporto (2 clausole) | Art. 66 | calcolata |
    | Trattamento di fine rapporto | Art. 66 | non ancora calcolata |

??? note "Apprendistato: la paga di chi impara il lavoro"
    La paga dell'apprendista cresce a fasi: una percentuale della paga del livello finale, oppure la paga di uno o più livelli sotto.

    ??? note "Per i livelli 1, 2, 3, 4, 5: professionalizzante (livelli 1-5)"
        | Dal mese | Al mese | Paga |
        |---:|---:|---|
        | 0 | 12 | 2 livelli sotto |
        | 12 | 24 | un livello sotto |
        | 24 | fine | come il livello finale |

    ??? note "Per il livello 6: professionalizzante (livello 6)"
        | Dal mese | Al mese | Paga |
        |---:|---:|---|
        | 0 | 12 | 2 livelli sotto |
        | 12 | fine | come il livello finale |

    ??? note "Per il livello 6: professionalizzante impiegati (livello 6)"
        | Dal mese | Al mese | Paga |
        |---:|---:|---|
        | 0 | 12 | un livello sotto |
        | 12 | fine | come il livello finale |

    ??? note "Per i livelli 3, 4, 5: cicli stagionali operai (livelli 3-5)"
        | Dal mese | Al mese | Paga |
        |---:|---:|---|
        | 0 | fine | un livello sotto |
        | 0 | fine | come il livello finale |

    ??? note "Per i livelli 1, 2, 3, 4: cicli stagionali impiegati (livelli 1-4)"
        | Dal mese | Al mese | Paga |
        |---:|---:|---|
        | 0 | fine | un livello sotto |
        | 0 | fine | come il livello finale |

??? note "Paga oraria"
    Per avere la paga di un'ora si divide la paga del mese per 169.

??? note "Da dove vengono i minimi"
    **Fonte dei minimi:** [Verbale di accordo di rinnovo del CCNL per i dipendenti di cooperative e consorzi agricoli, 19 luglio 2024, firmato, con All. n. 1 (FLAI CGIL)](https://www.flai.it/wp-content/uploads/2018/11/CCNL-Cooperative-e-consorzi-agricoli-2024-2027.pdf), p. 19.

??? note "Fonti, controlli e altri contratti"
    - [Registro tecnico](register/cooperative-consorzi-agricoli.md): fonti, controlli e limiti.
    - [Tutti i contratti](index.md)
