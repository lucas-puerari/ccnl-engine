"""Versions of the italian-payroll-engine library and of its bundled data.

The library version is read from the installed package metadata, so it
always matches the ``project.version`` of ``pyproject.toml``.  It is
distinct from the *knowledge base* version exposed at
``italian_payroll_engine.bundle_version``: the library version changes when the
engine code changes, while the knowledge version changes when the bundled
datasets change.  A payroll result records the knowledge version in
``bundle_version``; a persisted state records both as its producer, for
audit, and is read back by a later engine or knowledge release, which keeps
that producer: only its schema version is checked, and an earlier schema is
migrated to the current one.
"""

from importlib.metadata import version

from italian_payroll_engine.bundle.loaders import bundle_version

#: Library (engine) version.
__version__ = version("italian-payroll-engine")

#: Version of the bundled data: its series and the digest of its manifest.
__bundle_version__ = bundle_version()
