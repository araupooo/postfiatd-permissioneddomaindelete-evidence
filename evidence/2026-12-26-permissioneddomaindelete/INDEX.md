# Claim index — PermissionedDomainDelete

Pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`. One row per harness case in `harness/model.py`, in harness order. The harness is synthetic and does not execute postfiatd.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| C1 | `include/xrpl/protocol/detail/transactions.macro:832-834`; `format_required_domain_present` | format ok | verified |
| C2 | `include/xrpl/protocol/detail/transactions.macro:833; src/libxrpl/protocol/STTx.cpp:90-94`; `format_required_domain_absent_rejected` | format_rejected (modelling label, no TER) | verified |
| C3 | `include/xrpl/protocol/detail/transactions.macro:832-834`; `format_no_optional_fields` | exactly one field, soeREQUIRED | verified |
| C4 | `include/xrpl/protocol/detail/transactions.macro:830; src/xrpld/app/tx/detail/Transactor.h:416-420`; `gate_permissioneddomains_off_tem_disabled` | temDISABLED | verified |
| C5 | `include/xrpl/protocol/detail/transactions.macro:830; include/xrpl/protocol/detail/features.macro:59`; `gate_permissioneddomains_on_passes` | gate passes | verified |
| C6 | `src/xrpld/app/tx/detail/Transactor.h:419-426`; `gate_off_precedes_invalid_flag` | temDISABLED, flag not reached | verified |
| C7 | `src/xrpld/app/tx/detail/Transactor.h:419-434`; `gate_off_precedes_zero_domain` | temDISABLED, own preflight not reached | verified |
| C8 | `src/xrpld/app/tx/detail/Transactor.cpp:302-306,87-93`; `flags_zero_pass` | tesSUCCESS | verified |
| C9 | `include/xrpl/protocol/TxFlags.h:60-63`; `flags_fully_canonical_sig_pass` | tesSUCCESS | verified |
| C10 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_with_batch_feature_pass` | tesSUCCESS | verified |
| C11 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_without_batch_feature_invalid` | temINVALID_FLAG | verified |
| C12 | `include/xrpl/protocol/TxFlags.h:63; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_low_bit_invalid` | temINVALID_FLAG | verified |
| C13 | `include/xrpl/protocol/TxFlags.h:60-63`; `flags_bit29_invalid` | temINVALID_FLAG | verified |
| C14 | `src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_all_bits_invalid` | temINVALID_FLAG | verified |
| C15 | `include/xrpl/protocol/TxFlags.h:60-63; src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_both_universal_pass` | tesSUCCESS | verified |
| C16 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:30-32`; `preflight_zero_domain_tem_malformed` | temMALFORMED | verified |
| C17 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:30-34`; `preflight_nonzero_domain_success` | tesSUCCESS | verified |
| C18 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:30-34`; `preflight_domain_one_success` | tesSUCCESS | verified |
| C19 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:30-34; include/xrpl/protocol/detail/sfields.macro:220`; `preflight_domain_max_success` | tesSUCCESS | verified |
| C20 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:30-34,40-44`; `preflight_ignores_existence` | preflight tesSUCCESS; preclaim tecNO_ENTRY | verified |
| C21 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:30-34,49-50`; `preflight_ignores_owner` | preflight tesSUCCESS; preclaim tecNO_PERMISSION | verified |
| C22 | `src/xrpld/app/tx/detail/Transactor.h:425-434`; `flag_invalid_precedes_zero_domain` | temINVALID_FLAG, own preflight not reached | verified |
| C23 | `src/xrpld/app/tx/detail/applySteps.cpp:196-221`; `generic_preclaim_failure_precedes_own` | generic result passthrough | verified |
| C24 | `src/xrpld/app/tx/detail/applySteps.cpp:216-221`; `generic_preclaim_pass_reaches_own` | own preclaim decides (src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:40-44) | verified |
| C25 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:40-44`; `preclaim_not_found_tec_no_entry` | tecNO_ENTRY | verified |
| C26 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:40-50`; `preclaim_not_found_precedes_owner_check` | tecNO_ENTRY (not_found branch) | verified |
| C27 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:49-50`; `preclaim_owner_mismatch_no_permission` | tecNO_PERMISSION | verified |
| C28 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:49-52`; `preclaim_owner_match_success` | tesSUCCESS | verified |
| C29 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:38-53; include/xrpl/protocol/detail/ledger_entries.macro:471-476`; `preclaim_ignores_credentials_and_other_fields` | tesSUCCESS | verified |
| C30 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:67-74`; `apply_dir_remove_false_tef_bad_ledger` | tefBAD_LEDGER | verified |
| C31 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:67-81`; `apply_dir_remove_false_no_decrement_no_erase` | only dir-remove attempt effect | verified |
| C32 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:67-83`; `apply_success_tes` | tesSUCCESS | verified |
| C33 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:67-81`; `apply_success_effect_order` | dirRemove, owner count -1, erase in order | verified |
| C34 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:80`; `apply_owner_count_one_to_zero` | owner count 1 to 0 | verified |
| C35 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:80`; `apply_owner_count_five_to_four` | owner count 5 to 4 | verified |
| C36 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:80`; `apply_owner_count_two_to_one` | owner count 2 to 1 | verified |
| C37 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:67; include/xrpl/ledger/ApplyView.h:353-358`; `apply_dir_remove_keep_root_true` | keepRoot=true | verified |
| C38 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:63-65`; `apply_missing_domain_no_null_guard` | no_null_guard (modelling label, no TER) | verified |
| C39 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:76-80; include/xrpl/beast/utility/instrumentation.h:41`; `apply_missing_owner_assert_no_ter` | assert_no_ter (modelling label, no TER) | verified |
| C40 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:76-79`; `apply_zero_owner_count_assert_no_ter` | assert_no_ter (modelling label, no TER) | verified |
| C41 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:30-32`; `flow_zero_domain_no_effects` | temMALFORMED, no effects | verified |
| C42 | `src/xrpld/app/tx/detail/Transactor.h:416-420`; `flow_gate_off_no_effects` | temDISABLED, no effects | verified |
| C43 | `src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flow_invalid_flag_no_effects` | temINVALID_FLAG, no effects | verified |
| C44 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:40-44`; `flow_preclaim_not_found_no_effects` | tecNO_ENTRY, no effects | verified |
| C45 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:49-50`; `flow_preclaim_no_permission_no_effects` | tecNO_PERMISSION, no effects | verified |
| C46 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:27-84`; `flow_success_full` | tesSUCCESS, three effects | verified |
| C47 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:57-84`; `never_creates_domain_or_credentials` | no creation effect | verified |
| C48 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:57-84`; `never_modifies_credentials_or_owner_field` | exactly three success effects | verified |
| C49 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:57-84`; `never_transfers_or_pays` | no transfer or payment effect | verified |
| C50 | `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:40-44,81`; `second_delete_after_success_no_entry` | tesSUCCESS then tecNO_ENTRY | verified |
