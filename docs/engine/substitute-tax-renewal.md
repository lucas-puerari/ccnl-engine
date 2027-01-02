# Imposta sostitutiva sugli aumenti da rinnovo

Vuoi tassare un aumento dovuto a un rinnovo del CCNL? Dichiara la data della firma se lo paghi come voce separata. Qui il lavoratore è nel settore privato e ha dichiarato 20.000 € di reddito da lavoro nel 2025.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput, PeriodFacts,
)
from italian_payroll_engine.inputs import Permanent, EmployerActivity, EmploymentSector, PriorYearTaxFacts
from italian_payroll_engine.events import BonusEvent
result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="commercio-confcommercio", level_code="4", contract_type=Permanent(),
            sector=EmploymentSector.PRIVATE,
        ),
        employer=EmployerProfile(headcount=Headcount(50), activity=EmployerActivity.OTHER),
        prior_year=PriorYearTaxFacts(employment_income=Decimal(20_000)),
        facts=PeriodFacts(events=(BonusEvent(
            date(2026, 3, 10), Decimal(2000), kind="contract_renewal",
            agreement_signed_on=date(2025, 3, 1),
        ),)),
    )
)
for decision in result.decisions:
    if decision.capability == "rinnovo_substitute_tax" and decision.reason_code == "requirements_met":
        print(decision.inputs["eligible_amount"], decision.amount)
