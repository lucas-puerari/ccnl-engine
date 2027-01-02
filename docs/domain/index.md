# Che cos'è un CCNL?

Un **CCNL** (*Contratto Collettivo Nazionale di Lavoro*) regola il rapporto di lavoro di una categoria di lavoratori in Italia. Ti serve per conoscere minimi retributivi, scatti, orario, permessi e altre condizioni di un settore. Vincola i datori di lavoro associati ai firmatari e quelli che scelgono di applicarlo.

## Fondamento costituzionale { #constitutional-basis }

L'art. 39 della Costituzione garantisce la libertà sindacale a lavoratori e datori di lavoro. Permette ai sindacati registrati di stipulare accordi con effetto *erga omnes*, cioè validi per tutti i lavoratori della categoria. Nella pratica la registrazione non viene usata: la legge non estende formalmente un CCNL a tutti i lavoratori del settore. I giudici applicano però minimi e condizioni essenziali del principale CCNL di settore a chi svolge quel lavoro, anche se il datore di lavoro non è associato ai firmatari. Ne deriva un'applicazione *di fatto* generale.

## Chi firma un CCNL { #who-signs-a-ccnl }

La trattativa coinvolge due parti:

- **Associazioni datoriali**: per esempio Federmeccanica per la metalmeccanica, Confcommercio per commercio e servizi, ARAN per il pubblico impiego.
- **Federazioni sindacali**: di solito le federazioni di CGIL, CISL e UIL del settore, come FIOM-CGIL, FIM-CISL e UILM-UIL per la metalmeccanica.

## Registrazione CNEL { #cnel-registration }

Il Consiglio Nazionale dell'Economia e del Lavoro (CNEL) conserva l'archivio ufficiale dei contratti collettivi. Ogni CCNL depositato riceve un codice alfanumerico unico, usato dalla libreria per identificare il contratto: `H011` per commercio e servizi, `C011` per metalmeccanica.

!!! note
    Alcuni strumenti che regolano le condizioni di lavoro non sono CCNL registrati al CNEL. Le *Forze di Polizia ad ordinamento civile* sono regolate dal DPR 53/2025, non da un accordo negoziato.

## Campo di applicazione { #application-scope }

Ogni CCNL definisce le attività economiche e le mansioni a cui si applica. Un datore di lavoro la cui attività principale rientra nel campo dovrebbe applicare il contratto ai dipendenti che svolgono quelle mansioni.

## Durata e rinnovo { #lifecycle }

Un CCNL dura di norma un **triennio contrattuale**. Alla scadenza entra in *vacanza contrattuale*: restano le condizioni concordate, ma non scattano nuovi aumenti. Il rinnovo dipende dall'inflazione, di solito misurata con l'IPCA (un indice europeo dei prezzi al consumo) senza i prodotti energetici, e dall'economia del settore. Gli aumenti di paga sono quasi sempre divisi in quote (tranche) che partono in date diverse.

## Gerarchia delle fonti { #hierarchy-of-sources }

1. **CCNL nazionale**: fissa il minimo.
2. **Accordo integrativo territoriale**: integra a livello provinciale o regionale, spesso in edilizia o agricoltura.
3. **Contratto aziendale**: può migliorare il CCNL nazionale e di norma non può peggiorarlo (principio del *favor prestatoris*). L'art. 8 del D.L. 138/2011 permette però intese aziendali o territoriali in deroga, nelle materie elencate dalla legge e a certe condizioni.

Il motore carica il CCNL nazionale. Passa le integrazioni territoriali e aziendali con `EmployerProfile.second_level_elements`; vedi [Contrattazione di secondo livello](../engine/second-level.md).

## Approfondisci i componenti del CCNL { #next-ccnl-components }

[Componenti del CCNL](components.md) descrive livelli, paga base, scatti, apprendistato, contributi INPS, IRPEF, TFR e altri elementi.
