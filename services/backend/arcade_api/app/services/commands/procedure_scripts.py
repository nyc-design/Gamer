# arcade_api/app/services/commands/procedure_scripts.py

"""The text of the procedure scripts that the Arcade API sends to arcades.

The scripts are written and tested in the Gamer-Arcade repository (`nyc-design/Gamer-Arcade`, `procedures/`), whose build writes one self-contained file per procedure. Those built files are copied into `app/procedures/` of this service, named `<name>@<version>.py`, such as `mount@1.py`, and are committed here. So a deployed Arcade API always sends scripts that were reviewed with it, and needs no network call to get them. A changed procedure gets a new version number and a new file, and the old file stays for the commands that are already queued with it.

No script file has been copied yet.
"""


# STUB: load_procedure_script
def load_procedure_script(procedure: str) -> str:
    """Returns the whole Python file of a procedure, which becomes `SignedCommand.script`.

    `procedure` is the name and version stored on a command, such as "mount@1". Raises `LookupError` when this service has no file for it, which means a command was queued for a procedure that was never copied here.
    """

    raise NotImplementedError
