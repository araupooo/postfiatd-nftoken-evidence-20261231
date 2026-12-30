# Hosted CI status

- generate-evidence (manual): harness, clean-copy cmp, pin check,
  manifest, tamper-abort step, commits logs + MANIFEST.sha256.
- verify-evidence (push/dispatch): rerun byte-compare,
  sha256sum -c MANIFEST.sha256, tamper-abort step, pin check.
- tamper-abort-expected-failure (manual, .github/workflows/tamper.yml):
  appends to harness.py then runs sha256sum -c MANIFEST.sha256;
  this run is EXPECTED TO FAIL (red) — failure is the evidence that
  tampering is detected. See Actions tab for its run permalink.

No hosted run is claimed beyond the Actions tab. Committed logs/
and MANIFEST.sha256 are output of the generate run that made them.
