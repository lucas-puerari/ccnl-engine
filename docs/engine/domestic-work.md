# Lavoro domestico { #domestic-work-lavoro-domestico }

Usa questa guida per preparare una busta paga domestica. Per esempio, un non convivente di 20 ore settimanali ha come tempo pieno le 40 ore del CCNL, ma versa contributi INPS a tariffa oraria, non in percentuale sulla retribuzione. Per il confronto con il regime generale leggi [Contributi sociali](../domain/components.md#9-social-contributions-inps).

## Differenze principali { #key-differences }

| Voce | Regime generale | Lavoro domestico |
|---|---|---|
| Contributi INPS | Percentuale della retribuzione lorda, imponibile proporzionale | Importo fisso per ora, fascia secondo la paga oraria, tabelle trimestrali INPS |
| `weekly_hours` | Facoltativo | Obbligatorio |
| Datore come sostituto d'imposta | Trattiene IRPEF e addizionali | Non trattiene: il lavoratore dichiara il reddito |
| Trattamento integrativo, somma esente, ulteriore detrazione | Nel cedolino | Assenti |
| Imposte sostitutive su PdR, rinnovo, notte e turni | Se applicabili | Assenti: gli importi sono reddito ordinario |

## Uso { #usage }

Passa `weekly_hours` in `Employment` e `contributable_hours` in `PeriodFacts`. Il motore usa le ore del periodo e la tabella INPS. Per un convivente ordinario sotto 54 ore passa anche `full_time_weekly_hours` per proporzionare la paga. Il non convivente usa per default 40 ore; il convivente a orario ridotto mantiene la paga fissa fino a 30 ore.

`WeeklyHours` accetta un `Decimal` positivo con al massimo due decimali, non superiore a `full_time_weekly_hours` se presente. `ContributableHours` accetta un `Decimal` non negativo. Valori impossibili generano `InvalidInputError`, non contributi negativi.

```python
--8<-- "docs/examples/domestic/example.py"
```

## Convivente e non convivente { #convivente-vs-non-convivente }

| File JSON | Contratto |
|---|---|
| `lavoro-domestico-convivente.json` | Tabella A, art. 14 c. 1 lett. a, massimo 54 ore settimanali |
| `lavoro-domestico-convivente-orario-ridotto.json` | Tabella B, livelli B, B super e C, art. 14 c. 2, massimo 30 ore |
| `lavoro-domestico-non-convivente.json` | Non convivente |

Ogni file ha livelli e tabella INPS propri. Per il non convivente il minimo mensile è la tariffa oraria della Tabella C × 40 × 52 / 12 (CCNL 28 ottobre 2025, art. 14 c. 1 lett. b e chiarimento a verbale 1). Al livello CS, 8,30 € all'ora diventano 1.438,67 € al mese. Il divisore orario è 173,33: la fascia INPS legge così la tariffa della tabella al centesimo.

`hourly_divisor_weekly_hours` fissa le 40 ore contrattuali, non quelle della famiglia. Senza `full_time_weekly_hours`, B a 20 ore riceve 1.215,07 € × 20 / 40 = 607,54 €. Se indichi un tempo pieno, resta quello; oltre 40 ore settimanali il motore richiede `full_time_weekly_hours`, perché l'eccedenza può essere straordinario o un altro accordo.

Per il convivente dell'art. 14 c. 2 la Tabella B vale a qualsiasi orario entro 30 ore, con vitto e alloggio interi: B super riceve 737,39 € sia a 20 sia a 30 ore. `flat_pay_max_weekly_hours` vale 30: niente proporzione o tempo pieno da indicare; oltre il limite ottieni `InvalidInputError`. Gli scatti sono il 4% del minimo Tabella B (art. 37). Per fascia INPS, straordinari e proporzioni, la paga oraria è la mensile divisa per le ore mensili (`weekly_hours` × 52 / 12): B super a 10 ore vale 17,02 € all'ora, terza fascia INPS.

Per il convivente dell'art. 14 c. 1 la Tabella A dà minimi mensili, ma il CCNL non dice come proporzionarli sotto 54 ore. Il motore usa il tempo pieno dichiarato: C super a 40 ore su 54 riceve 884,33 €.

## Contributo Cas.Sa.Colf { #cassacolf-contribution }

L'art. 54 c. 2 e il chiarimento a verbale 6 prevedono 0,06 € per ora retribuita dal 1 gennaio 2021: 0,02 € a carico del lavoratore e 0,04 € del datore, per Cas.Sa.Colf e altri enti bilaterali. Il motore usa `contributable_hours`: registra la trattenuta in `bilateral_fund_employee`, il costo in `bilateral_fund_employer` e la decisione `assistance_contribution` con ore, aliquote e fonte. INPS e Cas.Sa.Colf usano le ore indicate nel periodo. Una tredicesima con 0 ore non paga contributi; un anno di competenza, invece, assegna a ogni periodo, tredicesima compresa, le ore di `default_facts` (vedi `extra_month_hours`).

## Vitto e alloggio del convivente { #board-and-lodging-of-a-convivente }

La Tabella F (art. 36 c. 3) valuta nel 2026 pranzo e/o colazione 2,33 €, cena 2,33 €, alloggio 2,00 € al giorno. Su 30 giorni sono 199,80 € al mese. Ogni livello di `lavoro-domestico-convivente.json` ha l'indennità `vitto_alloggio` marcata `in_kind`.

| Caso | Regola e esempio | Fonte |
|---|---|---|
| Mese normale | Non è denaro; entra nel TFR: (1.193,84 + 199,80) / 13,5 = 103,23 € per CS | art. 41 c. 1 |
| Tredicesima | Pagata in denaro: 1.193,84 + 199,80 = 1.393,64 € per anno intero | art. 39 c. 1, chiarimento a verbale 5 |
| Cessazione | Entra nei ratei di tredicesima | art. 39 c. 2 |
| Indennità di preavviso e ferie residue | Entra nella paga mensile di riferimento | artt. 17 c. 6 e 40 c. 4, chiarimento a verbale 5, art. 2121 c. 3 c.c. |
| Straordinari e maggiorazioni notte, domenica, festività | Si calcolano sulla paga globale e concorrono al TFR anche se occasionali: 10 ore domenicali B super, 85,69 €, portano il TFR mensile da 92,83 € a 99,18 € | art. 41 c. 1 |
| Assenza non retribuita | Un giorno toglie 1/26 della paga in denaro (40,52 € per B super) e 1/26 del valore in natura (7,68 €) dal TFR. Anche ore senza `working_days` lo riducono. Un mese senza paga toglie tutto il valore; un mese quasi vuoto lo riduce nella stessa proporzione della paga | art. 19 c. 6, chiarimento a verbale 1 |
| Orario ridotto | Il valore non si riduce | art. 14 c. 2 |

Indica i giorni nell'evento per ricevere il valore in denaro:

- `BoardLodgingEvent`: il convivente non fruisce di vitto e alloggio per ferie (art. 17 c. 7), sospensioni (art. 18 c. 1), matrimonio (art. 24 c. 2), malattia o infortunio fuori dall'ospedale (art. 27 c. 9 e art. 29 c. 7).
- `MealIndennityEvent`: il non convivente non riceve il pasto dovuto per almeno sei ore giornaliere di presenza continuativa (art. 14 c. 8).

Ogni tredicesima segnala `<ccnl>/extra_month_hours`: il bundle non stabilisce se abbia ore contributive. Il motore usa quelle dichiarate; nell'anno di competenza usa le ore di un mese ordinario per INPS e Cas.Sa.Colf.

## Acconto sul TFR { #advance-on-the-tfr }

Il lavoratore può chiedere una volta l'anno fino al 70% del TFR maturato (art. 41 c. 2). Passa `TfrAdvanceEvent` nel periodo del pagamento. Un secondo acconto o uno superiore al 70% viene pagato con un avviso. Esempio: B super convivente, fondo di 1.000,00 €, acconto di 700,00 € il 20 gennaio 2026, fine rapporto il 31 marzo. I 300,00 € rimasti si rivalutano dell'1,4373%, i 700,00 € dello 0,3630% di gennaio: 6,85 € anziché 14,37 €. Vedi [Acconto TFR](work-rules-taxed-events.md#tfr-advance-during-the-employment).

## Congedi del lavoratore domestico { #leaves-of-a-domestic-worker }

INPS paga direttamente le indennità dei lavoratori domestici (D.L. 663/1979 art. 1 c. 6): la famiglia non le anticipa. `insured_absence.inps_pays_directly` sottrae i giorni di maternità, i dieci giorni del padre e il congedo per violenza di genere senza indennità sul cedolino né richiesta di `rmgg` o paga base. Restano i ratei di ferie, tredicesima e TFR dei giorni lavorati (artt. 21 e 25).

| Congedo | Cedolino | Ratei |
|---|---|---|
| Maternità, dieci giorni del padre, violenza di genere | Giorni sottratti; paga INPS | Interi |
| Fino a quattro mesi dopo la maternità (art. 25 c. 7) | Giorni sottratti | Nessuno, nemmeno TFR |
| Infortunio | Tre giorni pagati interamente, poi INAIL | Tredicesima per 10, 45 o 180 giorni secondo anzianità (artt. 29 e 39 c. 3) |

Il congedo parentale di legge non si applica al lavoro domestico (D.Lgs. 151/2001 art. 62). `ParentalLeaveEvent` rappresenta l'aspettativa non pagata dell'art. 25 c. 7. Il motore non controlla né il limite di quattro mesi né la continuità con la maternità.

La malattia matura tredicesima durante il comporto: 10, 45 o 180 giorni secondo anzianità, più metà della durata in caso oncologico (artt. 27 e 39 c. 3). Con un anno di servizio e malattia dal 1 marzo al 30 giugno restano nove dodicesimi.

L'art. 39 c. 3 riconosce la tredicesima durante maternità e infortunio «per la parte non liquidata dagli enti preposti», senza quantificare la detrazione. Il motore paga i ratei interi. Un'altra lettura sottrae la quota nell'indennità INPS: cinque mesi di maternità per CS convivente a 54 ore danno qui 580,68 €, contro circa 134,28 €. La quota INAIL non è nota.

## Preavviso { #notice }

L'art. 40 lega i giorni a ore settimanali e anzianità. Considera anche questi casi:

- `NoticeIndemnityEvent.maternity_leave_ended_on` raddoppia il preavviso di licenziamento comunicato entro 30 giorni dalla fine del congedo (c. 2).
- `Employment.service_lodging` indica l'alloggio autonomo del datore: 30 giorni fino a un anno di servizio, 60 dopo (c. 3). Chi si dimette li deve interi; se il cedolino li trattiene, `notice_housed_resignation_reading` mostra quanto varrebbe dimezzarli.
- Il ruolo `first_hire_other_region` in `Employment.roles` dà tre giorni per il licenziamento in prova (art. 12 c. 4).
- Con `naspi_case` `PROTECTED_MATERNITY` le dimissioni non richiedono preavviso (art. 25 c. 5) e danno l'indennità di licenziamento: 754,89 € per 15 giorni di C super. L'art. 25 c. 1 richiama la tutela del D.Lgs. 151/2001 art. 55 c. 1; per il padre serve prima il congedo di paternità (art. 55 c. 2). È una lettura controversa: l'art. 25 c. 1 dice «con le limitazioni ivi indicate» e l'art. 62 non cita l'art. 55 per i domestici. L'altra lettura non deve nulla. `notice_protected_resignation_reading` indica entrambi gli importi.

## Lavoro ripartito { #a-shared-job }

Due persone possono dividere un posto (art. 8). Per la paga mensile del convivente passa `SharedWeeklyHours(value, job_hours)` come `weekly_hours`: ciascuno riceve la quota delle ore. B a 30 delle 54 ore del posto prende 546,20 € mensili senza indicare il tempo pieno; B super dell'art. 14 c. 2 a 15 di 30 prende 368,70 €. Per il non convivente pagato a ore basta `WeeklyHours`.

Il motore non sa chi dei due conviva. Per vitto e alloggio applica queste letture:

| Posto | Valore applicato | Tredicesima e TFR mensile | Altra lettura |
|---|---|---|---|
| B, 30 su 54 | 199,80 € interi a ciascuno | 746,00 € e 55,26 € | Proporzionato alle ore: 657,20 € e 48,68 € |
| B super art. 14 c. 2, 15 su 30 | Proporzionato alle ore | 468,60 € e 34,71 € | Intero se convivono entrambi: 568,50 € e 42,11 € |

Chi non convive non riceve quel valore.

## Assistenza notturna e sostituti nei riposi { #night-care-and-relief-carers }

I file convivente e non convivente includono anche:

| Livelli | Attività | Tabella | `weekly_hours` |
|---|---|---|---|
| `BS_NOTTE`, `CS_NOTTE`, `DS_NOTTE` | Assistenza fra 20 e 8 (art. 10) | D, mensile | 48 |
| `PRESENZA_NOTTE` | Presenza fra 21 e 8 (art. 11) | E, mensile | 30 |
| `CS_RIPOSI`, `DS_RIPOSI` | Sostituzione nei riposi degli assistenti a tempo pieno (art. 14 c. 9) | G, oraria | Ore lavorate |

D ed E pagano un importo mensile indipendente dalle ore. Indica le ore convenzionali: otto o cinque al giorno su sei giorni (artt. 10 c. 3 e 11 c. 3). Oltre il limite ottieni `InvalidInputError`; sotto cambia solo la paga oraria. La maggiorazione notturna del 20% non si applica a questi lavoratori (art. 14 c. 6). Al non convivente di assistenza notturna spettano colazione, cena e posto per dormire, inclusi in tredicesima e TFR come per il convivente.

Per il lavoro aggiuntivo durante la presenza notturna non usare `OvertimeEvent`: il motore lo rifiuta per `PRESENZA_NOTTE` (art. 11 c. 2). Passa `PresenceWorkEvent` con ore giornaliere, ore fra 22 e 6 e livello delle mansioni. Si aggiunge alla Tabella E e al TFR (art. 41 c. 1: «sull'ammontare delle retribuzioni percepite nell'anno»).

| Due ore di B super | Paga |
|---|---|
| Fuori dalle 22 alle 6 | 2 × 7,45 € della Tabella C = 14,90 € |
| Fra le 22 e le 6 | Maggiorazione 20% (art. 14 c. 6) = 17,88 € |
| Domenica o festivo (`rest_day_or_holiday`) | Solo maggiorazione 60% (artt. 13 c. 4 e 16 c. 3) = 23,84 € |

Il testo non specifica la maggiorazione per queste mansioni. Il motore applica il 20%, lettura favorevole al lavoratore; `presence_work_night_premium` indica entrambi gli importi. Aggiungi le ore a `contributable_hours`: le cinque ore giornaliere della presenza non le comprendono (art. 11 c. 3). Il riposo non pagato il giorno dopo una domenica lavorata non cambia gli importi e non è gestito.

## Festività del lavoratore a ore { #holidays-of-the-hourly-worker }

Il lavoratore a ore riceve ogni festività, anche in un giorno non lavorato, per un sesto delle ore settimanali (art. 16 c. 2). La paga mensile contiene già le festività nei giorni lavorati. Una festività dal lunedì al sabato senza ore in `Employment.work_pattern` aggiunge 1/26 della paga mensile: B super dal lunedì al venerdì riceve 49,67 € in più per sabato 25 aprile 2026. Senza le ore di ciascun giorno non aggiunge nulla e segnala `holiday_weekdays_unknown`.

## Trasferimento { #transfer }

`TravelAllowanceEvent` con `relocation` paga il 20% della retribuzione globale dei primi 15 giorni nel nuovo comune (art. 32 c. 2): 125,32 € per B super convivente. Indica tutto il trasferimento in un solo evento. Il rimborso delle spese di viaggio e trasporto (c. 3) non è retribuzione e non viene calcolato.

## Nessuna trattenuta fiscale in busta paga { #no-withholding-on-the-payslip }

Una famiglia privata non è sostituto d'imposta. L'art. 23 c. 1 DPR 600/1973, valido fino al 31 dicembre 2026, e dal 1 gennaio 2027 l'art. 33 c. 1 del testo unico D.Lgs. 33/2025 (art. 243, modificato dal D.L. 200/2025 art. 4) elencano enti, società, imprese individuali, professionisti e condomìni, non la famiglia. Quindi il cedolino domestico non applica:

| Voce | Fonte |
|---|---|
| Trattenuta IRPEF e conguaglio | art. 23 c. 1-3 DPR 600/1973 |
| Addizionale regionale | D.Lgs. 446/1997 art. 50 c. 4 |
| Addizionale comunale | D.Lgs. 360/1998 art. 1 c. 5 |
| Trattamento integrativo | D.L. 3/2020 art. 1 c. 3 |
| Somma esente e ulteriore detrazione | L. 207/2024 art. 1 c. 7 |
| Tassazione separata del TFR | art. 23 c. 2 lett. d DPR 600/1973 |
| Imposta del 17% sulla rivalutazione TFR | D.Lgs. 47/2000 art. 11 c. 4 |

Il netto è il lordo meno INPS lavoratore, quota Cas.Sa.Colf e altre trattenute non fiscali, come assenze non pagate. Esempio: A convivente, settembre 2026, 40 ore settimanali, 173 contributive: lordo 908,10 €, INPS 173 × 0,31 € = 53,63 €, Cas.Sa.Colf 173 × 0,02 € = 3,46 €, netto 851,01 €.

Il lavoratore regola il 17% sulla rivalutazione nella dichiarazione (art. 11 c. 4). B super convivente, fondo di 1.000,00 €, rapporto chiuso il 31 gennaio 2026: riceve per intero la rivalutazione di 3,63 €; gli 0,62 € del 17% compaiono solo come informazione in `tfr_revaluation`, campo `worker_substitute_tax`. Il motore non calcola il 17% degli anni precedenti né la tassazione separata.

Nel settore fiscale `lavoro-domestico`, `CCNLMeta.withholding_agent` è false. Nel periodo:

- `tax_computation` è vuoto, senza componenti, trattenute o crediti; il registro non contiene `ordinary_tax`, `surtax`, `substitute_tax` o `credits`.
- Ogni funzione saltata (`irpef`, `family_deductions`, `ulteriore_detrazione_lavoro`, `trattamento_integrativo`, `somma_esente`, `addizionale_regionale`, `addizionale_comunale`) registra una `CalculationDecision` finale con motivo `not_withholding_agent`, importo 0, articolo come fonte e traccia `not_applicable`.
- Un PdR o una voce con regime sostitutivo resta reddito ordinario; la decisione indica `not_withholding_agent` e nessuna imposta sostitutiva.
- La verifica `non_agent_untaxed` esclude imposte e crediti e controlla che il netto non superi il lordo.
- Uno stato iniziale con recupero crediti, trattenute insufficienti oppure IRPEF o addizionali già trattenute genera `InvalidInputError`: la famiglia non può averle prodotte.

Il reddito imponibile resta in `state.cash.earnings.taxable`, perché il lavoratore lo dichiara.

**Riferimenti API:** [`Employment`, `PeriodFacts`](../api/italian_payroll_engine.md), [`PeriodResult`](../api/italian_payroll_engine.md)
