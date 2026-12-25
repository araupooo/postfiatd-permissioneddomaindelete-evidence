#!/usr/bin/env python3
"""Synthetic branch model of PermissionedDomainDelete at a pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not build or
link any upstream code, and observes no ledger. It mirrors, in pure Python
(standard library only), the branch order read from the pinned source:
feature gate and flag mask in generic preflight, the transactor's own
preflight, generic preclaim checks, the transactor's preclaim, and doApply
effects. Result strings are the TER names used by that source; three labels
("format_rejected", "no_null_guard", "assert_no_ter") are modelling labels
for paths where the source produces no TER at all, and are marked as such
in the report.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
# No getFlagsMask override: base returns tfUniversalMask = ~tfUniversal.
FLAGS_MASK = (~TF_UNIVERSAL) & 0xFFFFFFFF
UINT256_MAX = (1 << 256) - 1

TX_FIELDS = (("sfDomainID", "soeREQUIRED"),)


def format_check(present_fields):
    for name, style in TX_FIELDS:
        if style == "soeREQUIRED" and name not in present_fields:
            return "format_rejected"
    return "format_ok"


def gate(feature_permissioned_domains):
    if not feature_permissioned_domains:
        return "temDISABLED"
    return "tesSUCCESS"


def flag_check(flags, feature_batch=True):
    if flags & FLAGS_MASK:
        return "temINVALID_FLAG"
    if flags & TF_INNER_BATCH_TXN and not feature_batch:
        return "temINVALID_FLAG"
    return "tesSUCCESS"


def own_preflight(domain_id):
    """Zero DomainID is temMALFORMED; any nonzero value passes."""
    if domain_id == 0:
        return "temMALFORMED"
    return "tesSUCCESS"


def preclaim(exists, owner_matches):
    if not exists:
        return ("tecNO_ENTRY", "not_found")
    if not owner_matches:
        return ("tecNO_PERMISSION", "owner_mismatch")
    return ("tesSUCCESS", "ok")


def do_apply(exists, dir_remove_ok, owner_present=True, owner_count=1):
    """Source order: peek+deref, dirRemove(keepRoot=true), owner peek and
    assert, adjustOwnerCount(-1), erase. Missing entry is dereferenced
    with no null guard; missing owner / zero count hits an assert. Both
    paths produce no TER in the source and are labelled, not coded."""
    if not exists:
        return ("no_null_guard", ())
    if not dir_remove_ok:
        return ("tefBAD_LEDGER", ("dir_remove_attempted_keep_root_true",))
    if not owner_present or owner_count == 0:
        return ("assert_no_ter", ("dir_remove_keep_root_true",))
    effects = ("dir_remove_keep_root_true",
               "owner_count_%d_to_%d" % (owner_count, owner_count - 1),
               "erase_domain")
    return ("tesSUCCESS", effects)


def apply_flow(feature=True, flags=0, feature_batch=True, domain_id=75,
               generic_preclaim="tesSUCCESS", exists=True,
               owner_matches=True, dir_remove_ok=True,
               owner_present=True, owner_count=1):
    result = gate(feature)
    if result != "tesSUCCESS":
        return (result, ())
    result = flag_check(flags, feature_batch)
    if result != "tesSUCCESS":
        return (result, ())
    result = own_preflight(domain_id)
    if result != "tesSUCCESS":
        return (result, ())
    if generic_preclaim != "tesSUCCESS":
        return (generic_preclaim, ())
    result, _branch = preclaim(exists, owner_matches)
    if result != "tesSUCCESS":
        return (result, ())
    return do_apply(exists, dir_remove_ok, owner_present, owner_count)


def check(case, detail, condition):
    return {"case": case, "detail": detail, "pass": bool(condition)}


def run_cases():
    cases = []
    add = cases.append

    add(check("format_required_domain_present",
              "sole required field sfDomainID present: format ok",
              format_check({"sfDomainID"}) == "format_ok"))
    add(check("format_required_domain_absent_rejected",
              "required field absent: template construction rejects, no TER",
              format_check(set()) == "format_rejected"))
    add(check("format_no_optional_fields",
              "macro lists exactly one field and it is soeREQUIRED",
              len(TX_FIELDS) == 1 and TX_FIELDS[0][1] == "soeREQUIRED"))
    add(check("gate_permissioneddomains_off_tem_disabled",
              "featurePermissionedDomains off -> temDISABLED",
              gate(False) == "temDISABLED"))
    add(check("gate_permissioneddomains_on_passes",
              "featurePermissionedDomains on -> gate passes",
              gate(True) == "tesSUCCESS"))
    add(check("gate_off_precedes_invalid_flag",
              "gate off plus invalid flag -> temDISABLED, flag not reached",
              apply_flow(feature=False, flags=0x1)[0] == "temDISABLED"))
    add(check("gate_off_precedes_zero_domain",
              "gate off plus zero DomainID -> temDISABLED, own preflight "
              "not reached",
              apply_flow(feature=False, domain_id=0)[0] == "temDISABLED"))
    add(check("flags_zero_pass", "flags=0 passes mask check",
              flag_check(0) == "tesSUCCESS"))
    add(check("flags_fully_canonical_sig_pass",
              "tfFullyCanonicalSig alone passes mask check",
              flag_check(TF_FULLY_CANONICAL_SIG) == "tesSUCCESS"))
    add(check("flags_inner_batch_with_batch_feature_pass",
              "tfInnerBatchTxn with featureBatch on passes both checks",
              flag_check(TF_INNER_BATCH_TXN, True) == "tesSUCCESS"))
    add(check("flags_inner_batch_without_batch_feature_invalid",
              "tfInnerBatchTxn with featureBatch off -> temINVALID_FLAG",
              flag_check(TF_INNER_BATCH_TXN, False) == "temINVALID_FLAG"))
    add(check("flags_low_bit_invalid",
              "flags=0x00000001 -> temINVALID_FLAG",
              flag_check(0x00000001) == "temINVALID_FLAG"))
    add(check("flags_bit29_invalid",
              "flags=0x20000000 (just below universal bits) -> "
              "temINVALID_FLAG",
              flag_check(0x20000000) == "temINVALID_FLAG"))
    add(check("flags_all_bits_invalid",
              "flags=0xFFFFFFFF -> temINVALID_FLAG",
              flag_check(0xFFFFFFFF) == "temINVALID_FLAG"))
    add(check("flags_both_universal_pass",
              "both universal bits with featureBatch on pass",
              flag_check(TF_UNIVERSAL, True) == "tesSUCCESS"))
    add(check("preflight_zero_domain_tem_malformed",
              "DomainID=0 -> temMALFORMED in own preflight",
              own_preflight(0) == "temMALFORMED"))
    add(check("preflight_nonzero_domain_success",
              "nonzero DomainID passes own preflight",
              own_preflight(75) == "tesSUCCESS"))
    add(check("preflight_domain_one_success",
              "DomainID=1 (smallest nonzero) passes own preflight",
              own_preflight(1) == "tesSUCCESS"))
    add(check("preflight_domain_max_success",
              "DomainID=2^256-1 passes own preflight",
              own_preflight(UINT256_MAX) == "tesSUCCESS"))
    add(check("preflight_ignores_existence",
              "nonzero nonexistent DomainID passes preflight; preclaim "
              "gives tecNO_ENTRY",
              own_preflight(75) == "tesSUCCESS"
              and preclaim(False, True)[0] == "tecNO_ENTRY"))
    add(check("preflight_ignores_owner",
              "non-owner submitter passes preflight; owner is a preclaim "
              "matter",
              own_preflight(75) == "tesSUCCESS"
              and preclaim(True, False)[0] == "tecNO_PERMISSION"))
    add(check("flag_invalid_precedes_zero_domain",
              "invalid flag plus zero DomainID -> temINVALID_FLAG, own "
              "preflight not reached",
              apply_flow(flags=0x1, domain_id=0)[0] == "temINVALID_FLAG"))
    add(check("generic_preclaim_failure_precedes_own",
              "generic check failure returned before own preclaim runs",
              apply_flow(generic_preclaim="temBAD_SEQUENCE",
                         exists=False)[0] == "temBAD_SEQUENCE"))
    add(check("generic_preclaim_pass_reaches_own",
              "generic checks pass, own preclaim decides",
              apply_flow(exists=False)[0] == "tecNO_ENTRY"))
    add(check("preclaim_not_found_tec_no_entry",
              "domain entry absent -> tecNO_ENTRY",
              preclaim(False, True) == ("tecNO_ENTRY", "not_found")))
    add(check("preclaim_not_found_precedes_owner_check",
              "absent entry wins over any owner comparison",
              preclaim(False, False)[1] == "not_found"))
    add(check("preclaim_owner_mismatch_no_permission",
              "sfOwner != sfAccount -> tecNO_PERMISSION",
              preclaim(True, False)
              == ("tecNO_PERMISSION", "owner_mismatch")))
    add(check("preclaim_owner_match_success",
              "existing entry and owner match -> tesSUCCESS",
              preclaim(True, True) == ("tesSUCCESS", "ok")))
    add(check("preclaim_ignores_credentials_and_other_fields",
              "accepted credentials, sequence and previous-transaction "
              "fields are never read by preclaim",
              preclaim(True, True)[0] == "tesSUCCESS"))
    add(check("apply_dir_remove_false_tef_bad_ledger",
              "dirRemove false -> tefBAD_LEDGER",
              do_apply(True, False)[0] == "tefBAD_LEDGER"))
    add(check("apply_dir_remove_false_no_decrement_no_erase",
              "dirRemove false: no owner-count change, no erase",
              do_apply(True, False)[1]
              == ("dir_remove_attempted_keep_root_true",)))
    add(check("apply_success_tes",
              "all apply steps pass -> tesSUCCESS",
              do_apply(True, True)[0] == "tesSUCCESS"))
    add(check("apply_success_effect_order",
              "effects in order: dirRemove, owner count -1, erase",
              do_apply(True, True, owner_count=1)[1]
              == ("dir_remove_keep_root_true", "owner_count_1_to_0",
                  "erase_domain")))
    add(check("apply_owner_count_one_to_zero",
              "owner count 1 -> 0 on success",
              "owner_count_1_to_0" in do_apply(True, True, owner_count=1)[1]))
    add(check("apply_owner_count_five_to_four",
              "owner count 5 -> 4 on success (decrement is exactly 1)",
              "owner_count_5_to_4" in do_apply(True, True, owner_count=5)[1]))
    add(check("apply_owner_count_two_to_one",
              "owner count 2 -> 1 on success",
              "owner_count_2_to_1" in do_apply(True, True, owner_count=2)[1]))
    add(check("apply_dir_remove_keep_root_true",
              "dirRemove called with keepRoot=true on the owner directory",
              do_apply(True, True)[1][0] == "dir_remove_keep_root_true"))
    add(check("apply_missing_domain_no_null_guard",
              "peeked domain dereferenced for sfOwnerNode with no null "
              "check; preclaim is the only existence gate",
              do_apply(False, True) == ("no_null_guard", ())))
    add(check("apply_missing_owner_assert_no_ter",
              "owner entry missing after dirRemove: assert path, no TER, "
              "erase not reached",
              do_apply(True, True, owner_present=False)
              == ("assert_no_ter", ("dir_remove_keep_root_true",))))
    add(check("apply_zero_owner_count_assert_no_ter",
              "owner count 0 after dirRemove: assert path, no TER",
              do_apply(True, True, owner_count=0)[0] == "assert_no_ter"))
    add(check("flow_zero_domain_no_effects",
              "temMALFORMED propagates, preclaim and doApply never run",
              apply_flow(domain_id=0) == ("temMALFORMED", ())))
    add(check("flow_gate_off_no_effects",
              "temDISABLED propagates with no effects",
              apply_flow(feature=False) == ("temDISABLED", ())))
    add(check("flow_invalid_flag_no_effects",
              "temINVALID_FLAG propagates with no effects",
              apply_flow(flags=0x2) == ("temINVALID_FLAG", ())))
    add(check("flow_preclaim_not_found_no_effects",
              "tecNO_ENTRY propagates, doApply never runs",
              apply_flow(exists=False) == ("tecNO_ENTRY", ())))
    add(check("flow_preclaim_no_permission_no_effects",
              "tecNO_PERMISSION propagates, doApply never runs",
              apply_flow(owner_matches=False) == ("tecNO_PERMISSION", ())))
    add(check("flow_success_full",
              "gate, flags, preflight, preclaim and apply all pass",
              apply_flow()[0] == "tesSUCCESS" and len(apply_flow()[1]) == 3))
    success_effects = do_apply(True, True, owner_count=2)[1]
    add(check("never_creates_domain_or_credentials",
              "success effects contain no creation of any entry",
              not any("create" in e for e in success_effects)))
    add(check("never_modifies_credentials_or_owner_field",
              "success effects touch no credential or owner field; "
              "exactly three effects",
              len(success_effects) == 3))
    add(check("never_transfers_or_pays",
              "success effects contain no transfer or payment",
              not any("transfer" in e or "pay" in e
                      for e in success_effects)))
    add(check("second_delete_after_success_no_entry",
              "after a successful erase the entry is absent, so a repeat "
              "delete reaches preclaim not-found",
              apply_flow()[0] == "tesSUCCESS"
              and preclaim(False, True)[0] == "tecNO_ENTRY"))

    return cases


def main():
    results = run_cases()
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    compact = json.dumps(results, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(compact.encode("utf-8")).hexdigest()
    payload = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    sys.stdout.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    sys.stderr.write(
        "synthetic model only: postfiatd was not executed\n")
    if passed == total:
        sys.stderr.write(
            "HARNESS PASS: %d/%d cases passed\n" % (passed, total))
    else:
        sys.stderr.write(
            "HARNESS FAIL: %d/%d cases passed\n" % (passed, total))
    sys.stderr.write("digest: %s\n" % digest)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
