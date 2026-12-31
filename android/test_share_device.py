"""Synthetic package-manager responses only. No connected device required."""
from check_share_device import PACKAGE, check

short = PACKAGE + "/.MainActivity\n"
full = PACKAGE + "/" + PACKAGE + ".MainActivity\n"
assert check(lambda action, mime: short if action == "SEND" else full) == []
assert check(lambda action, mime: "No activities found\n"
             if action == "SEND_MULTIPLE" and mime == "application/pdf"
             else short) == [("SEND_MULTIPLE", "application/pdf")]
for response in ("", "Unknown command", "other/.MainActivity"):
    try:
        check(lambda action, mime: response)
    except ValueError:
        continue
    raise AssertionError("Unexpected output must be inconclusive")
