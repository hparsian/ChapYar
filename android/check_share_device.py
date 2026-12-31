"""Check Android package resolution without launching an app or sending files."""
import subprocess
import sys

PACKAGE = "io.github.hparsian.chapyar"
TYPES = ("image/jpeg", "image/png", "image/webp", "image/*",
         "application/pdf", "application/octet-stream", "*/*")


def query(action, mime):
    # Keep wildcards literal in the remote Android shell.
    command = ("cmd package query-activities --components --user current "
               f"-a android.intent.action.{action} -c android.intent.category.DEFAULT "
               f"-t '{mime}' -p {PACKAGE}")
    return subprocess.run(["adb", "shell", command], check=True, text=True,
                          capture_output=True, timeout=10).stdout


def check(resolve):
    missing = []
    for action in ("SEND", "SEND_MULTIPLE"):
        for mime in TYPES:
            lines = {line.strip() for line in resolve(action, mime).splitlines()}
            if not lines.intersection({PACKAGE + "/.MainActivity",
                                       PACKAGE + "/" + PACKAGE + ".MainActivity"}):
                if "No activities found" not in lines:
                    raise ValueError("Unexpected package manager response")
                missing.append((action, mime))
    return missing


if __name__ == "__main__":
    try:
        failures = check(query)
    except (OSError, subprocess.SubprocessError, ValueError):
        sys.exit("Inconclusive: check adb, device authorization and query-activities support.")
    for case in failures:
        print("Missing:", *case)
    print("Missing targets:", len(failures), "of", 2 * len(TYPES))
    sys.exit(bool(failures))
