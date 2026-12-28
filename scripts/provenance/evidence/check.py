"""Evidence requirements and the shrink-only evidence ratchet of the bundle.

Two checks back the two gates of :mod:`scripts.provenance.check`:

- :func:`schema_errors`: the fields a record must carry for the status or
  readiness it claims.  A ``verified`` payable rule names its reviewer
  (``extraction.verified_by``, ``extraction.verified_at``), its exact
  location (``location.page`` or ``location.section``) and the sha256 of
  the cited document (``location.source_document.sha256``); in a CCNL file
  it also names the entry of the review log that records the check
  (``extraction.review_id`` in ``verification.reviews``).  A
  ``ai_verified`` or ``human_verified`` CCNL names its owner and the date
  its next review is due, after the last review, and holds at least one
  review; a ``human_verified`` one holds a review by a person that checked
  every value the other entries list.  A CCNL ruleset id is
  ``ccnl/<ccnl_id>``.
  Labels that outrun their evidence, an estimated or uncited rule labelled
  ``derived`` and a verified CCNL with weak rules, are checked by
  :mod:`scripts.provenance.label.check` and have no baseline.
- :func:`compare`: the evidence ratchet.  The weak evidence of the bundle,
  every ``assumed`` or ``missing`` payable rule and every open model
  limitation, is listed in ``baseline.json``.  A weak entry
  the baseline does not list, or a rule weaker than its baseline status,
  is growth and fails.  A baseline entry that no longer holds is stale
  and fails too, so the baseline only shrinks.  Counts per capability
  and per CCNL follow from the entries and so never grow either.

Promoting a rule to ``verified`` stays a human task: nothing here changes a
status.  The module reads raw JSON with the standard library only.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Final

from scripts.provenance import rules as payable_rules

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping

    from scripts.provenance.rules import PayableRule

BASELINE: Final = Path(__file__).resolve().parents[1] / "baseline.json"
WEAK: Final = ("assumed", "missing")
ENGINE_LIMITATIONS: Final = "limitation/engine.json"
_RANK: Final = {status: rank for rank, status in enumerate(payable_rules.STATUSES)}
_SHA256: Final = re.compile(r"^[0-9a-f]{64}$")

type Json = dict[str, object]


@dataclass(frozen=True)
class Snapshot:
    """The weak evidence of the bundle, as the baseline stores it.

    Attributes:
        weak_rules: Data file to rule path to ``assumed`` or ``missing``.
        open_limitations: Data file to the ids of its open limitations.
    """

    weak_rules: Mapping[str, Mapping[str, str]]
    open_limitations: Mapping[str, tuple[str, ...]]

    def to_json(self) -> Json:
        """Return the snapshot as a JSON object with sorted keys.

        Returns:
            The baseline document.
        """
        return {
            "weak_rules": {
                file: dict(sorted(rules.items()))
                for file, rules in sorted(self.weak_rules.items())
            },
            "open_limitations": {
                file: sorted(ids) for file, ids in sorted(self.open_limitations.items())
            },
        }

    @classmethod
    def from_json(cls, data: object) -> Snapshot:
        """Build a snapshot from a decoded baseline document.

        Returns:
            The snapshot.

        Raises:
            ValueError: When a weak rule holds a status other than
                ``assumed`` or ``missing``.
        """
        document = _mapping(data, "baseline")
        weak: dict[str, dict[str, str]] = {}
        rules = _mapping(document.get("weak_rules"), "weak_rules")
        for file, paths in rules.items():
            entries = _mapping(paths, f"weak_rules[{file}]")
            if any(status not in WEAK for status in entries.values()):
                msg = f"weak_rules[{file}] holds a status other than {WEAK}"
                raise ValueError(msg)
            weak[file] = {path: str(status) for path, status in entries.items()}
        limitations = _mapping(document.get("open_limitations"), "open_limitations")
        open_ids = {
            file: _strings(ids, f"open_limitations[{file}]")
            for file, ids in limitations.items()
        }
        return cls(weak, open_ids)


def _mapping(value: object, name: str) -> Mapping[str, object]:
    """Return ``value`` as a JSON object.

    Returns:
        ``value`` itself.

    Raises:
        TypeError: When ``value`` is not a JSON object.
    """
    if not isinstance(value, dict):
        msg = f"{name} must be a JSON object"
        raise TypeError(msg)
    return value


def _strings(value: object, name: str) -> tuple[str, ...]:
    """Return ``value`` as a tuple of strings.

    Returns:
        The strings, in list order.

    Raises:
        TypeError: When ``value`` is not a list of strings.
    """
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        msg = f"{name} must be a list of strings"
        raise TypeError(msg)
    return tuple(value)


def _ccnl_files(root: Path) -> Iterator[tuple[str, Json]]:
    """Yield each CCNL data file under ``root`` with its decoded content.

    Yields:
        ``(file, data)``, file relative to ``root``, in file-name order.
    """
    for path in sorted((root / "agreement").glob("*.json")):
        yield path.relative_to(root).as_posix(), json.loads(path.read_text("utf-8"))


def _as_dict(value: object) -> Json:
    return value if isinstance(value, dict) else {}


def _open_ccnl_limitations(data: Json) -> tuple[str, ...]:
    """Return the ids of the open limitations the notes of a CCNL declare.

    A note declares a limitation when it has a ``limitation`` object, a
    ``capability`` and a ``monetary_impact``, as the CCNL model reads it.

    Returns:
        ``<ccnl_id>/<variant>`` ids, in note order.
    """
    ccnl_id = _as_dict(data.get("meta")).get("ccnl_id")
    notes = _as_dict(data.get("coverage")).get("notes")
    found: list[str] = []
    for note in notes if isinstance(notes, list) else []:
        note_dict = _as_dict(note)
        spec = _as_dict(note_dict.get("limitation"))
        declared = (
            bool(spec)
            and note_dict.get("capability") is not None
            and note_dict.get("monetary_impact") is not None
        )
        if declared and spec.get("status", "open") == "open":
            found.append(f"{ccnl_id}/{spec.get('variant')}")
    return tuple(found)


def open_limitations(root: Path) -> dict[str, tuple[str, ...]]:
    """Return the open model limitations of the bundle by data file.

    Returns:
        Data file to the ids of its open limitations; files without one
        are left out.
    """
    found: dict[str, tuple[str, ...]] = {}
    engine = json.loads((root / ENGINE_LIMITATIONS).read_text("utf-8"))
    entries = _as_dict(engine).get("limitations")
    ids = tuple(
        str(_as_dict(entry).get("id"))
        for entry in (entries if isinstance(entries, list) else [])
        if _as_dict(entry).get("status", "open") == "open"
    )
    if ids:
        found[ENGINE_LIMITATIONS] = ids
    for file, data in _ccnl_files(root):
        if ccnl_ids := _open_ccnl_limitations(data):
            found[file] = ccnl_ids
    return found


def weak_rules(rules: tuple[PayableRule, ...]) -> dict[str, dict[str, str]]:
    """Return the ``assumed`` and ``missing`` rules by data file.

    Returns:
        Data file to rule path to status; files without one are left out.
    """
    found: dict[str, dict[str, str]] = {}
    for rule in rules:
        if rule.status in WEAK:
            found.setdefault(rule.file, {})[rule.path] = str(rule.status)
    return found


def snapshot(
    root: Path = payable_rules.KNOWLEDGE_DIR,
    rules: tuple[PayableRule, ...] | None = None,
) -> Snapshot:
    """Return the weak evidence of the knowledge data under ``root``.

    Args:
        root: Knowledge directory to scan.
        rules: Payable rules of ``root``, inventoried when ``None``.

    Returns:
        The snapshot to compare with the baseline.
    """
    found = payable_rules.inventory(root) if rules is None else rules
    return Snapshot(weak_rules(found), open_limitations(root))


@dataclass(frozen=True)
class Ratchet:
    """Difference between the bundle and the baseline.

    Attributes:
        grown: Weak entries the baseline does not allow: new entries and
            rules weaker than their baseline status.
        stale: Baseline entries that no longer hold and must be removed.
    """

    grown: tuple[str, ...]
    stale: tuple[str, ...]

    @property
    def ok(self) -> bool:
        """Whether the bundle matches the baseline exactly."""
        return not self.grown and not self.stale


def _compare_rules(
    current: Mapping[str, Mapping[str, str]],
    baseline: Mapping[str, Mapping[str, str]],
) -> tuple[list[str], list[str]]:
    grown: list[str] = []
    stale: list[str] = []
    for file, rules in sorted(current.items()):
        allowed = baseline.get(file, {})
        for path, status in sorted(rules.items()):
            before = allowed.get(path)
            if before is None:
                grown.append(f"{file}: {path}: new {status} rule")
            elif _RANK[status] > _RANK[before]:
                grown.append(f"{file}: {path}: {before} became {status}")
            elif status != before:
                stale.append(f"{file}: {path}: {before} is now {status}")
    for file, rules in sorted(baseline.items()):
        stale.extend(
            f"{file}: {path}: no longer {status}"
            for path, status in sorted(rules.items())
            if path not in current.get(file, {})
        )
    return grown, stale


def _compare_ids(
    label: str,
    current: Mapping[str, tuple[str, ...]],
    baseline: Mapping[str, tuple[str, ...]],
) -> tuple[list[str], list[str]]:
    now = {(file, i) for file, ids in current.items() for i in ids}
    before = {(file, i) for file, ids in baseline.items() for i in ids}
    grown = [f"{file}: new {label} {i}" for file, i in sorted(now - before)]
    stale = [f"{file}: {label} {i} no longer open" for file, i in sorted(before - now)]
    return grown, stale


def compare(current: Snapshot, baseline: Snapshot) -> Ratchet:
    """Compare the weak evidence of the bundle with the baseline.

    Returns:
        The growth and the stale entries, each sorted by file.
    """
    rules = _compare_rules(current.weak_rules, baseline.weak_rules)
    limitations = _compare_ids(
        "open limitation", current.open_limitations, baseline.open_limitations
    )
    return Ratchet(
        grown=(*rules[0], *limitations[0]),
        stale=(*rules[1], *limitations[1]),
    )


def load_baseline(path: Path = BASELINE) -> Snapshot:
    """Read the baseline at ``path``.

    Returns:
        The stored snapshot.

    Raises:
        ValueError: When the file is not valid JSON.
    """
    try:
        data = json.loads(path.read_text("utf-8"))
    except json.JSONDecodeError as exc:
        msg = f"{path}: invalid JSON: {exc}"
        raise ValueError(msg) from exc
    return Snapshot.from_json(data)


def write_baseline(current: Snapshot, path: Path = BASELINE) -> None:
    """Write ``current`` to ``path`` as the new baseline."""
    text = json.dumps(current.to_json(), indent=2, ensure_ascii=False)
    path.write_text(text + "\n", encoding="utf-8")


def _verified_errors(
    rule: PayableRule, review_ids: frozenset[str] | None
) -> Iterator[str]:
    """Yield the evidence a ``verified`` rule lacks.

    Args:
        rule: The ``verified`` rule.
        review_ids: Entries of the review log of its CCNL file; ``None``
            for a file that is not a CCNL, which keeps no log.

    Yields:
        One reason per missing field.
    """
    record = rule.record or {}
    extraction = _as_dict(record.get("extraction"))
    for key in ("verified_by", "verified_at"):
        if not extraction.get(key):
            yield f"verified without extraction.{key}"
    if review_ids is not None and extraction.get("review_id") not in review_ids:
        yield "verified without an extraction.review_id in verification.reviews"
    location = _as_dict(record.get("location"))
    if not (location.get("page") or location.get("section")):
        yield "verified without an exact location (location.page or section)"
    digest = _as_dict(location.get("source_document")).get("sha256")
    if not (isinstance(digest, str) and _SHA256.match(digest)):
        yield "verified without location.source_document.sha256"


def _date(value: object) -> date | None:
    try:
        return date.fromisoformat(value) if isinstance(value, str) else None
    except ValueError:
        return None


def _last_review(verification: Json) -> date | None:
    """Return the day of the latest entry of the review log.

    Returns:
        The date of the last entry, ``None`` when the log is empty or the
        date is not an ISO date.
    """
    reviews = verification.get("reviews")
    if not isinstance(reviews, list) or not reviews:
        return None
    return _date(_as_dict(reviews[-1]).get("date"))


def _review_ids(data: Json) -> frozenset[str]:
    reviews = _as_dict(data.get("verification")).get("reviews")
    entries = reviews if isinstance(reviews, list) else []
    return frozenset(str(_as_dict(entry).get("id")) for entry in entries)


def _owner_errors(tier: str, verification: Json) -> Iterator[str]:
    """Yield the owner and next review a verified CCNL lacks.

    Yields:
        One reason per missing or inconsistent field.
    """
    if not verification.get("owner"):
        yield f"{tier} without verification.owner"
    last = _last_review(verification)
    due = _date(verification.get("review_due"))
    if due is None:
        yield f"{tier} without a valid verification.review_due"
    elif last is not None and due <= last:
        yield "verification.review_due is not after the last review"


#: Day from which a review entry records what it checked and how independent it is.
REVIEW_RECORD_SINCE: Final = date(2026, 10, 24)


#: Independence of an entry that can clear a ``same_process`` one.
RECHECK_INDEPENDENCE: Final = frozenset({"separate_model", "human"})


def _ids(value: object) -> frozenset[str]:
    """Return the items of a JSON list as strings.

    Returns:
        The strings, empty when ``value`` is not a list.
    """
    return frozenset(map(str, value)) if isinstance(value, list) else frozenset()


def _recheck_error(review: Json, earlier: Json | None, target: str) -> str | None:
    """Return why ``review`` does not clear the entry ``target``.

    Returns:
        The reason, or ``None`` when the recheck clears it.
    """
    entry = f"review {review.get('id')}"
    day = _date(review.get("date"))
    then = None if earlier is None else _date(earlier.get("date"))
    if earlier is None or day is None or then is None or then > day:
        return f"{entry}: rechecks {target}, no earlier entry"
    if not _ids(earlier.get("checked")) <= _ids(review.get("checked")):
        return f"{entry}: rechecks {target} without all its checked"
    return None


def _rechecked(
    reviews: list[Json], by: frozenset[str] = RECHECK_INDEPENDENCE
) -> tuple[frozenset[str], list[str]]:
    """Return the entries a later independent entry rechecked, and the errors.

    An entry lists in ``rechecks`` the ids of earlier entries whose values
    it compared with the sources again.  It clears one only when it is a
    ``separate_model`` or ``human`` review, dated on or after it, and its
    ``checked`` holds every value the earlier entry checked.

    Returns:
        The ids cleared, and one reason per recheck that clears nothing.
    """
    by_id = {str(r.get("id")): r for r in reviews}
    cleared: set[str] = set()
    errors: list[str] = []
    for review in reviews:
        targets = sorted(_ids(review.get("rechecks")))
        if targets and review.get("independence") not in by:
            entry = f"review {review.get('id')}"
            errors.append(f"{entry}: rechecks need a separate_model or human review")
            continue
        for target in targets:
            error = _recheck_error(review, by_id.get(target), target)
            if error is None:
                cleared.add(target)
            else:
                errors.append(error)
    return frozenset(cleared), errors


def _reviews(verification: Json) -> list[Json]:
    raw = verification.get("reviews")
    return list(map(_as_dict, raw if isinstance(raw, list) else []))


def _records_values(review: Json) -> bool:
    """Return whether the entry is of the days that list the values checked.

    Returns:
        ``True`` from :data:`REVIEW_RECORD_SINCE` on.
    """
    day = _date(review.get("date"))
    return day is not None and day >= REVIEW_RECORD_SINCE


def _review_errors(verification: Json) -> Iterator[str]:
    """Yield what a review entry of a cleared CCNL fails to record.

    From :data:`REVIEW_RECORD_SINCE`, an entry records the sources it read,
    the fields or values it checked and its ``independence``; it must not be
    the run that extracted the values, unless a later independent entry
    rechecked it (:func:`_rechecked`).

    Yields:
        One reason per incomplete entry.
    """
    reviews = _reviews(verification)
    cleared, errors = _rechecked(reviews)
    yield from errors
    for review in reviews:
        if not _records_values(review):
            continue
        entry = f"review {review.get('id')}"
        for key in ("sources", "checked", "independence"):
            if not review.get(key):
                yield f"{entry} without {key}"
        if (
            review.get("independence") == "same_process"
            and str(review.get("id")) not in cleared
        ):
            yield f"{entry}: reviewed by the process that extracted the values"


def _human_errors(verification: Json) -> Iterator[str]:
    """Yield what keeps a ``human_verified`` CCNL from the claim.

    A person (``independence`` and ``reviewer_kind`` ``human``) must have
    checked again every value the other entries list.

    Yields:
        One reason per missing or unchecked entry.
    """
    reviews = _reviews(verification)
    people = {
        str(r.get("id"))
        for r in reviews
        if r.get("independence") == "human" and r.get("reviewer_kind") == "human"
    }
    if not people:
        yield "human_verified without a review by a person"
        return
    trusted = [
        r
        for r in reviews
        if r.get("independence") != "human" or str(r.get("id")) in people
    ]
    cleared, _ = _rechecked(trusted, frozenset({"human"}))
    for review in reviews:
        name = str(review.get("id"))
        if name not in people | cleared and _records_values(review):
            yield f"review {name}: values not checked by a person"


def readiness_by_ccnl(root: Path = payable_rules.KNOWLEDGE_DIR) -> dict[str, str]:
    """Return the readiness tier of each CCNL file that declares one.

    Returns:
        The tier keyed by CCNL id (the file stem).
    """
    found: dict[str, str] = {}
    for file, data in _ccnl_files(root):
        tier = _as_dict(data.get("verification")).get("readiness")
        if isinstance(tier, str):
            found[Path(file).stem] = tier
    return found


def _ccnl_errors(file: str, data: Json) -> Iterator[str]:
    ruleset_id = _as_dict(data.get("ruleset")).get("id")
    expected = f"ccnl/{_as_dict(data.get('meta')).get('ccnl_id')}"
    if ruleset_id is not None and ruleset_id != expected:
        yield f"{file}: ruleset.id {ruleset_id!r} is not {expected!r}"
    verification = _as_dict(data.get("verification"))
    tier = verification.get("readiness")
    if tier in payable_rules.CLEARED:
        errors = list(_owner_errors(str(tier), verification))
        if not _reviews(verification):
            errors.append(f"{tier} without verification.reviews")
        errors += _review_errors(verification)
        if tier == "human_verified":
            errors += _human_errors(verification)
        yield from (f"{file}: {e}" for e in errors)


def deadline_errors(root: Path, today: date, within: int = 0) -> list[str]:
    """Return the deadlines of the bundle that ``today`` has passed or nears.

    A release is blocked while a CCNL file is past its ``review_due``,
    while an ``accepted_external_variance`` divergence is past its
    ``review_by``, or while a file that records divergences names no owner
    to answer for them.  ``within`` also reports the deadlines that fall in
    the next ``within`` days: the scheduled job warns ahead of time, while
    a date passes without any change to the repository.

    Returns:
        ``"<file>: <reason>"`` messages; empty when nothing is overdue or due.
    """
    horizon = today + timedelta(days=within)
    return [
        f"{file}: {reason}"
        for file, data in _ccnl_files(root)
        for reason in _overdue(_as_dict(data.get("verification")), today, horizon)
    ]


def _divergences(verification: Json) -> Iterator[Json]:
    reviews = verification.get("reviews")
    for review in reviews if isinstance(reviews, list) else []:
        found = _as_dict(review).get("divergences")
        yield from (_as_dict(d) for d in (found if isinstance(found, list) else []))


def _deadline(what: str, due: date | None, today: date, horizon: date) -> Iterator[str]:
    if due is not None and due < today:
        yield f"{what} overdue since {due}"
    elif due is not None and due < horizon:
        yield f"{what} due on {due}, in {(due - today).days} days"


def _overdue(verification: Json, today: date, horizon: date) -> Iterator[str]:
    """Yield the deadlines of one CCNL file that ``today`` has passed or nears.

    Yields:
        One reason per overdue or due review, overdue or due variance, and
        unowned divergence.
    """
    yield from _deadline(
        "review", _date(verification.get("review_due")), today, horizon
    )
    for divergence in _divergences(verification):
        by = _date(divergence.get("review_by"))
        yield from _deadline("accepted variance", by, today, horizon)
        if not verification.get("owner"):
            yield "divergence without verification.owner"


def schema_errors(
    rules: tuple[PayableRule, ...], root: Path = payable_rules.KNOWLEDGE_DIR
) -> list[str]:
    """Return the evidence the claimed statuses and readiness lack.

    Args:
        rules: Payable rules of ``root``.
        root: Knowledge directory to scan.

    Returns:
        ``"<file>: <path>: <reason>"`` messages; empty when every record
        carries the fields its status or readiness requires.
    """
    ccnls = dict(_ccnl_files(root))
    logs = {file: _review_ids(data) for file, data in ccnls.items()}
    errors = [
        f"{rule.file}: {rule.path}: {reason}"
        for rule in rules
        if rule.status == "verified"
        for reason in _verified_errors(rule, logs.get(rule.file))
    ]
    for file, data in ccnls.items():
        errors.extend(_ccnl_errors(file, data))
    return errors


def report_lines(rules: tuple[PayableRule, ...], top: int = 10) -> list[str]:
    """Return the weak-rule report per capability and per CCNL.

    Args:
        rules: Payable rules to count.
        top: Number of CCNL files to list, weakest first.

    Returns:
        Printable lines: ``verified / derived / assumed / missing`` per
        capability, then the CCNL files with the most weak rules.
    """
    lines = ["Rules per capability (verified / derived / assumed / missing):"]
    by_capability = payable_rules.count_by_capability(rules)
    for capability, counts in sorted(by_capability.items()):
        lines.append(f"  {capability}: {_counts(counts)}")
    ccnl = {
        file: counts
        for file, counts in payable_rules.count_by_file(rules).items()
        if file.startswith("agreement/") and any(counts[s] for s in WEAK)
    }
    ranked = sorted(ccnl.items(), key=lambda item: (-_weak(item[1]), item[0]))
    lines.append(f"CCNL files with weak rules: {len(ranked)}; top {top}:")
    lines.extend(f"  {file}: {_counts(counts)}" for file, counts in ranked[:top])
    return lines


def _counts(counts: Mapping[str, int]) -> str:
    return " / ".join(str(counts.get(s, 0)) for s in payable_rules.STATUSES)


def _weak(counts: Mapping[str, int]) -> int:
    return sum(counts.get(s, 0) for s in WEAK)
