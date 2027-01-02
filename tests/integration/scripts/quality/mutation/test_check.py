"""The mutation score: its perimeter, its counts and its record."""

from __future__ import annotations

import json
import sys
import tomllib
from pathlib import Path

import pytest

from scripts.quality.mutation.check import (
    RECORD,
    ROOT,
    changed_modules,
    compute_score,
    dealt_mutants,
    evaluate,
    load_equivalent,
    load_floors,
    main,
    matching_modules,
    merge_results,
    module_stats,
    mutant_glob,
    mutant_names,
    narrow_config,
    record,
    shard_names,
    source_paths,
)


def test_the_perimeter_is_the_mutmut_source_paths() -> None:
    """The money-moving modules the campaigns mutate exist."""
    paths = source_paths()

    assert "src/italian_payroll_engine/irpef/deduction/rules.py" in paths
    assert all(path.startswith("src/italian_payroll_engine/") for path in paths)


def test_a_module_maps_to_the_pattern_of_its_mutants() -> None:
    """Mutmut names a mutant by the dotted module, then the function."""
    assert (
        mutant_glob("src/italian_payroll_engine/irpef/rules.py")
        == "italian_payroll_engine.irpef.rules.*"
    )


@pytest.mark.parametrize(
    ("module", "expected"),
    [
        ("src/italian_payroll_engine/irpef/rules.py", True),
        ("src/italian_payroll_engine/ledger/models.py", False),
    ],
)
def test_a_module_of_declarations_only_yields_no_mutant(
    module: str, expected: bool
) -> None:
    """The enums of the ledger give mutmut nothing to mutate: no pattern."""
    assert bool(mutant_names(module)) is expected


def test_only_changed_modules_of_the_perimeter_are_selected() -> None:
    """Nothing changed since HEAD; a ref with no common file gives nothing."""
    assert changed_modules("HEAD", source_paths()) == ()


def _meta(root: Path, module: str, codes: dict[str, int | None]) -> None:
    path = root / f"{module}.meta"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"exit_code_by_key": codes}), encoding="utf-8")


def test_the_counts_come_from_each_mutant_of_the_modules(tmp_path: Path) -> None:
    """1 and 3 kill, 0 survives, None did not run, anything else is other."""
    _meta(tmp_path, "src/a.py", {"a.x__1": 1, "a.x__2": 0, "a.x__3": None})
    _meta(tmp_path, "src/b.py", {"b.x__1": 3, "b.x__2": 36})

    stats = module_stats(("src/a.py", "src/b.py"), tmp_path)

    assert stats == {
        "killed": 2,
        "survived": 1,
        "other": 1,
        "not_checked": 1,
        "equivalent": 0,
        "total": 4,
    }
    assert compute_score(stats) == pytest.approx(50.0)


def test_a_module_without_results_is_an_error(tmp_path: Path) -> None:
    """A score over modules that did not run is no score."""
    with pytest.raises(FileNotFoundError):
        module_stats(("src/missing.py",), tmp_path)


def test_no_mutant_scores_zero() -> None:
    """A campaign with no mutants does not pass by accident."""
    assert not compute_score({"killed": 0, "total": 0})


def test_the_core_scores_together_and_each_module_alone(
    tmp_path: Path,
) -> None:
    """A strong module never hides a weak one in the core.

    The core reaches the minimum together, but ``src/weak.py`` misses it
    alone; a floored module is held to its floor only.
    """
    _meta(tmp_path, "src/core.py", {f"c__{i}": 1 for i in range(9)})
    _meta(tmp_path, "src/weak.py", {"w__1": 1, "w__2": 0})
    _meta(tmp_path, "src/handler.py", {"h__1": 1, "h__2": 0})
    _meta(tmp_path, "src/models.py", {})

    scores, failures = evaluate(
        ("src/core.py", "src/weak.py", "src/handler.py", "src/models.py"),
        {"src/handler.py": 50.0},
        80.0,
        tmp_path,
    )

    assert scores["core"]["score"] == pytest.approx(90.9)
    assert scores["src/handler.py"]["score"] == pytest.approx(50.0)
    assert "src/models.py" not in scores
    assert failures == ["src/weak.py: 50.0% is below 80.0%"]


