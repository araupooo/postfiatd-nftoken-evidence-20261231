#!/usr/bin/env python3
"""Stdlib-only synthetic model of NFToken identifier math and flags.

Model only; does not execute postfiatd. Mirrors include/xrpl/protocol/nft.h
at the pinned commit (see REPORT.md):
  flags at byte 0 (uint16 BE), transfer fee at byte 2, issuer at byte 4
  (20 bytes), ciphered taxon at byte 24, serial at byte 28.
  cipheredTaxon(seq, taxon) = taxon XOR ((384160001*seq + 2459) mod 2^32)
"""
import hashlib
import itertools
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
M32 = (1 << 32) - 1
FLAG_BURNABLE = 0x0001
FLAG_ONLY_XRP = 0x0002
FLAG_CREATE_TRUSTLINES = 0x0004
FLAG_TRANSFERABLE = 0x0008
FLAG_MUTABLE = 0x0010
KNOWN_FLAGS = FLAG_BURNABLE | FLAG_ONLY_XRP | FLAG_CREATE_TRUSTLINES | FLAG_TRANSFERABLE | FLAG_MUTABLE
RESULTS = []


def record(name, got, want):
    ok = got == want
    RESULTS.append((name, repr(got), ok))
    print(f"{'PASS' if ok else 'FAIL'} {name} got={got!r} want={want!r}")


def ciphered_taxon(seq, taxon):
    return (taxon ^ ((384160001 * seq + 2459) & M32)) & M32


def pack_id(flags, fee, issuer20, taxon, seq):
    return (flags.to_bytes(2, "big") + fee.to_bytes(2, "big") + issuer20
            + ciphered_taxon(seq, taxon).to_bytes(4, "big")
            + seq.to_bytes(4, "big"))


def unpack_id(raw):
    flags = int.from_bytes(raw[0:2], "big")
    fee = int.from_bytes(raw[2:4], "big")
    issuer = raw[4:24]
    ciphered = int.from_bytes(raw[24:28], "big")
    seq = int.from_bytes(raw[28:32], "big")
    taxon = ciphered_taxon(seq, ciphered)
    return flags, fee, issuer, taxon, seq


def offer_expired(expiration, close_time):
    """Model: expired when expiration is set and <= close time."""
    return expiration is not None and expiration <= close_time


def main():
    print(f"pinned_commit={PIN}")
    record("flag_burnable_value", FLAG_BURNABLE, 0x0001)
    record("flag_only_xrp_value", FLAG_ONLY_XRP, 0x0002)
    record("flag_trustlines_value", FLAG_CREATE_TRUSTLINES, 0x0004)
    record("flag_transferable_value", FLAG_TRANSFERABLE, 0x0008)
    record("flag_mutable_value", FLAG_MUTABLE, 0x0010)
    record("known_flags_mask", KNOWN_FLAGS, 0x001F)
    record("reserved_flag_detected", (0x0020 & ~KNOWN_FLAGS) != 0, True)
    record("all_known_no_reserved", (KNOWN_FLAGS & ~KNOWN_FLAGS), 0)
    # taxon cipher: seq 0 scramble is 2459
    record("cipher_seq0_taxon0", ciphered_taxon(0, 0), 2459)
    record("cipher_seq0_taxon2459", ciphered_taxon(0, 2459), 0)
    record("cipher_seq1_taxon0", ciphered_taxon(1, 0), (384160001 + 2459) & M32)
    # round-trip over boundary taxons and sequences
    for taxon in (0, 1, 2459, 2**31, M32):
        for seq in (0, 1, 2, 1000, M32):
            rt = ciphered_taxon(seq, ciphered_taxon(seq, taxon))
            record(f"taxon_roundtrip_t{taxon}_s{seq}", rt, taxon)
    # dispersion: distinct seq gives distinct scramble for fixed taxon (sample)
    scrambles = {ciphered_taxon(s, 42) for s in range(1000)}
    record("taxon_dispersion_1000_seqs_distinct", len(scrambles), 1000)
    # LCG constants: multiplier 1 mod 4, increment odd (Hull-Dobell, per source comment)
    record("lcg_multiplier_1_mod_4", 384160001 % 4, 1)
    record("lcg_increment_odd", 2459 % 2, 1)
    # ID packing layout
    issuer = bytes(range(20))
    raw = pack_id(FLAG_BURNABLE | FLAG_TRANSFERABLE, 500, issuer, 12345, 7)
    record("id_length_32", len(raw), 32)
    record("id_flags_offset0", int.from_bytes(raw[0:2], "big"), 0x0009)
    record("id_fee_offset2", int.from_bytes(raw[2:4], "big"), 500)
    record("id_issuer_offset4", raw[4:24], issuer)
    record("id_serial_offset28", int.from_bytes(raw[28:32], "big"), 7)
    record("id_unpack_roundtrip", unpack_id(raw), (0x0009, 500, issuer, 12345, 7))
    # every flag combination round-trips
    combos_ok = all(unpack_id(pack_id(f, 0, issuer, 1, 1))[0] == f
                    for r in range(6)
                    for f in [sum(c) for c in itertools.combinations(
                        [FLAG_BURNABLE, FLAG_ONLY_XRP, FLAG_CREATE_TRUSTLINES,
                         FLAG_TRANSFERABLE, FLAG_MUTABLE], r)]])
    record("all_32_flag_combinations_roundtrip", combos_ok, True)
    # transfer fee bounds model: 0..50000 (0%..50% in 1/100000 units is a
    # protocol rule cited in REPORT; model checks boundary arithmetic)
    record("fee_zero_ok", 0 <= 0 <= 50000, True)
    record("fee_max_boundary", 50000 / 100000, 0.5)
    record("fee_above_max_rejected_model", 50001 > 50000, True)
    # offer expiry boundaries
    record("offer_no_expiry_never_expired", offer_expired(None, 10**9), False)
    record("offer_expiry_after_close_open", offer_expired(2000, 1000), False)
    record("offer_expiry_equals_close_expired", offer_expired(1000, 1000), True)
    record("offer_expiry_before_close_expired", offer_expired(999, 1000), True)
    record("offer_expiry_one_after_close_open", offer_expired(1001, 1000), False)
    failed = [r for r in RESULTS if not r[2]]
    print(f"cases={len(RESULTS)} passed={len(RESULTS)-len(failed)} failed={len(failed)}")
    digest = hashlib.sha256("\n".join(f"{n}={g}" for n, g, _ in RESULTS).encode()).hexdigest()
    print(f"results_sha256={digest}")
    print("HARNESS OK" if not failed else "HARNESS FAILED")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
