# Hosted CI status

- generate-evidence (manual): harness, clean-copy cmp, pin check,
  manifest, tamper-abort, commits logs + MANIFEST.sha256.
- verify-evidence (push/dispatch): rerun byte-compare,
  sha256sum -c MANIFEST.sha256, tamper-abort, pin check.

No hosted run is claimed beyond the Actions tab. Committed logs/
and MANIFEST.sha256 are output of the generate run that made them.