def test_an_equivalent_mutant_is_neither_killed_nor_survived(tmp_path: Path) -> None:
    """A classified mutant leaves the counts; it is reported apart."""
    _meta(tmp_path, "src/a.py", {"a__1": 1, "a__2": 0})

    stats = module_stats(("src/a.py",), tmp_path, frozenset({"a__2"}))

    assert stats["equivalent"] == 1
    assert stats["survived"] == 0
    assert compute_score(stats) == pytest.approx(100.0)


def test_a_floored_module_cannot_fall(tmp_path: Path) -> None:
    """A floored module changed alone is checked against its floor only."""
    _meta(tmp_path, "src/handler.py", {"h__1": 1, "h__2": 0, "h__3": 0})

    scores, failures = evaluate(
        ("src/handler.py",), {"src/handler.py": 50.0}, 93.0, tmp_path
    )

    assert "core" not in scores
    assert failures == ["src/handler.py: 33.3% is below 50.0%"]


def test_every_floor_is_a_module_of_the_perimeter_below_the_minimum() -> None:
    """A floor names a mutated module and stays below the general 93%."""
    floors = load_floors()

    assert set(floors) <= set(source_paths())
    assert all(floor < 93.0 for floor in floors.values())


@pytest.fixture
def written(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    """Point the artifact and the versioned record at a temporary directory.

    Returns:
        The artifact and the versioned record paths; the perimeter is
        ``a.py`` and ``b.py``.
    """
    artifact, versioned = tmp_path / "m" / "score.json", tmp_path / "record.json"
    monkeypatch.setattr("scripts.quality.mutation.check._RECORD_PATH", artifact)
    monkeypatch.setattr("scripts.quality.mutation.check.RECORD", versioned)
    monkeypatch.setattr(
        "scripts.quality.mutation.check.source_paths", lambda: ("a.py", "b.py")
    )
    return artifact, versioned


def test_a_full_campaign_writes_the_versioned_record(
    written: tuple[Path, Path],
) -> None:
    """A check of the whole perimeter is the record the repository vouches for."""
    artifact, versioned = written

    entry = record({"core": {"score": 95.0}}, ("a.py", "b.py"), 93.0, versioned=True)

    assert json.loads(artifact.read_text(encoding="utf-8")) == entry
    assert entry["scope"] == "full"
    assert entry["min_score"] == pytest.approx(93.0)
    assert json.loads(versioned.read_text(encoding="utf-8"))["perimeter"] == [
        "a.py",
        "b.py",
    ]


def test_a_partial_check_is_marked_and_never_versioned(
    written: tuple[Path, Path],
) -> None:
    """Fewer modules than source_paths: a partial artifact, no record.json."""
    artifact, versioned = written

    entry = record({"core": {"score": 95.0}}, ("a.py",), 93.0)

    assert json.loads(artifact.read_text(encoding="utf-8"))["scope"] == "partial"
    assert entry["perimeter"] == ["a.py"]
    assert not versioned.exists()
    with pytest.raises(ValueError, match="whole source_paths"):
        record({}, ("a.py",), 93.0, versioned=True)
    assert not versioned.exists()


@pytest.mark.parametrize(
    ("argv", "perimeter", "scope"),
    [
        ([], ["a.py", "b.py"], "full"),
        (["--modules", "a.*"], ["a.py"], "partial"),
    ],
)
def test_the_command_versions_only_a_run_of_the_whole_perimeter(
    written: tuple[Path, Path],
    monkeypatch: pytest.MonkeyPatch,
    argv: list[str],
    perimeter: list[str],
    scope: str,
) -> None:
    """``make mutation MODULE=GLOB`` scores the matched modules alone."""
    artifact, versioned = written
    monkeypatch.setattr(
        "scripts.quality.mutation.check.matching_modules",
        lambda globs, paths: tuple(p for p in paths if p.startswith(globs[0][0])),
    )
    monkeypatch.setattr(
        "scripts.quality.mutation.check.evaluate", lambda *_a, **_k: ({}, [])
    )
    monkeypatch.setattr(sys, "argv", ["check.py", *argv])

    main()

    entry = json.loads(artifact.read_text(encoding="utf-8"))
    assert entry["perimeter"] == perimeter
    assert entry["scope"] == scope
    assert versioned.exists() is (scope == "full")


def test_modules_matching_no_pattern_is_an_error(
    written: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    """A pattern that selects nothing scores nothing: exit 1, nothing written."""
    artifact, _ = written
    monkeypatch.setattr(
        "scripts.quality.mutation.check.matching_modules", lambda *_a: ()
    )
    monkeypatch.setattr(sys, "argv", ["check.py", "--modules", "nothing.*"])

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 1
    assert not artifact.exists()


@pytest.mark.parametrize(
    ("glob", "expected"),
    [
        (
            "italian_payroll_engine.irpef.rules.*",
            ("src/italian_payroll_engine/irpef/rules.py",),
        ),
        (
            "italian_payroll_engine.irpef.rules.x__marginal_tax__mutmut_1",
            ("src/italian_payroll_engine/irpef/rules.py",),
        ),
        ("italian_payroll_engine.ledger.models.*", ()),
        (
            "italian_payroll_engine.irpef.r*",
            ("src/italian_payroll_engine/irpef/rules.py",),
        ),
    ],
)
def test_a_pattern_selects_the_modules_whose_mutants_it_matches(
    glob: str, expected: tuple[str, ...]
) -> None:
    """The rule of mutmut's filter: fnmatch on the full mutant name."""
    perimeter = (
        "src/italian_payroll_engine/irpef/rules.py",
        "src/italian_payroll_engine/irpef/deduction/rules.py",
        "src/italian_payroll_engine/ledger/models.py",
    )
    assert matching_modules((glob,), perimeter) == expected


def test_every_equivalent_mutant_names_its_module_and_a_reason() -> None:
    """A classification without a reason excuses nothing."""
    globs = tuple(mutant_glob(m).removesuffix("*") for m in source_paths())
    for name, reason in load_equivalent().items():
        assert name.startswith(globs), name
        assert len(reason.split()) >= 5, name


def test_the_versioned_record_is_a_whole_campaign_at_the_minimum_of_ci() -> None:
    """Every module it measured reached the minimum; newer ones are not in it.

    A pull request scores each module it adds or changes, and the release
    runs the whole campaign on its own commit.
    """
    entry = json.loads(RECORD.read_text(encoding="utf-8"))
    workflow = Path(".github/workflows/mutation.yml").read_text(encoding="utf-8")

    assert entry["min_score"] == pytest.approx(93.0)
    assert workflow.count("--min-score 93.0") == 2
    assert len(set(entry["perimeter"])) == len(entry["perimeter"])
    assert "core" in entry["scores"]
    assert set(entry["scores"]) <= {"core", *entry["perimeter"]}
    assert all(s["score"] >= entry["min_score"] for s in entry["scores"].values())


@pytest.mark.parametrize(
    ("mutants", "shards"),
    [
        (0, []),
        (1, ["1/1"]),
        (100, ["1/1"]),
        (101, ["1/2", "2/2"]),
        (5000, [f"{i}/12" for i in range(1, 13)]),
    ],
)
def test_a_shard_takes_100_mutants_and_there_are_twelve_at_most(
    mutants: int, shards: list[str]
) -> None:
    """No shard without a mutant, and none when nothing mutates."""
    assert shard_names(mutants) == shards


def _printed(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], *options: str
) -> str:
    monkeypatch.setattr(sys, "argv", ["check", *options])
    with pytest.raises(SystemExit) as stopped:
        main()
    assert stopped.value.code == 0
    return capsys.readouterr().out


@pytest.mark.parametrize("scope", [("--changed-since", "x"), ()])
def test_the_shards_deal_out_every_mutant_once(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    scope: tuple[str, ...],
) -> None:
    """Together the shards run each mutant of the modules, and no other."""
    modules = source_paths()[:5]
    monkeypatch.setattr(
        "scripts.quality.mutation.check.changed_modules", lambda *_: modules
    )
    monkeypatch.setattr("scripts.quality.mutation.check.source_paths", lambda: modules)
    shards = json.loads(_printed(monkeypatch, capsys, *scope, "--print-shards"))

    dealt = [
        _printed(monkeypatch, capsys, *scope, "--shard", s, "--print-globs").split()
        for s in shards
    ]

    assert len(shards) > 1
    assert max(map(len, dealt)) - min(map(len, dealt)) <= 1
    assert sorted(name for shard in dealt for name in shard) == sorted(
        name for module in modules for name in mutant_names(module)
    )
    metas = _printed(monkeypatch, capsys, *scope, "--shard", "1/2", "--print-meta")
    assert metas.split() == [f"mutants/{m}.meta" for m in modules]


def test_a_dealt_shard_out_of_range_is_refused() -> None:
    """Shard 0 would silently take the last mutant."""
    with pytest.raises(ValueError, match="does not exist"):
        dealt_mutants(("a", "b"), 0, 2)


def _shard_results(tmp_path: Path, *codes: dict[str, int | None]) -> Path:
    for index, by_name in enumerate(codes):
        folder = tmp_path / "shards" / f"shard-{index}"
        folder.mkdir(parents=True)
        (folder / "m.py.meta").write_text(
            json.dumps({"exit_code_by_key": by_name}), encoding="utf-8"
        )
    return tmp_path / "shards"


def test_the_merged_shards_score_as_one_run(tmp_path: Path) -> None:
    """Each mutant keeps the outcome of the one shard that ran it."""
    shards = _shard_results(
        tmp_path, {"a": 1, "b": None, "c": None}, {"a": None, "b": 0, "c": 1}
    )

    merge_results(shards, ("m.py",), tmp_path / "mutants")

    stats = module_stats(("m.py",), tmp_path / "mutants")
    assert (stats["killed"], stats["survived"], stats["not_checked"]) == (2, 1, 0)


@pytest.mark.parametrize("second", [{"a": None, "b": None}, {"a": 1, "b": 0}])
def test_a_mutant_that_did_not_run_exactly_once_is_refused(
    tmp_path: Path, second: dict[str, int | None]
) -> None:
    """A mutant no shard ran, or two shards ran, never passes unseen."""
    shards = _shard_results(tmp_path, {"a": 1, "b": None}, second)

    with pytest.raises(ValueError, match="did not run exactly once"):
        merge_results(shards, ("m.py",), tmp_path / "mutants")


def test_the_command_merges_the_shards_before_the_score(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    """A lost shard is an error of the command, not a score."""
    monkeypatch.setattr(
        "scripts.quality.mutation.check.changed_modules", lambda *_: ("m.py",)
    )
    shards = _shard_results(tmp_path, {"a": 1, "b": None})
    argv = ["check", "--changed-since", "x", "--merge", str(shards)]
    monkeypatch.setattr(sys, "argv", argv)

    with pytest.raises(SystemExit) as stopped:
        main()

    assert stopped.value.code == 1
    assert "1 mutants did not run exactly once" in capsys.readouterr().err


def test_a_narrowed_config_mutates_the_changed_modules_alone(tmp_path: Path) -> None:
    """The rest of pyproject.toml stays as it is."""
    original = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(original, encoding="utf-8")
    kept = source_paths()[1:3]

    narrow_config(kept, pyproject)

    before = tomllib.loads(original)
    before["tool"]["mutmut"]["source_paths"] = list(kept)
    assert tomllib.loads(pyproject.read_text(encoding="utf-8")) == before


def test_a_config_that_cannot_be_narrowed_is_refused(tmp_path: Path) -> None:
    """A list written another way would mutate every module in silence."""
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        '[tool.mutmut]\nsource_paths = ["a.py", "b.py"]\n', encoding="utf-8"
    )

    with pytest.raises(ValueError, match="could not be narrowed"):
        narrow_config(("a.py",), pyproject)


def test_the_command_narrows_to_the_changed_modules(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The workflow narrows the file just before the mutants run."""
    narrowed: list[tuple[str, ...]] = []
    monkeypatch.setattr(
        "scripts.quality.mutation.check.changed_modules", lambda *_: ("m.py",)
    )
    monkeypatch.setattr("scripts.quality.mutation.check.narrow_config", narrowed.append)

    assert not _printed(monkeypatch, capsys, "--changed-since", "x", "--narrow-config")
    assert narrowed == [("m.py",)]


def test_a_shard_is_never_scored_alone(monkeypatch: pytest.MonkeyPatch) -> None:
    """A shard without a --print option is refused, not taken for a result."""
    monkeypatch.setattr(sys, "argv", ["check", "--shard", "1/3"])

    with pytest.raises(SystemExit, match="goes with --print-globs"):
        main()
