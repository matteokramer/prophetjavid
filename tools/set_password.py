#!/usr/bin/env python3
"""Sets or changes the password of the password page (GATE in build.py).

Run:  python3 tools/set_password.py

It asks for the new password twice and writes a new check value into build.py.
The password itself is never written to a file. Afterwards run  python3 build.py
and push, and the site asks for the new password. Everyone who had the old one
is asked again.

Pick a password that is used nowhere else. The check value sits in a public
repository, and a short or common password can be worked out from it.
"""
import getpass, pathlib, re, secrets, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402  (only its password maths is used here; importing it writes nothing)


def ask():
    if not sys.stdin.isatty():                      # piped in, for scripts
        return sys.stdin.readline().rstrip("\n")
    first = getpass.getpass("New password: ")
    if getpass.getpass("Once more: ") != first:
        sys.exit("The two did not match. Nothing was changed.")
    return first


def main():
    password = ask()
    if not build.gate_norm(password):
        sys.exit("That password is empty once spaces and hyphens are taken out. Nothing was changed.")
    salt = secrets.token_hex(8)
    check = build.gate_check(password, salt)
    path = ROOT / "build.py"
    source = path.read_text(encoding="utf-8")
    source, a = re.subn(r'^GATE_SALT = ".*"$', f'GATE_SALT = "{salt}"', source, count=1, flags=re.M)
    source, b = re.subn(r'^GATE_HASH = ".*"$', f'GATE_HASH = "{check}"', source, count=1, flags=re.M)
    if a != 1 or b != 1:
        sys.exit("Could not find GATE_SALT and GATE_HASH in build.py. Nothing was changed.")
    path.write_text(source, encoding="utf-8")
    print("New check value written to build.py. Capitals, spaces and hyphens in the password do not matter.")
    print("Now run:  python3 build.py   and push.")


if __name__ == "__main__":
    main()
