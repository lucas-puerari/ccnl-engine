# Malattia: base INPS ed episodi { #sickness-inps-base-and-episodes }

Per l'assegno di sede dichiarato come elemento individuale `overseas_site`, la malattia conserva l'importo nei primi 45 giorni dell'episodio e ne sottrae un trentesimo per ogni giorno dal 46° al 60°.

Usa questa pagina per controllare la base giornaliera INPS, calcolata dalla paga del mese precedente, e il conteggio di più malattie. Per eventi, fasce e integrazione del datore leggi [Regole di lavoro](work-rules-sick-pay.md#sickness).

`EntryPay.comporto` limita i giorni di malattia cumulati dall'assunzione per il reinserimento permanente; serve `EmploymentPeriod.started_on` e oltre il limite vale il normale trattamento dopo il comporto.

## Giorni e riposo settimanale { #days-and-weekly-rest }

La quota giornaliera di malattia, come quella delle altre assenze, esclude il riposo `Employment.weekly_rest_day` (domenica per default). Se riposi in un altro giorno, la domenica conta. Una festività sul riposo segue la regola festiva di malattia o infortunio, salvo che sia già pagata dalla quota festività.

## Base giornaliera INPS { #inps-daily-base }

La RMGG, retribuzione media globale giornaliera, determina l'indennità INPS. Usa il mese subito precedente la malattia (circolare INPS 134368 A.G.O. 14 del 28 gennaio 1981, punto 11; circolare 55 del 4 aprile 2024, Allegato 1). I punti 7.2.1 e 7.2.2, consultati nella riproduzione di proia.it perché INPS pubblica la circolare senza quell'allegato, distinguono i giorni indennizzati: per l'operaio feriali, incluso il sabato della settimana corta, esclusi domeniche e festività nazionali; per impiegato e lavoratore dello spettacolo tutti tranne le festività di domenica. Parlano di domenica, non di altro riposo: per INPS vale anche se riposi altrove. Senza base dichiarata il motore usa invece i giorni pagabili del CCNL. Le festività nazionali seguono la L. 260/1949 modificata (`knowledge/calendar/holiday/national.json`: 4 ottobre dal 2026).

Passa `SicknessEpisode.inps_base` (`InpsSicknessBase`) con i dati del mese precedente: retribuzione teorica UniEmens, giorni lavorati o pagati, altre somme ricorrenti dell'anno e paga mensile piena se il mese era incompleto. Il motore aggiunge la quota mensile delle mensilità aggiuntive del CCNL vigente in quel mese, calcolata sulla paga piena.

| Lavoratore | RMGG |
|---|---|
| Impiegato, quadro, dirigente (punto 11.2) | (paga + quota) / 30 |
| Impiegato con mese incompleto (punto 11.2 d-f) | paga / giorni lavorati o pagati, incluse domeniche e festività pagate, + quota / 30 |
| Operaio (punto 11.3) | paga / giorni lavorati o pagati + quota / 25 |
| Spettacolo (circolare INPS 132/2021 par. 2.4; `SpettacoloSicknessBase`) | paga degli ultimi 40 contributi giornalieri, 13ª mensilità e premi inclusi, divisa per il loro numero; massimo 100 EUR per tempo determinato |

La base resta fissa per l'episodio: una variazione della paga cambia trattenuta e integrazione CCNL, non la quota INPS. Una ricaduta senza base propria eredita quella dell'episodio precedente. La decisione `sickness` la registra in `inps_daily_base`.

Se manca una base utilizzabile, il motore usa temporaneamente la quota giornaliera CCNL per INPS. `sickness_inps_base_unknown` blocca il pagamento come `missing_fact` su `inps_base`. Succede se manca la base nella catena di ricadute, mancano i giorni dell'operaio, la paga piena dell'impiegato con mese incompleto, la categoria, oppure gli ultimi contributi giornalieri dello spettacolo. Limite aperto: senza regola CCNL di cumulo, fasce e comporto seguono la sola catena di ricadute, non la finestra fra episodi (`sickness_cumulation_window`).

## Mesi di una fascia { #months-of-a-tier }

Un mese di fascia vale 30 giorni. Con `calendar_months`, la malattia continuativa segue i mesi del calendario dal primo giorno (Aziende termali art. 44: «fino a sei mesi», da 181 a 184 giorni). La ricaduta e l'episodio precedente si sommano invece in mesi da 30 giorni.

## Malattie cumulate fra episodi { #sickness-counted-over-several-episodes }

`work_rules.sickness_rules.cumulation` descrive i CCNL che sommano più episodi. Per Metalmeccanici Federmeccanica (Sez. Quarta Titolo VI Art. 2):

| Anzianità | Paga intera | Poi | Comporto breve |
|---|---|---|---|
| Fino a 3 anni | Primi 122 giorni della catena | 80% | 183 giorni |
| Da 3 a 6 anni | Primi 153 giorni | 80% | 274 giorni |
| Oltre 6 anni | Primi 214 giorni | 80% | 365 giorni |

La catena somma episodi consecutivi; riparte dopo almeno 61 giorni di calendario di lavoro. Il comporto somma i giorni malati nei tre anni che terminano nel giorno considerato. Oltre il limite il giorno è escluso con problema `incomplete`: comporto prolungato e giorni aggiuntivi per disabilità certificata non sono modellati. Dalla quarta assenza breve (massimo 5 giorni) nell'anno solare i primi tre giorni sono pagati al 66%, dalla quinta al 50%, salvo esenzione CCNL (`SicknessEpisode.short_absence_exempt`). La fascia di anzianità si fissa al primo giorno dell'episodio.

Una fascia può usare mesi di calendario per una sola malattia, ricadute incluse: `full_pay_months` termina la paga intera, `comporto_months` il comporto (Commercio), `treatment_months` l'ultima fase di conservazione del posto in giorni (Logistica art. 63 A: 3 e 5 mesi di paga, 245 giorni di comporto). Un'altra malattia nella finestra riporta i giorni nel conteggio.

La fascia può avere una finestra propria (`window_months`: Logistica Confetra art. 63, 24 mesi fino a 5 anni di anzianità, 30 oltre). Oltre i giorni di paga intera applica `steps` per giorno conteggiato: i comparti PA pagano 90% per 3 mesi e 50% nei successivi 6. Fuori dagli scaglioni usa `reduced_integration_rate`. Senza `reset_after_days` non c'è catena: i giorni di paga piena seguono la stessa finestra del comporto.

Il lavoro domestico (Art. 27 cc. 4-7) paga entro il comporto il 50% fino al terzo giorno e il 100% dal quarto, per massimo 8, 10 o 15 giorni complessivi nell'anno secondo anzianità; conserva il posto per 10, 45 o 180 giorni nei 365 dall'evento. Commercio (art. 190) conserva il posto per 180 giorni «in un anno solare»: i 365 giorni fino al giorno malato (Cass. 5288/2023, punto 29), non l'anno dal 1 gennaio. Chiede i giorni dell'anno prima solo se, sommati ai noti, possono superare 180. Il part time verticale conta i giorni concordati negli stessi 365 (art. 89).

Un fatto ignoto blocca con problema `provisional` solo se può cambiare un giorno pagato:

| Problema | Quando | Come risolvere |
|---|---|---|
| `sickness_history_unknown` | I giorni prima dello storico possono superare una soglia | `OpeningBalances.sickness_known_from` (data di assunzione se l'import è completo) o `Employment.employment_period` |
| `sickness_seniority_unknown` | Si supera la prima fascia | `Employment.seniority` |
| `sickness_short_absence_exemption_unknown` | Un'assenza breve potrebbe subire la riduzione | `SicknessEpisode.short_absence_exempt` |
| `sickness_fixed_term_prior_work_unknown` | Mancano i giorni già lavorati nel tempo determinato | `SicknessEpisode.prior_worked_days` |

Per una malattia di un contratto a termine con fasce proporzionali, indica `SicknessEpisode.prior_worked_days`: senza questo dato il cedolino paga solo i giorni minimi certi e segnala la quota ancora incerta.
| `sickness_seniority_band_changes` | La fascia cambia durante i giorni pagati | Non modellato |
| `sickness_hospital_stays_unknown` | Giorno ridotto con ricovero lungo pagato intero (Federmeccanica: oltre 10 giorni consecutivi, fino a 61); o giorno oltre comporto se i ricoveri ne sono esclusi ma pagati normalmente (Unionchimica) | `SicknessEpisode.hospital_stays` di ogni malattia contata |
| `sickness_dependants_unknown` (avviso, non blocca) | INPS paga un giorno di ricovero | `SicknessEpisode.has_dependants` |
| `inps_seasonal_payer_unknown` (avviso, non blocca) | Stagionale con clausola CCNL non letta, o contratto ignoto con pagamento INPS | `FixedTerm.peak_period`, oppure non modellato |
| `sickness_hospital_stay_not_modelled` | Giorno ridotto con regola ricovero assente dal bundle, salvo testo letto senza clausola (`no_hospital_clause`) | Non modellato |
| `sickness_serious_illness_unknown` | Giorno ridotto con malattia grave: Logistica art. 63, 18 mesi interi fuori comporto; Concia art. 60 B, comporto più lungo di 2, 3 o 4 mesi | `SicknessEpisode.serious_illness` |
| `sickness_fixed_term_proportion` | Tempo determinato con periodi proporzionati ma clausola assente dal bundle | Non modellato |
| `sickness_contract_months_unknown` | Tempo determinato Federmeccanica proporzionato direttamente (fino a 24 mesi, oltre 24), superati i giorni di un contratto di un mese | `FixedTerm.planned_months` |

Un import senza `sickness_known_from` contiene solo la malattia dall'1 gennaio del suo anno fiscale; lo stato concatenato del motore conserva tutti i giorni dall'assunzione.

## Cottimo nei giorni di assenza { #piecework-of-the-days-away }

Federmeccanica (pp. 156 e 160) e Confapi (pp. 133 e 138) integrano malattia e infortunio fino a quanto il lavoratore avrebbe preso lavorando; per maternità garantiscono l'intera paga globale. Includono quindi il cottimo. Passa `PeriodFacts.piecework_hourly_average`, media oraria del trimestre precedente (la finestra delle ferie), 0 se assente. Se il CCNL esclude il cottimo dal TFR (Chimica affini PMI art. 63), la media entra solo nella paga.

| Caso | Calcolo |
|---|---|
| Ore di assenza al giorno | Ore previste da `WorkPattern.weekday_hours`, altrimenti ore settimanali su cinque giorni da lunedì o sui sei di `full_time_week_days`; riposo `weekly_rest_day` |
| Festività feriale | Ore di quel giorno (L. 260/1949 art. 5: «sulla media oraria») |
| Mese intero | 173 ore, indipendentemente dai giorni lavorativi, proporzionate nel part time |
| Frazione di mese | Ore dei giorni, massimo 173 |
| Fascia ridotta | Media alla percentuale della fascia |
| Paternità obbligatoria e congedo per violenza di genere pagati INPS | Solo base TFR |
| Congedo per violenza di genere aggiunto dal CCNL | Anche paga ordinaria: «retribuito», senza altra base indicata |
| Oltre comporto | Base TFR con paga fissa; una lettura restrittiva limita il periodo al comporto |

Cinque giorni a 1,50 € valgono 60,00 €. Calcolando invece i giorni su 26 come per la paga fissa si ottengono 49,90 €. Senza media per un cottimista (ruolo `cottimista` o cottimo nel mese), `piecework_hourly_average_unknown` avvisa senza bloccare. `PieceworkEvent` con garanzia `"average"` usa la stessa media per le ferie: il motore rifiuta una media diversa o ore datate in un giorno di assenza, che le conterebbero due volte. Non distingue dalle ferie le ore di assenza datate altrove. Il giorno dell'infortunio conta come lavorato: indica nell'evento di quella data le ore perse, dovute a paga intera. Per matrimonio e permessi indica le ore negli eventi: il motore non aggiunge da solo la media.
