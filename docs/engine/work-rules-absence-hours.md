# Ore di assenza e cambio di orario { #hours-of-absence-and-a-change-of-hours }

Usa questa pagina per calcolare la trattenuta delle ore di assenza. Più assenze nello stesso giorno possono condividere il limite della quota giornaliera. Torna a [assenze non retribuite e paga del mese](work-rules-unpaid.md#unpaid-absences-and-the-pay-of-the-month).

## Un'ora, senza superare il giorno { #one-hour-and-no-more-than-the-day }

Se passi ore in `AbsenceEvent` ma non `working_days`, il motore usa la quota oraria, cioè la paga di un'ora. Se vale il limite giornaliero, somma le assenze della stessa data e non trattiene più della paga di un giorno.

Turismo, 4° livello, aprile 2026: 1.726,79 € al mese, divisore 1/172. Un'ora costa 10,04 €, tre 30,12 €. Otto ore costerebbero 80,32 €, ma la trattenuta si ferma a 1/26, cioè 66,42 €, anche con più eventi. Per il part time il limite è 1/26 della sua paga.

Nessuna clausola fissa il limite: è la lettura del motore, favorevole al lavoratore. `work_rules.absence_rules` specifica in `hours` come si trattiene:

| `hours` | Trattenuta per ora | Dove |
|---|---|---|
| `up_to_day` | Quota oraria, entro la quota del giorno | Commercio, Turismo, Logistica e molti file |
| `each_hour` | Quota oraria senza limite giornaliero | Cooperative sociali art. 41: paga delle ore perse |
| Assente, `absence_rules` verificata | Quota oraria entro il giorno | Clausola letta solo per il giorno |
| Assente, `absence_rules` per analogia | Quota oraria senza limite; avviso `absence_hour_without_clause` | Clausola sulle assenze non letta |

- `each_hour_reasons` elenca le cause da pagare ora per ora anche con `up_to_day`: sciopero inferiore a un giorno in Funzioni centrali, Funzioni locali e Sanità.
- L'avviso non blocca. Federmeccanica e Confapi indicano 1/173 per ora, non il giorno: nessun avviso o limite. Con una regola per analogia, anche per loro un giorno intero richiede `hourly_rate`.
- Se il CCNL non verifica una base oraria, passa `hourly_rate` per calcolare le ore di assenza.
- Con orario stabile nel mese, le ore di un intervallo si dividono uniformemente fra le date, togliendo un riposo ogni sette giorni (due con 1/22). Per attribuirle a date precise indica un'assenza per data.
- Passa solo le ore: `working_days=1` insieme a un'ora conta come giorno intero.

## Se cambiano le ore settimanali nel mese { #when-the-weekly-hours-change-in-the-month }

Ogni data usa livello e orario vigenti. I giorni sono contati singolarmente; le ore di un intervallo si ripartiscono in proporzione all'orario di ciascuna data. Commercio, 4° livello, dal 13 al 17 aprile 2026: da 20 a 40 ore il 16, tre quote da 34,26 € e due da 68,53 €, totale 239,84 €. Da 40 a 20 ore: 274,10 €.

Vale anche per i CCNL con trattenuta oraria. Aziende termali, stessi cinque giorni, da livello 3 e 20 ore a livello 5 e 40 ore: dodici ore a 9,70 €, sedici a 8,45 €, totale 251,60 €. Prima di un passaggio da 40 a 20 ore: 300,47 €.

## Sospensione cautelare penale { #criminal-case-suspension }

Per la sospensione cautelare penale usa `AbsenceEvent` con `reason="criminal_case_suspension"`, `event_date`, `end_date` e le ore del periodo: il CCNL paga metà tabellare e l'anzianità individuale intera. Indica l'importo mensile di RIA (retribuzione individuale di anzianità) eventualmente dovuta in `ria_monthly`; se manca, il motore segnala la quota non conosciuta. L'assegno familiare spettante si paga con `BonusEvent(kind="family_allowance", amount=...)`, mentre il conguaglio dopo la sentenza si dichiara come `ArrearsEvent` dell'importo accertato.
