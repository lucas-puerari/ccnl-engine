# Componenti della paga

Vuoi capire da dove viene la paga base? Parti dal livello del contratto collettivo (CCNL) e dal mese di lavoro. Nell’esempio il motore legge il minimo del livello C3 a marzo 2026. Non è il netto né il costo del datore.

```python
from datetime import date
from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(PeriodInput(
    run=PayrollRun.regular(year=2026, month=3),
    payment_date=date(2026, 3, 27),
    employment=Employment(
        ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
    ),
    employer=EmployerProfile(headcount=Headcount(50)),
    facts=PeriodFacts(),
))
for item in result.pay_items:
    if item.kind == "base_salary_earning":
        print(item.amount)
```

Risultato:

```text
2158.26
```

## Livello e categoria { #1-job-levels-livelli-di-inquadramento }

Assegna il livello di inquadramento in base alle mansioni e alle responsabilità. Salire di livello aumenta il minimo. La categoria (operaio, impiegato, quadro o dirigente) può cambiare contributi e trattamento di alcune voci.

## Minimo tabellare { #2-base-salary-minimo-tabellare }

Il contratto individuale non può ridurre il minimo fissato dal CCNL. Il motore sceglie la tabella valida per la data di competenza, cioè il periodo a cui si riferisce la paga. La data di pagamento può essere diversa. Trovi importi e decorrenze nelle [pagine dei contratti](../contracts/index.md).

## Indennità storiche { #3-historical-allowances-indennità-storiche }

La contingenza adeguava la paga al costo della vita. La legge sull’adeguamento automatico è stata prorogata fino al 31 dicembre 1991 (L. 191/1990 art. 1). Oggi è un importo fisso: diversi contratti lo indicano congelato dal 1° novembre 1991. L’EDR (Elemento Distinto della Retribuzione) è una somma storica di 10,33 € mensili. Il terzo elemento dipende dal contratto. Se il CCNL ha incluso contingenza ed EDR nel minimo, il motore non le aggiunge di nuovo.

## Scatti di anzianità { #4-seniority-increments-scatti-di-anzianità }

Gli scatti aumentano la paga per anni di servizio presso l’azienda, non per età. Il CCNL fissa intervallo, importo e massimo di scatti. L’intervallo può cambiare dopo i primi scatti. Vedi [Scatti di anzianità](../engine/pay-components-seniority.md).

## Mensilità aggiuntive e paga oraria { #5-additional-months-and-hourly-divisor }

### Mensilità aggiuntive { #additional-months }

`parameters.additional_months` indica quanto spetta per un anno intero, non il numero di cedolini. Per esempio, con 13,5 mensilità equivalenti hai 12 mesi ordinari, una tredicesima intera e mezza quattordicesima: 14 cedolini e 14 scadenze previste dal calendario. Il motore non ammette una tredicesima parziale (valore strettamente tra 12 e 13).

Una **esecuzione** è il calcolo di un cedolino. Per trattenere l’IRPEF, il motore stima il reddito dell’anno sulle scadenze di pagamento (`WithholdingSchedule`), compresa la frazione di mensilità aggiuntiva. All’ultima scadenza fa il **conguaglio**, cioè il ricalcolo dell’imposta di tutto l’anno. Un rapporto più breve genera solo le esecuzioni dei mesi interessati. La mensilità aggiuntiva ha una propria esecuzione se il rapporto copre il mese in cui si paga. Le trattenute seguono i pagamenti effettivi dell’anno fiscale.

Di norma matura un dodicesimo per ogni mese utile con almeno 15 giorni utili nella finestra. Controlla [le regole di maturazione](../engine/extra-month-accrual.md) e le eccezioni del tuo CCNL. Alla cessazione il motore paga i ratei non ancora corrisposti nell’ultima esecuzione ordinaria.

### Divisore orario { #hourly-divisor-divisore-orario }

Il divisore del CCNL trasforma la paga mensile in paga oraria. Non usare il valore di un altro CCNL. Vedi [Paga oraria e maggiorazioni](../engine/work-rules-premiums.md).

## Quando cambia il rapporto

### Apprendistato { #6-apprenticeship-apprendistato-professionalizzante }

