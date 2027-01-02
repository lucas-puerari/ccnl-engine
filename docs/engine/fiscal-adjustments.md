# Rettifiche fiscali nel cedolino { #rettifiche-fiscali-e-imponibili-contributivi }

Vuoi riportare nel cedolino un 730-4 o aggiungere dati al conguaglio? Il conguaglio è il saldo dell’imposta dell’anno. Nell’esempio il datore riceve il prospetto a giugno e trattiene 90 € a luglio.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput,
)
from italian_payroll_engine.inputs import (
    Form730Kind, Form730Line, Form730Settlement, Permanent,
)
result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 7),
        payment_date=date(2026, 7, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
            tax_returns=(Form730Settlement(
                date(2026, 6, 20), (Form730Line(Form730Kind.IRPEF_BALANCE, Decimal(90)),),
            ),),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
)
for decision in result.decisions:
    if decision.capability == "fiscal_adjustment":
        print(decision.amount)
```

Risultato:

```text
90
```

## Rettifiche { #adjustments }

### Liquidazione del 730-4 { #settlement-of-the-730-4-statement }

Il datore di lavoro riceve dal fisco il prospetto 730-4, l'esito della dichiarazione 730. Passa ogni prospetto in `Employment.tax_returns` come `Form730Settlement`: data di ricezione, righe `Form730Line` e numero di rate richieste, da 1 a 6.

Le righe indicano saldo IRPEF, primo e secondo acconto, addizionale regionale, saldo e acconto comunale. Un importo positivo è una trattenuta, uno negativo un rimborso. Il motore usa gli importi della dichiarazione, non li ricalcola.

| Quando | Regola |
|---|---|
| Prima busta paga ordinaria del mese successivo alla ricezione | Liquida il 730 per prima. Non trattiene né rimborsa una riga di 12 € o meno. |
| Rimborso | Lo paga per intero nella prima busta paga e il datore lo compensa (`CREDITS`, codici 1631, 3796, 3797). Il motore vede un solo lavoratore, non le trattenute degli altri dipendenti compensabili dal datore (art. 19 c. 2). |
| Saldi e primi acconti | Li divide nelle rate richieste, fino a novembre. Ogni rata dopo la prima aggiunge lo 0,33% per mese di rinvio (codici 4731, 4730, 3803, 3846, 3845; interessi 1630, 3790, 3795). Il secondo acconto è intero a novembre. |
| Busta paga insufficiente dopo le altre voci | Riporta il debito alla busta successiva dell'anno con interesse mensile dello 0,4% (art. 19 c. 1, istruzioni p. 173). Comunica al lavoratore il residuo di dicembre in `form730_debt_unrecovered` (c. 5). |

Questi importi liquidano la dichiarazione, non sono trattenute sul reddito della busta corrente. Restano fuori dall'IRPEF e dalle addizionali trattenute nell'anno e dai controlli di continuità. `EmploymentObligations.form730` conserva le rate residue. Ogni elaborazione che liquida un importo registra la decisione `fiscal_adjustment`, con trattenuto, rimborsato e residuo.

### Rapporti di lavoro precedenti nel conguaglio { #earlier-employments-of-the-year-at-the-conguaglio }

Se il lavoratore lo chiede e consegna le altre Certificazioni Uniche (CU), passa un `PriorEmployerIncome` per ciascuna in `CurrentYearTaxFacts.prior_employers` (art. 23 c. 4 DPR 600/1973). Indica tutti i campi:

- il periodo `spell` (`EmploymentSpell`);
- l'imponibile `taxable`, `irpef_withheld`, `trattamento_paid` e `somma_esente_paid`;
- le addizionali trattenute `regional_surtax_withheld`, `municipal_advance_withheld` e `municipal_surtax_withheld`.

Includi lo stesso imponibile in `other_employment_income`: il conguaglio lo sposta da quel conto al reddito di questo rapporto senza contarlo due volte nel reddito complessivo.

Il motore calcola imposta lorda e detrazioni sul totale. Conta i giorni dell'art. 13 sull'unione dei periodi, senza duplicare i giorni sovrapposti. Somma IRPEF e trattamento integrativo già pagati ai rispettivi totali dell'anno.

Calcola le addizionali regionali e comunali sul reddito totale e considera le trattenute precedenti per addizionale regionale, acconto e saldo comunale (punti 546-548 della CU). Queste addizionali entrano una sola volta anche nelle addizionali trattenute dell'anno (`cash.tax.surtax`). Registra la decisione finale `additional_irpef_base` con il reddito e `surtax_withheld`. Anche un pagamento successivo che rifà il conguaglio acquisisce le trattenute una sola volta.

La somma esente pagata dagli altri datori (punto 725 della CU) entra nel conto annuale: il conguaglio recupera quella non dovuta sul totale. Non serve indicare l'ulteriore detrazione: il motore la calcola sul totale e quella già riconosciuta è compresa nell'IRPEF trattenuta dagli altri datori.

### Detrazioni dell'art. 15 al conguaglio { #art-15-deductions-at-the-conguaglio }

Nel conguaglio indica in `CurrentYearTaxFacts.art15_expenses` una voce `Art15Expense` per ogni spesa `Art15Kind` trattenuta dal datore o pagata in base a un accordo collettivo o aziendale (art. 23 c. 3 DPR 600/1973). La detrazione è del 19% secondo le istruzioni AdE 730/2026. La pagina Normattiva mostra invece il 22% dal 2004 senza indicare un atto di modifica.

| Spesa | Limite |
|---|---|
| Medica, lett. c | Solo la parte oltre la franchigia di 129,11 €. Nessuna riduzione per reddito. |
| Premi, lett. f | Fino a 530 € per morte o invalidità permanente almeno del 5%; fino a 750 € per coperture di persone con disabilità grave; fino a 1.291,14 € per non autosufficienza, al netto dei premi precedenti. Spettano per intero fino a 120.000 € di reddito complessivo, poi si riducono con `(240.000 - reddito) / 120.000` (c. 3-bis). |

L'art. 16-ter limita le spese sopra 75.000 € di reddito, ma esclude quelle mediche. Il suo limite minimo di 4.000 € supera il massimo della lett. f: qui non interviene. La detrazione riduce l'IRPEF netta nel conguaglio, nel componente e nella decisione finale `art15_deductions`. Le elaborazioni precedenti non la applicano.

### Credito per imposte estere al conguaglio { #foreign-tax-credit-at-the-conguaglio }

Se il reddito dipendente comprende somme prodotte all'estero, il sostituto applica al conguaglio il credito dell'art. 165 TUIR (art. 23 c. 3 DPR 600/1973; art. 33 c. 4 D.Lgs. 33/2025 dal 2027). Vale per imposte estere pagate definitivamente, entro l'imposta italiana relativa a quel reddito. Si calcola separatamente per ogni Stato.

Passa `PriorYearTaxFacts.foreign_taxes`: una voce `ForeignTaxPaid(country, income, tax)` per Stato. `income` è il reddito estero incluso nell'imponibile italiano dell'anno, cioè la retribuzione convenzionale quando si applica l'art. 51 c. 8-bis TUIR. `tax` è l'imposta definitiva entro l'aliquota convenzionale. Se il reddito entra nell'imponibile solo in parte, passa l'imposta già ridotta ai sensi dell'art. 165 c. 10 TUIR (circ. AdE 9/E/2015 par. 5). Due voci dello stesso Stato sono rifiutate.

Solo al conguaglio (ultima trattenuta utile o ultima elaborazione del rapporto) il motore calcola per Stato:

    quota  = imposta lorda × min(1, income / taxable income)   (al centesimo)
    credit = min(imposta estera, quota)

Prima del conguaglio applica solo le detrazioni degli artt. 12 e 13 (art. 23 c. 2). La somma dei crediti non supera l'imposta netta (art. 165 c. 1 TUIR; circ. AdE 9/E/2015 par. 3.1, LIMITE 1 e LIMITE 2).

La quota usa l'imposta lorda e un rapporto massimo di 1, come nelle istruzioni Redditi PF 2026, fascicolo 3, quadro CE, sezione I-A. Il datore conosce solo il reddito che paga: per questo il motore usa come reddito complessivo l'imponibile annuo del conguaglio.

Il componente `foreign_tax_credit` riduce l'IRPEF netta annua. La decisione `foreign_tax_credit` registra per Stato reddito, imposta, quota e credito; la ragione è `credit_applied` oppure `limited_to_net_tax`.

Per redditi esteri tassati in Italia in anni precedenti, passa `earlier` come `EarlierYearTax` (art. 165 c. 7 TUIR; art. 23 ammette anche periodi d'imposta precedenti). Indica anno e dati certificati dalla CU: imposta lorda (punto 361), netta (punto 375), reddito complessivo, credito già usato (punto 376). Il credito già usato è obbligatorio: scrivi zero se non c'è.

La quota usa l'imposta lorda di quell'anno e il rapporto fra reddito estero e reddito dell'anno. Il credito non supera l'imposta estera né l'imposta netta dell'anno meno il credito già usato. Si sottrae all'imposta del conguaglio insieme agli altri crediti (circ. AdE 9/E/2015 par. 3.3). È ammessa una voce per Stato e anno. Restano alla dichiarazione il riporto dell'eccedenza di imposta estera (art. 165 c. 6) e il credito oltre l'imposta netta (art. 11 c. 4 TUIR).

## Datori senza ruolo di sostituto d'imposta { #employers-that-are-not-withholding-agents }

Queste operazioni richiedono un datore che trattiene le imposte. Una famiglia privata non le applica: vedi [Lavoro domestico](domestic-work.md#no-withholding-on-the-payslip).

## Altre guide

<span id="family-deductions-art-12-tuir"></span>[Detrazioni per familiari (art. 12 TUIR)](fiscal-family.md#family-deductions-art-12-tuir)

<span id="ivs-ceiling"></span>[Massimale IVS](contribution-ivs.md#ivs-ceiling) · <span id="additional-1-ivs"></span>[Addizionale IVS dell'1%](contribution-ivs.md#additional-1-ivs) · <span id="apprentice-contributions"></span>[Contributi degli apprendisti](contribution-ivs.md#apprentice-contributions)

<span id="minimum-inps-base"></span>[Imponibile minimo INPS](contribution-minimum.md#minimum-inps-base) · <span id="the-days-of-a-month-not-paid-in-full"></span>[Giorni di un mese pagato solo in parte](contribution-minimum.md#the-days-of-a-month-not-paid-in-full) · <span id="how-the-minimum-is-counted-for-a-partial-month"></span>[Come contare un mese parziale](contribution-minimum.md#how-the-minimum-is-counted-for-a-partial-month) · <span id="when-the-result-cannot-be-paid"></span>[Quando non puoi pagare il risultato](contribution-minimum.md#when-the-result-cannot-be-paid) · <span id="minimum-of-part-timers"></span>[Part-time: ore supplementari](contribution-minimum.md#minimum-of-part-timers) · <span id="the-extra-months-and-the-end-of-the-employment"></span>[Mensilità aggiuntive e fine rapporto](contribution-minimum.md#the-extra-months-and-the-end-of-the-employment)
