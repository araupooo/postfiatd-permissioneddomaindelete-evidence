# PermissionedDomainDelete evidence pack

Source evidence for the `PermissionedDomainDelete` transaction (type 63) in
`postfiatorg/postfiatd` at pinned commit
`0085a1ff885d6a446369cf73a4430f75af22be55`. The report covers the
transaction format and its single required field, the
`featurePermissionedDomains` gate, the base flag mask that admits no
transaction-specific flag bits, the zero-DomainID preflight rejection, the
two ordered preclaim checks (existence, owner), and the apply path
(directory removal with keepRoot=true, owner-count decrement, entry erase)
with its guard failures, plus result codes, negative cases, and
limitations. A synthetic standard-library harness mirrors that branch order
in 50 cases; it does not execute postfiatd and observes no ledger.

Evidence lives in `evidence/2026-12-26-permissioneddomaindelete/`:
`REPORT.md` (cited analysis), `INDEX.md` (one row per harness case),
`harness/model.py`, `logs/harness.json` and `logs/harness.log` (unedited
harness output), `scripts/verify-upstream-pin.sh` (fresh-fetch anchor
check against the pinned commit), `clean-clone-transcript.txt`, and
`MANIFEST.sha256` covering seven files.

CI (`.github/workflows/ci.yml`) runs on push and manual dispatch: it
reruns the harness and asserts overall pass while printing
passed/total/digest, verifies the upstream pin anchors, checks the
manifest, confirms that a one-byte tamper of `REPORT.md` in a copy is
detected, and reruns the harness plus manifest check in a clean clone of
the pushed commit. `.github/workflows/tamper-abort.yml` is a manual
expected-failure workflow performing the same tamper check on its own.

See `ci-evidence.md` for the local verification record and the hosted
verification placeholder to be completed after push.
