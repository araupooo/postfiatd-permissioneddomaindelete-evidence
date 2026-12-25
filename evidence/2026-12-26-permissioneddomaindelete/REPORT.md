# PermissionedDomainDelete — source evidence report

Pinned upstream: `postfiatorg/postfiatd` at commit `0085a1ff885d6a446369cf73a4430f75af22be55`. Every line citation
below was taken from a local checkout of that commit with `grep -n` / direct reading; no other source was used for
line numbers.

Labels: [FAKTA] is a fact read directly from the pinned source, with its citation. [ANALISIS] is modelled inference
about how those facts compose. [ESTIMASI] is a numeric example computed from a stated rule, not a measured value. The
accompanying harness (`harness/model.py`) is synthetic: it does not execute postfiatd, builds and links no upstream
code, and observes no ledger. It mirrors branch order only.

Source-proven vs modelled vs unproven: sections A1–A6 state source-proven branch behaviour with citations, with
[ANALISIS]/[ESTIMASI] lines marking composition and arithmetic. The harness cases are modelled executions of that
branch order, not executions of upstream code. Anything about consensus, fees actually claimed, reserve amounts, or
behaviour at another commit is unproven / not executed here (section A7).

## A1. Format, feature gate, and flags

- [FAKTA] The transaction type is `ttPERMISSIONED_DOMAIN_DELETE`, numeric type 63, handled by class
  `PermissionedDomainDelete` (`include/xrpl/protocol/detail/transactions.macro:828`).
- [FAKTA] The macro entry marks the type `Delegation::delegatable`
  (`include/xrpl/protocol/detail/transactions.macro:829`), gates it on `featurePermissionedDomains`
  (`include/xrpl/protocol/detail/transactions.macro:830`), and assigns `noPriv`
  (`include/xrpl/protocol/detail/transactions.macro:831`).
- [FAKTA] The format lists exactly one transaction-specific field, `{sfDomainID, soeREQUIRED}`, and no optional
  fields (`include/xrpl/protocol/detail/transactions.macro:832-834`).
- [FAKTA] `sfDomainID` is a UINT256 field, code 34 (`include/xrpl/protocol/detail/sfields.macro:220`).
- [FAKTA] Transaction construction applies the type template and may throw (`src/libxrpl/protocol/STTx.cpp:90-94`); a
  missing required field is therefore rejected before any result code exists.
- [ANALISIS] The harness labels that outcome `format_rejected`; it is a modelling label, not a TER from the source.
- [FAKTA] `PermissionedDomains` is declared `Supported::yes` with `VoteBehavior::DefaultNo`
  (`include/xrpl/protocol/detail/features.macro:59`).
- [FAKTA] Generic preflight looks up the transaction's feature and returns `temDISABLED` when that feature is not
  enabled (`src/xrpld/app/tx/detail/Transactor.h:416-420`).
- [FAKTA] That gate runs before the generic flag and account checks in `preflight1`
  (`src/xrpld/app/tx/detail/Transactor.h:422-426`), so a disabled feature masks an invalid flag and a zero DomainID.
- [FAKTA] The transactor defines no `checkExtraFeatures` override, so the base implementation returning `true`
  applies (`src/xrpld/app/tx/detail/Transactor.h:375-379`); there is no second feature gate specific to this type.
- [FAKTA] The transactor also defines no `getFlagsMask` override (its header declares only `preflight`, `preclaim`,
  and `doApply`, `src/xrpld/app/tx/detail/PermissionedDomainDelete.h:37-44`), so the base implementation returning
  `tfUniversalMask` applies (`src/xrpld/app/tx/detail/Transactor.cpp:302-306`).
- [FAKTA] `tfUniversalMask` is `~tfUniversal` (`include/xrpl/protocol/TxFlags.h:63`), and `tfUniversal` is
  `tfFullyCanonicalSig | tfInnerBatchTxn` (`include/xrpl/protocol/TxFlags.h:60-62`).
- [ANALISIS] No transaction-specific flag bit is therefore permitted: the only flag bits that can pass the mask are
  the two universal bits.
- [ESTIMASI] `tfUniversal` evaluates to `0xC0000000`, so the mask evaluates to `0x3FFFFFFF`; flags `0x00000001`,
  `0x20000000`, and `0xFFFFFFFF` all intersect the mask, while `0x00000000`, `0x80000000`, and `0xC0000000` do not.
