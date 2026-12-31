"""General causes of the end of an employment and NASpI exception cases."""

from __future__ import annotations

from enum import StrEnum


class TerminationCause(StrEnum):
    """How an employment ends.

    Attributes:
        DISMISSAL: The employer dismisses the worker (licenziamento).
        RESIGNATION: The worker resigns (dimissioni).
        DEATH: The worker dies.
        MUTUAL_AGREEMENT: The parties agree to end it (risoluzione
            consensuale).
        FIXED_TERM_EXPIRY: Agreed expiry or certified return of the employee
            replaced under a substitution contract, not an early dismissal.
        MANDATORY_RETIREMENT: Certified automatic age or service limit,
            not an ordinary dismissal or resignation on reaching pension eligibility.
        RECRUITMENT_REVOKED: The recruitment procedure was revoked or annulled.
        NEW_APPOINTMENT_PROBATION_WAIVER: The former job ends on a certified
            qualifying probation waiver at the new public appointment.
    """

    DISMISSAL = "dismissal"
    RESIGNATION = "resignation"
    DEATH = "death"
    MUTUAL_AGREEMENT = "mutual_agreement"
    FIXED_TERM_EXPIRY = "fixed_term_expiry"
    MANDATORY_RETIREMENT = "mandatory_retirement"
    RECRUITMENT_REVOKED = "recruitment_revoked"
    NEW_APPOINTMENT_PROBATION_WAIVER = "new_appointment_probation_waiver"


_JUST_CAUSE = frozenset({TerminationCause.DISMISSAL, TerminationCause.RESIGNATION})


class DismissalGround(StrEnum):
    """The ground of a dismissal, where a CCNL sets its notice apart by it.

    Attributes:
        JUSTIFIED_REASON: Giustificato motivo (L. 15 luglio 1966 n. 604 art.
            3): ABI art. 86 lett. c), Federcasse art. 76.
        INCAPACITY: The comporto exceeded or a lasting invalidity: ABI art.
            86 lett. a), Federcasse art. 75 ("invalidità perdurante").
        RETIREMENT: The worker meets the pension requirements: ABI art. 86
            lett. b), Federcasse art. 81 ("collocamento a riposo").
        CLOSURE: The total closure of the employer or of a unit of it: FISM
            art. 88 ("chiusura totale della scuola o di un ordine della
            stessa").
    """

    JUSTIFIED_REASON = "justified_reason"
    INCAPACITY = "incapacity"
    RETIREMENT = "retirement"
    CLOSURE = "closure"


class NaspiCase(StrEnum):
    """The case of an end of employment that changes the NASpI contribution.

    Attributes:
        ORDINARY: None of the cases below.
        PROTECTED_MATERNITY: A resignation in the protected period of
            maternity (INPS circ. 44/2013 par. 1): owes it.  For the notice
            the case also covers the father who took paternity leave (D.Lgs.
            151/2001 art. 55 cc. 1 and 2): the employer pays the notice
            indemnity of a dismissal and the worker owes no notice.
        CONCILIATION: A mutual agreement before the labour office (art. 7
            L. 604/1966): owes it.
        TRANSFER: A mutual agreement on a transfer more than 50 km from home
            or 80 minutes away by public transport: owes it.
        CONTRACTOR_CHANGE: A dismissal on a change of contractor followed by
            hiring under a social clause (L. 92/2012 art. 2 c. 34 lett. a):
            owes none.
        SITE_CLOSURE: A dismissal in construction on the end of the works
            and closure of the site (c. 34 lett. b): owes none.
    """

    ORDINARY = "ordinary"
    PROTECTED_MATERNITY = "protected_maternity"
    CONCILIATION = "conciliation"
    TRANSFER = "transfer"
    CONTRACTOR_CHANGE = "contractor_change"
    SITE_CLOSURE = "site_closure"


_CASE_CAUSE = {
    NaspiCase.PROTECTED_MATERNITY: TerminationCause.RESIGNATION,
    NaspiCase.CONCILIATION: TerminationCause.MUTUAL_AGREEMENT,
    NaspiCase.TRANSFER: TerminationCause.MUTUAL_AGREEMENT,
    NaspiCase.CONTRACTOR_CHANGE: TerminationCause.DISMISSAL,
    NaspiCase.SITE_CLOSURE: TerminationCause.DISMISSAL,
}