Il CCNL può ridurre la paga in percentuale o assegnare temporaneamente un livello più basso. Vedi [Apprendistato](employment-types.md#apprenticeship-apprendistato).

### Part time { #7-part-time }

Il motore proporziona minimo, scatti e gran parte delle indennità alle ore concordate. Per il trattamento degli importi individuali vedi [Elementi individuali](../engine/pay-components.md#individual-elements-superminimo-assegno-ad-personam).

### Tempo determinato { #8-fixed-term-tempo-determinato }

Il tempo determinato può cambiare i contributi del datore. Vedi [Maggiorazione ed esclusioni](employment-types.md#fixed-term-tempo-determinato).

## Contributi previdenziali { #9-social-contributions-inps }

### Contributi percentuali { #percentage-based-all-sectors-except-domestic-work }

Le aliquote del lavoratore e del datore dipendono da settore, organico e tipo di rapporto. Quando si applica, il [massimale IVS](../engine/contribution-ivs.md) limita la paga su cui si versano i contributi per la pensione (IVS: invalidità, vecchiaia e superstiti). Per i dipendenti pubblici vedi [Contributi del pubblico impiego](public-contributions.md).

### Lavoro domestico { #flat-hourly-rate-domestic-work }

I [contributi domestici](../engine/domestic-work.md) sono fissi per ora, per fascia retributiva: non si calcolano in percentuale sul lordo.

### Imponibile contributivo { #contribution-base }

L’imponibile è la cifra su cui si calcolano i contributi. La base INPS comprende le voci del lordo e gli eventi soggetti a contributi. Il bundle non ammette `contribution_relevant = false` per un’indennità fissa del contratto. Può invece escluderla dalla base TFR con `tfr_relevant = false`. L’esclusione vale anche per le basi derivate dal TFR, come previdenza complementare e fine servizio pubblico.

## Imposte { #10-irpef-and-surcharges }

### IRPEF { #irpef }

L’[IRPEF](../engine/fiscal.md), l’imposta sul reddito delle persone, usa scaglioni sull’imponibile: si parte dal lordo meno i contributi del lavoratore. Le [detrazioni e i crediti](../engine/tax-credits.md) seguono le regole dell’anno fiscale. Il trattamento integrativo non spetta automaticamente a chi è sotto 28.000 €.

### Addizionale regionale { #addizionale-regionale }

La regione o la provincia autonoma stabilisce l’imposta sul reddito per il domicilio fiscale. Vedi [Addizionali](../engine/surtax.md).

### Addizionale comunale { #addizionale-comunale }

Il comune di domicilio fiscale stabilisce la propria addizionale. Identificalo con il codice catastale.

### Eccezione per il lavoro domestico { #domestic-work-exception }

Il datore domestico non è sostituto d’imposta, cioè non trattiene e versa le imposte per il lavoratore. Non trattiene IRPEF né addizionali e non eroga trattamento integrativo, somma esente o ulteriore detrazione. Il lavoratore dichiara il reddito e paga direttamente. Vedi [Lavoro domestico](../engine/domestic-work.md).

## Trattamento di fine rapporto { #11-tfr-trattamento-di-fine-rapporto }

Il TFR è una somma accumulata durante il rapporto. La [quota TFR](../engine/pay-components-tfr.md#tfr) matura sulla retribuzione rilevante divisa per 13,5. Dove si applica, il motore sottrae dalla quota lo 0,50% già compreso nell’IVS del datore, al massimo fino ad azzerarla. Usa l’imponibile IVS, anche per voci fuori dalla base TFR.

Non lo sottrae per apprendisti, PA senza FPLD, lavoro domestico e aliquote contrattuali superiori alla quota di legge. Una quota solo arrotondata, come il 7,40% negli ortofrutticoli, non esclude la sottrazione.

Indica `Employment.tfr_treasury_fund` quando il datore deve versare la quota non destinata alla previdenza complementare al [Fondo Tesoreria](../engine/pay-components-tfr.md#fondo-tesoreria). Non dedurlo dall’organico del singolo cedolino. Vedi [Rivalutazione e imposta sul fondo](../engine/pay-components-tfr-revaluation.md) per il fondo degli anni precedenti.

## Accordi di secondo livello { #12-second-level-bargaining-contrattazione-di-secondo-livello }

Gli [accordi aziendali o territoriali](../engine/second-level.md) possono prevedere premi, maggiorazioni o welfare. Puoi distinguere la rilevanza INPS, quella TFR e la riduzione per apprendistato. Per un premio di risultato usa `BonusEvent` con `kind="productivity_bonus"` e dichiara i fatti per il [regime sostitutivo](../engine/substitute-tax-regimes.md).
