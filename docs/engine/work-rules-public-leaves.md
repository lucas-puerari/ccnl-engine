# Congedi del dipendente pubblico { #leaves-of-a-public-employee }

Usa queste regole per i congedi pagati dalla pubblica amministrazione. Il motore sottrae i giorni di assenza e ripristina la quota di paga dovuta. Torna agli [eventi di assenza e cessazione](work-rules-events.md).

L'amministrazione paga maternità, congedo parentale e permessi senza chiedere indennità INPS (D.Lgs. 151/2001 art. 2 c. 2). `work_rules.insured_absence.employer_paid` contiene una clausola per maternità, paternità, congedo parentale, malattia del figlio, violenza di genere, L. 104/1992, matrimonio (quindici giorni consecutivi) e dieci ore annue della L. 106/2025. Il motore paga interamente queste ultime: è una sua lettura; tu tieni il conteggio annuo. I riposi giornalieri del primo anno contano come ore lavorate per la paga (art. 39 c. 2).

| Congedo | Paga | Pensione | TFS o TFR | Fondo credito e assicurazione vita |
|---|---|---|---|---|
| Interamente pagato | Quota della clausola, 100% | Sulla paga corrisposta | Intero | Intero |
| Parentale dopo i primi giorni | 80% o 30% (art. 34) | Sulla paga corrisposta | Sulla paga intera | Sulla paga intera |
| Parentale o malattia del figlio senza paga | Nessuna | Nessuna | Nessuno | Sulla paga intera |
| Straordinario (art. 42 c. 5) | Ultima paga fissa, entro il massimale | Sulla paga corrisposta | Nessuno | Sulla paga corrisposta |

Un giorno senza paga esce dalla base TFS e TFR: il messaggio INPS 2968/2020 mantiene i soli giorni a paga ridotta; il resto è la lettura del motore. Se manca una clausola sulla trattenuta del giorno, `public_leave_day_unsettled` avvisa. I primi giorni di congedo parentale consumano i mesi all'80%.

Il congedo straordinario è fissato dalla legge e non richiede una clausola. L'ultima paga include il rateo della 13ª; il massimale è il totale annuo meno i contributi pensionistici dell'amministrazione (`extraordinary_leave.yearly_totals`). Per la malattia del figlio passa in `AbsenceEvent` con causa `child_sickness` sia `child_born_on` sia `child_paid_days_before`: se manca uno dei due dati, ciascuno è un `missing_fact`. Il congedo per violenza dura 90 giorni lavorativi, oppure il `max_days` della clausola, 120 in Istruzione e Ricerca.

Le giornate all'80% o al 30% si calcolano sulla paga fissa. Se `parental_base_pay` è maggiore, `public_leave_statutory_floor` mostra la possibile differenza dell'indennità di legge. Senza clausola il motore non registra paga e segnala `incomplete` con `public_leave_clause_unread`: accade per congedo parentale e malattia del figlio nelle Forze di polizia.

Per il congedo parentale a ore, `parental_hourly.daily_quota_hours` valorizza ogni giorno convenzionale con la quota giornaliera quando il contratto stabilisce sei ore per giorno, senza usare il rateo della tredicesima dello straordinario.

Per le ore di congedo serve la base oraria contrattuale. Se sono pagate interamente, non cambiano la paga mensile: anche senza base verificata il periodo resta pagabile, non registra una voce, avvisa con `public_leave_hours_paid_whole` e indica `hours_not_priced` anziché un importo. Le ore pagate solo in parte o non pagate bloccano il periodo (`parental_hours_underived` e casi analoghi).
