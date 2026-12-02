-- SPDX-License-Identifier: Apache-2.0
-- Change notice: additive successor to rafdb_federated_events_v1.DRAFT.sql.
-- RSC-001: reject TRUNCATE using the existing mutation rejector.
-- RSC-002: review only; always roll back; never run against a live ledger.
-- RSC-003: preserve original schema, data, grants and upstream license.
BEGIN;
CREATE TRIGGER rafdb_event_no_truncate_v1
  BEFORE TRUNCATE ON raf_private.rafdb_federated_events_v1
  FOR EACH STATEMENT EXECUTE FUNCTION raf_private.rafdb_reject_mutation_v1();
ROLLBACK;