- [FAKTA] Generic `preflight0` returns `temINVALID_FLAG` when `ctx.tx.getFlags() & flagMask` is nonzero
  (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`).
- [FAKTA] Separately, `preflight1` returns `temINVALID_FLAG` when `tfInnerBatchTxn` is set but `featureBatch` is not
  enabled (`src/xrpld/app/tx/detail/Transactor.cpp:234-235`); the universal bit passing the mask is not by itself
  sufficient.
- [FAKTA] The class uses the `Normal` consequences factory
  (`src/xrpld/app/tx/detail/PermissionedDomainDelete.h:30`).
- [FAKTA] The ledger entry it deletes is `ltPERMISSIONED_DOMAIN`, code `0x0082`
  (`include/xrpl/protocol/detail/ledger_entries.macro:470`), with required `sfOwner`, `sfSequence`,
  `sfAcceptedCredentials`, `sfOwnerNode`, `sfPreviousTxnID`, and `sfPreviousTxnLgrSeq`
  (`include/xrpl/protocol/detail/ledger_entries.macro:471-476`).
- [FAKTA] `sfOwner` is ACCOUNT code 2 and `sfAccount` is ACCOUNT code 1
  (`include/xrpl/protocol/detail/sfields.macro:325`, `include/xrpl/protocol/detail/sfields.macro:324`);
  `sfOwnerNode` is UINT64 code 4 (`include/xrpl/protocol/detail/sfields.macro:142`).

## A2. Preflight

- [FAKTA] The transactor's own `preflight` reads `sfDomainID` and returns `temMALFORMED` when it equals
  `beast::zero`, otherwise `tesSUCCESS` (`src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:30-34`).
- [ANALISIS] Zero is the only DomainID value this stage rejects: `1` and `2^256-1` both pass, and existence and
  ownership are not consulted here.
- [FAKTA] Ordering around it is fixed by generic dispatch: feature gate, extra-features check, `preflight1` (which
  includes the flag-mask check), then the transactor's `preflight`, then `preflight2`
  (`src/xrpld/app/tx/detail/Transactor.h:419-434`).
- [ANALISIS] An invalid flag therefore masks a zero DomainID (`temINVALID_FLAG` fires first), and a disabled feature
  masks both.

## A3. Preclaim

- [FAKTA] Before the transactor's preclaim runs, generic dispatch performs sequence, prior-transaction/last-ledger,
  signature, fee, and permission checks, returning early on any failure
  (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`).
- [ANALISIS] A generic failure therefore precedes and masks every domain-specific outcome below; the harness models
  it as a passthrough.
- [FAKTA] Step 1: the domain entry is read directly by key `{ltPERMISSIONED_DOMAIN, domain}` — the DomainID is the
  entry key itself, with no hashing keylet — and a missing entry returns `tecNO_ENTRY`
  (`src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:40-44`).
- [FAKTA] Step 2: after an assert that `sfOwner` and `sfAccount` are present
  (`src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:46-48`), if `sfOwner` on the entry differs from
  `sfAccount` on the transaction, the result is `tecNO_PERMISSION`
  (`src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:49-50`).
- [FAKTA] Otherwise preclaim returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:52`).
- [ANALISIS] The order is observable: not-found masks owner mismatch, because the owner comparison needs the entry.
  There is no third domain-specific check: accepted credentials, sequence, and previous-transaction fields on the
  entry (`include/xrpl/protocol/detail/ledger_entries.macro:472-476`) are never read here.
- [ANALISIS] A repeat delete after a successful erase therefore reaches step 1 with no entry and returns
  `tecNO_ENTRY`; deletion is not idempotent-success.

## A4. Apply: guards

- [FAKTA] `doApply` asserts `sfDomainID` is present, then peeks the entry by `{ltPERMISSIONED_DOMAIN,
  ctx_.tx.at(sfDomainID)}` and immediately dereferences it for `sfOwnerNode`
  (`src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:59-65`).
- [FAKTA] There is no null check on the peeked entry before that dereference
  (`src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:63-65`).
- [ANALISIS] Preclaim step 1 is therefore the only existence gate; a missing entry at apply time has no TER in this
  source. The harness labels that path `no_null_guard` rather than inventing a code.
- [FAKTA] The entry is removed from the owner's directory with `dirRemove(keylet::ownerDir(account_), page,
  slePd->key(), true)`; a `false` return logs a fatal message and yields `tefBAD_LEDGER`, a branch the source marks
  `LCOV_EXCL_START`/`LCOV_EXCL_STOP` (`src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:67-74`).
- [FAKTA] The final `true` argument is `keepRoot` (`include/xrpl/ledger/ApplyView.h:353-358`), so an emptied root
  directory page is retained by this call.
- [FAKTA] `keylet::ownerDir` hashes the account ID under the OWNER_DIR namespace into an `ltDIR_NODE` key
  (`src/libxrpl/protocol/Indexes.cpp:376-379`).
- [ANALISIS] On the `tefBAD_LEDGER` path neither the owner-count adjustment nor the erase below has run yet; the
  directory removal attempt is the only effect.
- [FAKTA] There is no apply-time re-check of owner equality: `doApply` never compares `sfOwner` with `account_`
  (`src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:57-84`).
- [ANALISIS] Owner equality is enforced exactly once, in preclaim step 2.

## A5. Apply: effects on success

- [FAKTA] After directory removal succeeds, the owner account entry is peeked and asserted present with a nonzero
  `sfOwnerCount` (`src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:76-79`).
- [FAKTA] `XRPL_ASSERT` has assert semantics in this source
  (`include/xrpl/beast/utility/instrumentation.h:41`), so a missing owner entry or a zero owner count at that point
  produces no TER; the harness labels that path `assert_no_ter`.
- [ANALISIS] That assert sits after the directory removal, so on that path the directory entry is already removed
  while the domain entry is not yet erased.
- [FAKTA] The owner's count is then adjusted by exactly `-1` via `adjustOwnerCount(view(), ownerSle, -1,
  ctx_.journal)`, the domain entry is erased with `view().erase(slePd)`, and the function returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp:80-83`).
