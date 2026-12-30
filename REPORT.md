# NFToken identifier math and flags in postfiatd — technical report

Pinned upstream commit: `0085a1ff885d6a446369cf73a4430f75af22be55`
(postfiatorg/postfiatd). Citations read in the GitHub blob view of
that pinned tree. `harness.py` is a synthetic model only; it does
not execute postfiatd.

## Source map (include/xrpl/protocol/nft.h at the pin)

- `nft.h:53-57` — flag constants: `flagBurnable=0x0001`,
  `flagOnlyXRP=0x0002`, `flagCreateTrustLines=0x0004`,
  `flagTransferable=0x0008`, `flagMutable=0x0010`.
- `nft.h:59-66` — `getFlags`: uint16 big-endian at byte offset 0.
- `nft.h:68-75` — `getTransferFee`: uint16 BE at byte offset 2.
- `nft.h:77-84` — `getSerial`: uint32 BE at byte offset 28.
- `nft.h:86-107` — `cipheredTaxon(seq, taxon)`: taxon XOR
  `((384160001*seq)+2459)` (mod 2^32); comments cite Hull-Dobell
  (multiplier 1 mod 4, increment odd) and warn changing the
  constants is a breaking change.
- `nft.h:109-119` — `getTaxon`: ciphered taxon at byte offset 24,
  reversed by applying the XOR a second time.
- `nft.h:121-125` — `getIssuer`: AccountID at byte offset 4.

## Claims modelled

1. Flag values and known-flag mask 0x001F; bits outside are reserved.
2. Taxon cipher exact values (seq 0 scramble = 2459) and XOR
   round-trip over boundary taxons/sequences incl. 2^32-1.
3. Dispersion: 1000 distinct scrambles for 1000 sequences (sample).
4. LCG constants satisfy Hull-Dobell conditions (m=1 mod 4, c odd).
5. NFTokenID 32-byte layout offsets 0/2/4/24/28, pack/unpack
   round-trip, all 32 flag combinations round-trip.
6. Transfer-fee boundary arithmetic (model bound 0..50000).
7. Offer-expiry comparison model: no expiration never expires;
   expiration <= close time is expired; one tick after is open.

## Evidence

`logs/harness.log` (unedited, full results SHA-256),
`logs/clean-copy.log` (byte-identical), `logs/tamper.log`,
`MANIFEST.sha256`, `bash verify_upstream.sh`, `INDEX.md`,
`ci-evidence.md`, CI workflows.

## Scope limits

Identifier/flag/expiry-comparison model only; mint/burn transaction
validation, page/mask accounting, and offer ledger-object rules are
cited as context, not reproduced.
