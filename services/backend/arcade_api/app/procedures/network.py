# /// script
# requires-python = ">=3.12"
# ///
"""network: joins the environment to the user's own tailnet and reports its address there.

Tailscale runs inside the environment, so players reach the arcade from anywhere at one address,
with the Punktfunk client, Moonlight or a browser, and Tailscale picks the path. Its identity is
kept on the data disk, so the user approves an arcade once.

Parameters: `hostname`, the arcade's name in the tailnet (used when it joins); `wait_seconds`, how
long to wait for the user's approval (default 600).

When the arcade is not in a tailnet yet, the script reports a `progress` marker with stage
`needs_approval` and the `url` the user has to open, and then waits. The result has status
`connected` with the arcade's `name` and `addresses` in the tailnet, or `needs_approval` when the
wait ran out; running the procedure again continues from there.
"""

from gamer_lib import *

values = parameters()


def status() -> dict:
    answer = run("tailscale", "status", "--json", check=False)
    if answer.returncode != 0:
        fail("Tailscale is not running in the environment", detail=answer.stderr[-500:])
    return json.loads(answer.stdout)


def connected(state: dict) -> bool:
    return state.get("BackendState") == "Running" and bool(state.get("Self", {}).get("TailscaleIPs"))


def report(state: dict) -> None:
    own = state["Self"]
    mark("result", status="connected", name=own.get("DNSName", "").rstrip("."), addresses=own["TailscaleIPs"])


current = status()
if connected(current):
    report(current)
    raise SystemExit(0)

# "up" waits for the login to finish, so it is given a short time: it starts the login and leaves
# the address to approve it at in the status. The tailnet's DNS settings are not taken over,
# because the environment's own resolver serves the session WebDAV.
hostname = ["--hostname", values["hostname"]] if values.get("hostname") else []
try:
    run("sudo", "tailscale", "up", "--accept-dns=false", "--timeout", "8s", *hostname, check=False, timeout=30)
except subprocess.TimeoutExpired:
    pass
current = status()
if not connected(current):
    url = current.get("AuthURL")
    if not url:
        fail("Tailscale did not offer an address to approve the arcade at", state=current.get("BackendState"))
    mark("progress", stage="needs_approval", url=url)
    if not wait_until(lambda: connected(status()), values.get("wait_seconds", 600), interval_seconds=3):
        mark("result", status="needs_approval", url=url)
        raise SystemExit(0)
    current = status()
report(current)
