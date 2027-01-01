# Contributi del pubblico impiego

Alla fine del lavoro un dipendente pubblico riceve il **TFS** (trattamento di fine servizio) oppure il **TFR** (trattamento di fine rapporto). Indica al motore quale si applica. Nell’esempio si applica il TFR che matura presso l’INPS, non presso il datore.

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

Il [CCNL](../contracts/register/index.md) indica il fondo pensionistico della Gestione Dipendenti Pubblici in `meta.public_pension_fund`: CTPS per lo Stato (8.80% lavoratore, 24.20% datore), CPDEL per enti locali e sanità, CPS per medici e veterinari della sanità. Per CPDEL e CPS le aliquote sono 8.85% (lavoratore) e 23.80% (datore).

I contributi per la fine del servizio si calcolano sull'80% della retribuzione. Il motore distingue due gestioni: ENPAS per lo Stato, senza tredicesima, e INADEL negli altri casi, con tredicesima. Imposta `Employment.public_end_of_service`:

| Valore | Cosa succede |
|---|---|
| `tfs` | Il lavoratore versa 2.50%; l'amministrazione 7.10% (ENPAS) o 3.60% (INADEL). Non matura TFR. |
| `tfr_inps` | L'amministrazione versa 9.60% o 6.10%. Il lordo diminuisce del 2.50% non più versato dal lavoratore: `public_tfr_reduction` è una voce negativa fuori dagli imponibili INPS e TFR (DPCM 20 dicembre 1999 art. 1 c. 3). Netto, imponibile e costo restano pari al TFS. Il TFR matura presso l'INPS come valore figurativo (senza versamenti in quel momento) e il calcolo non lo registra. |
| `tfr_employer` | Enti pubblici non economici ed enti di ricerca maturano il TFR direttamente e non versano nulla alla Gestione. |

Durante un’assenza tutelata a paga ridotta si usa ancora la retribuzione virtuale intera (la paga che spetterebbe senza assenza) nella base comune dei contributi, nel contributo dell’amministrazione e nella riduzione del lordo, che non può superare la paga disponibile. Il messaggio INPS 2968 del 27 luglio 2020, sul congedo parentale a retribuzione ridotta, specifica «l’imponibile determinato dalla retribuzione “virtuale” intera e il relativo contributo». Un’assenza non utile al TFR toglie invece la propria retribuzione dalla base. Gli elementi utili solo al TFR si escludono dalla base comune per la sola parte rimasta.

Per chi è a tempo determinato o iscritto a Perseo Sirio o Espero (fondi pensione dei dipendenti pubblici) si applica il TFR: `tfs` produce `InvalidInputError`. Se lasci `None`, i contributi di fine servizio restano fuori e compare `public_end_of_service_unknown`.

## Altri contributi

Ogni dipendente pubblico versa lo 0.35% dell'imponibile pensionistico alla Gestione credito (L. 662/1996 art. 1 c. 242), voce `credit_employee`. Negli enti di diritto pubblico diversi da Stato, Province e Comuni si versa anche l'Assicurazione Sociale Vita, ex ENPDEP (INPS circ. 104/2014): 0.027% a carico del lavoratore e 0.093% del datore sull'imponibile pensionistico. Indicala in `EmployerProfile.public_life_insurance`. Nei CCNL della scuola statale e delle forze di polizia non è dovuta; negli altri, finché non la indichi, l'esecuzione è incompleta con `public_life_insurance_unknown`.

I docenti a tempo indeterminato dell'infanzia e della primaria (`CCNLParameters.enam_levels`) versano ENAM: 1% dell'80% dello stipendio (L. 93/1957 art. 3), voce `enam_employee`. Lo stipendio esclude la IIS conglobata, che il bundle non distingue: resta il limite `enam_base`.
