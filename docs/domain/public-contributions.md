# Contributi del pubblico impiego

Vuoi indicare quale trattamento di fine servizio o fine rapporto si applica al dipendente? Passa il regime del rapporto. Qui il TFR matura presso l’INPS, non presso il datore.

```python
from italian_payroll_engine.inputs import PublicEndOfService

regime = PublicEndOfService.TFR_INPS
print(regime.value)
```

Risultato:

```text
tfr_inps
```

## Fondo pensionistico e fine servizio

Il [CCNL](../contracts/register/index.md) indica il fondo pensionistico della Gestione Dipendenti Pubblici in `meta.public_pension_fund`: CTPS per lo Stato (8.80% lavoratore, 24.20% datore), CPDEL per enti locali e sanità, CPS per medici e veterinari della sanità (8.85% e 23.80%).

La contribuzione di fine servizio usa l'80% della retribuzione: ENPAS per lo Stato, senza tredicesima, INADEL negli altri casi, con tredicesima. Imposta `Employment.public_end_of_service`:

| Valore | Cosa succede |
|---|---|
| `tfs` | Il lavoratore versa 2.50%; l'amministrazione 7.10% (ENPAS) o 3.60% (INADEL). Non matura TFR. |
| `tfr_inps` | L'amministrazione versa 9.60% o 6.10%. Il lordo diminuisce del 2.50% non più versato dal lavoratore: `public_tfr_reduction` è una voce negativa fuori dagli imponibili INPS e TFR (DPCM 20 dicembre 1999 art. 1 c. 3). Netto, imponibile e costo restano pari al TFS. L'INPS matura il TFR figurativamente, l'esecuzione non lo registra. |
| `tfr_employer` | Enti pubblici non economici ed enti di ricerca maturano il TFR direttamente e non versano nulla alla Gestione. |

Per un’assenza tutelata a retribuzione ridotta si conserva la retribuzione virtuale intera nella base comune, nel contributo dell’amministrazione e nella riduzione del lordo, che non può superare la paga disponibile. Il messaggio INPS 2968 del 27 luglio 2020, sul congedo parentale a retribuzione ridotta, specifica «l’imponibile determinato dalla retribuzione “virtuale” intera e il relativo contributo». Un’assenza non utile al TFR toglie invece la propria retribuzione dalla base. Gli elementi utili solo al TFR si escludono dalla base comune per la sola parte rimasta.

Con tempo determinato o iscrizione a Perseo Sirio o Espero si applica il TFR: `tfs` produce `InvalidInputError`. Se lasci `None`, i contributi di fine servizio restano fuori e compare `public_end_of_service_unknown`.

## Altri contributi

Ogni dipendente pubblico versa lo 0.35% dell'imponibile pensionistico alla Gestione credito (L. 662/1996 art. 1 c. 242), voce `credit_employee`. Negli enti di diritto pubblico diversi da Stato, Province e Comuni si versa anche l'Assicurazione Sociale Vita, ex ENPDEP (INPS circ. 104/2014): 0.027% a carico del lavoratore e 0.093% del datore sull'imponibile pensionistico. Indicala in `EmployerProfile.public_life_insurance`. Nei CCNL della scuola statale e delle forze di polizia non è dovuta; negli altri, finché non la indichi, l'esecuzione è incompleta con `public_life_insurance_unknown`.

I docenti a tempo indeterminato dell'infanzia e della primaria (`CCNLParameters.enam_levels`) versano ENAM: 1% dell'80% dello stipendio (L. 93/1957 art. 3), voce `enam_employee`. Lo stipendio esclude la IIS conglobata, che il bundle non distingue: resta il limite `enam_base`.
