# Schema 2 migration and compatibility

Newly created user profiles use exactly four primary Markdown summaries and topic-organized evidences. No profiles are bundled. Old local profiles require deliberate migration and preserved snapshots; this packaging change does not migrate them.

The migration helper prepares an external draft, preserves the full original under .internal/legacy, copies original claims byte-for-byte and adds explicit provenance fields without guessing unknown authorship. Review is required before library.py update publishes it. Publication snapshots the old version; active state is unchanged until explicit adoption. Tests verify preservation and old-snapshot resolution. See the synthetic schema tests in evaluation/schema-v2.

New installations read both schema1 (missing schema_version) and schema2. Unsupported future schema versions produce an upgrade message. Older installed code is not guaranteed to read schema2; End echo before updating installed skill code, then migrate/adopt only when requested. The live testing project was not touched.

The four summaries are intentionally short. Emotional content is self-described/attributed/inferred with context or unknown; psychology is observed behavior/decision patterns, not clinical inference. All detailed work/events/communication lives under evidences. Whole blogs and recordings are not copied. Audio remains deferred.
