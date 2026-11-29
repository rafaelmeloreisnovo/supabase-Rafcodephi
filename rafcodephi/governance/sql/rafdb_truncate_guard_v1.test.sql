-- SPDX-License-Identifier: Apache-2.0
-- RSC-001: isolated synthetic fixture; UPDATE/DELETE/TRUNCATE rejected.
-- RSC-002: no live table touched; entire transaction rolls back.
-- Run only on a disposable PostgreSQL database with the legacy schema installed.
BEGIN;
CREATE TEMP TABLE rafdb_guard_fixture_v1 (id integer PRIMARY KEY);
INSERT INTO rafdb_guard_fixture_v1 VALUES (1);
CREATE TRIGGER rafdb_fixture_mutation_guard
  BEFORE UPDATE OR DELETE ON rafdb_guard_fixture_v1
  FOR EACH ROW EXECUTE FUNCTION raf_private.rafdb_reject_mutation_v1();
CREATE TRIGGER rafdb_fixture_truncate_guard
  BEFORE TRUNCATE ON rafdb_guard_fixture_v1
  FOR EACH STATEMENT EXECUTE FUNCTION raf_private.rafdb_reject_mutation_v1();
DO $test$
DECLARE
  cmd text;
BEGIN
  FOREACH cmd IN ARRAY ARRAY[
    'UPDATE pg_temp.rafdb_guard_fixture_v1 SET id = 2',
    'DELETE FROM pg_temp.rafdb_guard_fixture_v1',
    'TRUNCATE TABLE pg_temp.rafdb_guard_fixture_v1'
  ] LOOP
    BEGIN
      EXECUTE cmd;
      RAISE EXCEPTION 'RSC-001 failed: mutation accepted';
    EXCEPTION WHEN SQLSTATE '23514' THEN
      NULL;
    END;
    IF (SELECT count(*) FROM pg_temp.rafdb_guard_fixture_v1 WHERE id = 1) <> 1 THEN
      RAISE EXCEPTION 'RSC-001 failed: original fixture lost';
    END IF;
  END LOOP;
END;
$test$;
ROLLBACK;
