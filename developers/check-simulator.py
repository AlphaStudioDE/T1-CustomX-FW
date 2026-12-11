"""Regression checks against the published Windows stdio simulator. No USB access."""
from pathlib import Path
import subprocess
import sys
import tempfile


def main(executable):
    with tempfile.TemporaryDirectory() as storage, subprocess.Popen(
        [str(Path(executable).resolve()), storage, "--simulate"], text=True,
        encoding="ascii", stdin=subprocess.PIPE, stdout=subprocess.PIPE,
    ) as proc:
        def check(command, expected):
            proc.stdin.write(command + "\n")
            proc.stdin.flush()
            actual = proc.stdout.readline().strip()
            if actual != expected:
                raise AssertionError(f"{command}: expected {expected!r}, got {actual!r}")

        try:
            check("LS1 BEGIN retry 9 F67086DC", "LS1 OK BEGIN 0")
            check("LS1 RECORD 0 1000 1000 600 0", "LS1 OK RECORD 1")
            check("LS1 RECORD 0 1000 1000 600 0", "LS1 OK RECORD 1")
            check("LS1 RECORD 0 1001 1000 600 0", "LS1 ERR sequence")
            check("LS1 RECORD 2 3000 1000 600 0", "LS1 ERR sequence")
            check("LS1 COMMIT", "LS1 ERR incomplete")
            check("LS1 BEGIN retry 9 F67086DC", "LS1 OK BEGIN 1")
            for i in range(1, 9):
                check(f"LS1 RECORD {i} {(i+1)*1000} 1000 600 0", f"LS1 OK RECORD {i+1}")
            check("LS1 COMMIT", "LS1 OK COMMIT")
            check("LS1 VERIFY retry F67086DC", "LS1 OK VERIFY")
            check("LS1 START other", "LS1 ERR job-mismatch")
            check("LS1 CLEAR JOB retry", "LS1 OK CLEAR")
        finally:
            proc.stdin.close()
    print("PASS: duplicate, conflict, skipped index, incomplete commit, resume, verify, job identity")


if __name__ == "__main__":
    main(sys.argv[1])
