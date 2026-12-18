"""Tests for load_procedure_script, which gives the text of a procedure script that is sent to an arcade."""

import pytest

from app.models.contracts.procedure_contracts import PROCEDURE_VERSIONS
from app.services.sessions.command_methods import load_procedure_script

# The command kinds that have no script yet.
KINDS_WITHOUT_A_SCRIPT = {"install"}


@pytest.mark.parametrize(
    "procedure",
    [
        f"{kind}@{version}"
        for kind, version in PROCEDURE_VERSIONS.items()
        if kind not in KINDS_WITHOUT_A_SCRIPT
    ],
)
def test_every_queued_procedure_has_a_self_contained_script(procedure: str) -> None:
    script = load_procedure_script(procedure)

    # The line is gone as a line of code. The helpers' own description still mentions it.
    assert "\nfrom gamer_lib import *\n" not in script
    assert "def mark(" in script

    # The script is valid Python as one file.
    compile(script, f"{procedure}.py", "exec")


@pytest.mark.parametrize(
    "procedure", ["mount@99", "install@1", "mount", "../main@1", "gamer_lib"]
)
def test_a_procedure_without_a_script_is_a_lookup_error(procedure: str) -> None:
    with pytest.raises(LookupError):
        load_procedure_script(procedure)