```

Risultato:

```text
2000 100.00
```

## Incrementi da rinnovo contrattuale { #contract-renewal-increments-rinnovo }

L'art. 1 c. 7 L. 199/2025 tassa al 5%, anziché con IRPEF e addizionali, gli incrementi pagati nel 2026 per rinnovi CCNL firmati dal 1° gennaio 2024 al 31 dicembre 2026. Si applica ai dipendenti privati con reddito da lavoro dipendente 2025 non superiore a 33.000 €, salvo rinuncia scritta. Non c'è limite annuo.

Passa il rinnovo come `BonusEvent`, con `kind="contract_renewal"` e data di firma in `agreement_signed_on`. Le date limite sono incluse.

`agreement_signed_on` è ammesso solo per un rinnovo contrattuale.

### Incrementi nel minimo { #increments-paid-inside-the-minimo }

Di solito il rinnovo aumenta il minimo tabellare mensile, non una voce separata. Il motore tassa al 5% l'incremento del minimo se il CCNL indica rinnovo e tabella precedente. Se mancano, non può misurarlo: non applica il 5% sul minimo e decide solo in base ai dati del lavoratore, come nella tabella sotto.

Il motore valuta il minimo nelle esecuzioni 2026 di un sostituto d'imposta, se il livello ha una tabella con data nella finestra di firma, non successiva alla competenza. Se il CCNL elenca i rinnovi in `parameters.renewals` (data di firma, prima tranche, fonte citata), serve anche che sia partito un rinnovo firmato nella finestra. Fino ad allora le tabelle, anche se datate nella finestra, non bastano: gli adeguamenti IPCA di Metalmeccanico di giugno 2024 e 2025 non sono rinnovi.

La decisione `rinnovo_substitute_tax` indica `paid_in="minimum"` e in `table_from` la prima data tabellare nella finestra.

La circolare Agenzia delle Entrate 2/E del 24 febbraio 2026, par. 1, misura l'incremento rispetto alla tabella precedente al rinnovo. Comprende ogni tranche pagata nel 2026 di rinnovi firmati nel 2024-2026, anche tranche iniziate nel 2024 o 2025: paga diretta per dodici mesi, 13ª e 14ª, ma non scatti di anzianità.

Il motore sottrae al minimo a tempo pieno della data dell'esecuzione quello in vigore il giorno prima della prima tranche del primo rinnovo ammesso. Riproporziona come il minimo (tempo parziale, frazioni di periodo, mensilità aggiuntive). Come per l'evento, tassa l'incremento lordo. La circolare non cita le ferie godute: il motore mantiene il 5% sull’incremento.

Con assenze, tassa al 5% solo la quota di paga a carico del datore. La circolare include «le assenze, per la sola parte integrata dal datore di lavoro, che danno diritto alla conservazione del posto di lavoro (malattia, maternità/paternità, infortunio)»:

- i giorni non pagati riducono l'incremento; senza paga non ce n'è;
- l'indennità INPS o INAIL non restituisce alcuna quota, anche se anticipata;
- l'integrazione e la carenza pagate dal datore restituiscono la quota corrispondente; ferie, permessi e festività interamente pagati non la perdono;
- dalla tredicesima o quattordicesima esclude la parte già pagata da INPS o INAIL;
- la quota non supera mai l'imponibile dell'esecuzione.

Nessuna fonte dice quali euro dell'integrazione sono incremento. Il motore lo distribuisce in proporzione: un'integrazione pari a un decimo della paga giornaliera contiene un decimo dell'incremento. Un'altra lettura include tutto l'incremento nell'integrazione, perché l'ente paga sulla retribuzione precedente. La decisione conserva l'incremento mensile in `increment` e la quota tassata in `eligible_amount`.

Per chi è pagato a ore non si sottraggono giorni: l'integrazione del datore aggiunge la propria quota di incremento a quella delle ore lavorate, in proporzione alla paga mensile di riferimento. Il motore valuta anche un mese senza ore lavorate ma con integrazione.

| Dati e situazione | Decisione | Effetto |
|---|---|---|
| Esclusione certa: settore pubblico, reddito 2025 sopra 33.000 €, rinuncia scritta | `final`, per esempio `prior_income_above_ceiling` | Nessuno. |
| Settore o reddito 2025 ignoto | `provisional`, per esempio `prior_income_unknown` | Una segnalazione `rinnovo_eligibility_unknown` per dato mancante; blocco `missing_fact` per `sector` o `employment_income`. |
| Requisiti rispettati; rinnovo e tabella precedente nel bundle | `final`, `renewal_increment_in_minimum_taxed`, imposta sostitutiva; `increment`, `eligible_amount`, `pre_renewal_minimum`; fonte circolare 2/E | Esclude l'incremento dall'imponibile IRPEF ordinario e registra il 5% come `substitute_tax` (codice tributo del regime). |
| Requisiti rispettati; CCNL senza rinnovo elencato o senza tabella precedente | `provisional`, `renewal_increment_in_minimum_unquantified` | Segnalazione `rinnovo_minimum_increment_unquantified` e blocco `calculation_issue`: l'IRPEF ordinaria sull'intero minimo potrebbe essere troppo alta. |

L'incremento esce dal reddito complessivo ma conta ancora per il trattamento integrativo: vedi [Paga a imposta sostitutiva](tax-credits.md#pay-under-a-substitute-tax). Chi deve poca o nessuna IRPEF può pagare di più con il 5%: il motore lo applica fino alla rinuncia in `waived_regimes`.

Un rinnovo firmato prima della finestra non ottiene né imposta né segnalazione. Se la prima tranche precede la firma, o paga anche una tranche del rinnovo precedente, il file indica il minimo anteriore in `minimum_before` o, per sottosettori con tabella propria, `minimum_before_by_subsector`.

Il rinnovo può aumentare voci fuori dal minimo, elencate in `allowances` con clausola e interpretazione della circolare 2/E/2026:

- una voce **creata** dal rinnovo (`created`, l'EPA di Logistica) è tutta incremento;
- una voce **calcolata sul minimo** contiene la quota di incremento della sua base. Per l'indennità di cassa di Commercio, pari al 5% del minimo, al livello 4 da novembre 2026 la voce è 64,62 €, di cui 8,50 € incremento. La circolare non tratta questo caso; un'altra lettura tassa gli 8,50 € con IRPEF ordinaria.

La quota segue le mensilità della voce: l'indennità di cassa Autoscuole non è pagata nelle mensilità aggiuntive, quindi non incrementa la tredicesima. Restano fuori gli scatti, la paga per lavoro extra e le una tantum. La decisione indica la quota fuori dal minimo in `allowance_increment`. Se nessuna tabella del minimo cade nella finestra, per esempio Farmacie private con ultima tabella 2021, l'esecuzione non decide sul minimo.

Se il resto della paga è basso, vedi [Limite dell’imponibile disponibile](substitute-tax-regimes.md#pay-taxed-apart-in-a-month-with-little-other-pay).
