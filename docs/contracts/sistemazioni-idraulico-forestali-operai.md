# CCNL Sistemazioni Idraulico-Forestali e Idraulico-Agraria (Operai OTI)

!!! warning "Bozza"
    Gli importi non hanno ancora superato un secondo controllo.

| Lavoratori | circa 860 |
|---|---|
| **Codice CNEL** | A181 |
| **Ultimo rinnovo** | 4 dicembre 2025 |
| **Verifica** | [📝 Bozza](../start/how-far-to-trust-it.md) |
| **Clausole con risposta** | da leggere |
| **Ultimo controllo** | 31 dicembre 2026 |

## Minimo per livello

Gli importi sono mensili, a tempo pieno e lordi (prima di tasse e contributi).

| Livello | Dal 1° gennaio 2026 | Dal 1° gennaio 2027 | Dal 1° gennaio 2028 | Aumento dal 1° gennaio 2028 | Errore? |
|---|---:|---:|---:|---:|---|
| **O5** | 1.633,33 € | 1.673,19 € | 1.695,97 € | +22,78 € | [Segnala](https://github.com/lucas-puerari/italian-payroll-engine/issues/new?template=wrong-amount.yml&ccnl=CCNL+Sistemazioni+Idraulico-Forestali+e+Idraulico-Agraria+%28Operai+OTI%29&level=O5&shown=1633.33+from+2026-01-01%3B+1673.19+from+2027-01-01%3B+1695.97+from+2028-01-01&details=contract+page%2C+rules+2026.1) |
| **O4** | 1.537,90 € | 1.575,50 € | 1.596,98 € | +21,48 € | [Segnala](https://github.com/lucas-puerari/italian-payroll-engine/issues/new?template=wrong-amount.yml&ccnl=CCNL+Sistemazioni+Idraulico-Forestali+e+Idraulico-Agraria+%28Operai+OTI%29&level=O4&shown=1537.90+from+2026-01-01%3B+1575.50+from+2027-01-01%3B+1596.98+from+2028-01-01&details=contract+page%2C+rules+2026.1) |
| **O3** | 1.471,55 € | 1.507,53 € | 1.528,09 € | +20,56 € | [Segnala](https://github.com/lucas-puerari/italian-payroll-engine/issues/new?template=wrong-amount.yml&ccnl=CCNL+Sistemazioni+Idraulico-Forestali+e+Idraulico-Agraria+%28Operai+OTI%29&level=O3&shown=1471.55+from+2026-01-01%3B+1507.53+from+2027-01-01%3B+1528.09+from+2028-01-01&details=contract+page%2C+rules+2026.1) |
| **O2** | 1.436,16 € | 1.471,16 € | 1.491,16 € | +20,00 € | [Segnala](https://github.com/lucas-puerari/italian-payroll-engine/issues/new?template=wrong-amount.yml&ccnl=CCNL+Sistemazioni+Idraulico-Forestali+e+Idraulico-Agraria+%28Operai+OTI%29&level=O2&shown=1436.16+from+2026-01-01%3B+1471.16+from+2027-01-01%3B+1491.16+from+2028-01-01&details=contract+page%2C+rules+2026.1) |
| **O1** | 1.325,73 € | 1.358,14 € | 1.376,66 € | +18,52 € | [Segnala](https://github.com/lucas-puerari/italian-payroll-engine/issues/new?template=wrong-amount.yml&ccnl=CCNL+Sistemazioni+Idraulico-Forestali+e+Idraulico-Agraria+%28Operai+OTI%29&level=O1&shown=1325.73+from+2026-01-01%3B+1358.14+from+2027-01-01%3B+1376.66+from+2028-01-01&details=contract+page%2C+rules+2026.1) |

Vale la colonna «Dal …» con la data più recente già passata.

## Scatti di anzianità

Uno scatto ogni 24 mesi.

Lo scatto è un aumento che arriva con gli anni nella stessa azienda.

| Livello | Scatto al mese | Dal |
|---|---:|---|
| **O1** | 0,00 € | 1° gennaio 2026 |
| **O2** | 0,00 € | 1° gennaio 2026 |
| **O3** | 0,00 € | 1° gennaio 2026 |
| **O4** | 0,00 € | 1° gennaio 2026 |
| **O5** | 0,00 € | 1° gennaio 2026 |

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

??? note "Malattia e infortunio: 2 clausole, 2 calcolate"
    | Argomento | Articolo | Nel calcolo |
    |---|---|---|
    | Infortunio sul lavoro | Art. 61, p. 92, PDF p. 93 [↗](https://www.flai.it/wp-content/uploads/2023/05/CCNL-Idraulico-Forestale-2023.pdf) | calcolata, lettura da confermare |
    | Malattia | Articolo 62, PDF p. 22 | calcolata, lettura da confermare |

??? note "Apprendistato: la paga di chi impara il lavoro"
    La paga dell'apprendista cresce a fasi: una percentuale della paga del livello finale, oppure la paga di uno o più livelli sotto.

    ??? note "Per il livello O2: apprendistato O2 20mesi"
        | Dal mese | Al mese | Paga |
        |---:|---:|---|
        | 0 | 20 | un livello sotto |
        | 20 | fine | come il livello finale |

    ??? note "Per il livello O3: apprendistato O3 22mesi"
        | Dal mese | Al mese | Paga |
        |---:|---:|---|
        | 0 | 10 | 2 livelli sotto |
        | 10 | 16 | un livello sotto |
        | 16 | fine | come il livello finale |

    ??? note "Per il livello O4: apprendistato O4 32mesi"
        | Dal mese | Al mese | Paga |
        |---:|---:|---|
        | 0 | 12 | 2 livelli sotto |
        | 12 | 24 | un livello sotto |
        | 24 | fine | come il livello finale |

    ??? note "Per il livello O5: apprendistato O5 36mesi"
        | Dal mese | Al mese | Paga |
        |---:|---:|---|
        | 0 | 12 | 2 livelli sotto |
        | 12 | 24 | un livello sotto |
        | 24 | fine | come il livello finale |

??? note "Paga oraria"
    Per avere la paga di un'ora si divide la paga del mese per 169.

??? note "Da dove vengono i minimi"
    **Fonte dei minimi:** [Accordo di rinnovo del CCNL per gli addetti ai lavori di sistemazione idraulico-forestale e idraulico-agraria, 2025 (FLAI-CGIL)](https://www.flai.it/wp-content/uploads/2018/11/CCNL_idraulico-forestale-Accordo-di_rinnovo_2025.pdf), p. 31.

??? note "Fonti, controlli e altri contratti"
    - [Registro tecnico](register/sistemazioni-idraulico-forestali-operai.md): fonti, controlli e limiti.
    - [Tutti i contratti](index.md)