- [ANALISIS] Effect order on success is fixed: directory removal, owner-count decrement, entry erase. No other
  mutation is performed. (Note the decrement precedes the erase here.)
- [ESTIMASI] An owner count of 1 becomes 0; 2 becomes 1; 5 becomes 4. The decrement is exactly one regardless of
  how many credentials the domain accepted.
- [ANALISIS] Negative space: this transactor never creates a domain or credential entry, never modifies the accepted
  credentials or owner field, never transfers value, and never deletes any other entry. Its complete success effect
  list is the three steps above.

## A6. Result codes and negative cases

- [FAKTA] `tesSUCCESS` is code 0 (`include/xrpl/protocol/TER.h:244`); `tecNO_PERMISSION` is 139 and `tecNO_ENTRY`
  is 140 (`include/xrpl/protocol/TER.h:305-306`).
- [FAKTA] `temMALFORMED` is -299 (`include/xrpl/protocol/TER.h:87`); `temINVALID_FLAG` and `temDISABLED` are tem
  codes listed at `include/xrpl/protocol/TER.h:111` and `include/xrpl/protocol/TER.h:114`.
- [FAKTA] `tefBAD_LEDGER` sits in the tef range after `tefFAILURE = -199` (`include/xrpl/protocol/TER.h:166-170`).
- [ANALISIS] Complete negative-case map, in the order the checks can first fire: missing required field
  (construction rejection, no TER); feature off (`temDISABLED`); any non-universal flag bit, or inner-batch bit
  without `featureBatch` (`temINVALID_FLAG`); zero DomainID (`temMALFORMED`); generic preclaim failure
  (passthrough); entry absent (`tecNO_ENTRY`); non-owner submitter (`tecNO_PERMISSION`); directory removal failure
  (`tefBAD_LEDGER`); missing owner entry or zero owner count after directory removal (assert, no TER).
- [FAKTA] The upstream test suite exercises the headline paths: a non-owner delete gives `tecNO_PERMISSION`, a
  nonexistent domain gives `tecNO_ENTRY`, a wrong flag gives `temINVALID_FLAG`, a zero domain gives `temMALFORMED`,
  and a successful owner delete returns the owner count from 1 to 0 with the object gone
  (`src/test/app/PermissionedDomains_test.cpp:482-515`).

## A7. Limitations

- [ANALISIS] This report covers one transactor and the generic dispatch immediately around it. Fee claiming,
  sequence handling, signature validation, and delegate permission contents are modelled only as ordering
  passthroughs, not analysed.
- [ANALISIS] The harness is a synthetic branch model: it does not execute postfiatd, does not serialize
  transactions, and observes no ledger, so it cannot evidence consensus, fee, or reserve behaviour. Reserve release
  in particular is inferred only from the owner-count decrement, not measured.
- [ANALISIS] The `tefBAD_LEDGER` branch is marked `LCOV_EXCL_START`/`LCOV_EXCL_STOP` in the source; it is modelled
  from the code text, with no claim that upstream tests reach it.
- [ANALISIS] The missing-entry-at-apply path, the missing-owner/zero-count assert path, and the
  missing-required-field path produce no TER in the source; all three harness labels for them are modelling labels,
  flagged wherever they appear.
- [FAKTA] All citations are to the single pinned commit named at the top; behaviour at any other commit is out of
  scope.
