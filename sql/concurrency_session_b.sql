-- Run these queries individually in a 2nd terminal ("Terminal B")
-- To be used after psql is opened
-- Do not execute the whole file at once

-- B0: Save the original description for restoration
-- TEMP tables are private to this database session
CREATE TEMP TABLE concurrency_backup AS
SELECT perfume_id, description FROM perfume
    WHERE perfume_id = 'tom-ford-oud-wood';

-- Experiment 1: Read Committed
-- Run B1 after Session A completes A1

-- B1: Update and commit the description
BEGIN;

UPDATE perfume
SET description = COALESCE(description, '')
                  || ' [CONCURRENCY DEMO]'
    WHERE perfume_id = 'tom-ford-oud-wood';

COMMIT;

-- Return to Session A for A2 and its COMMIT


-- B2: Restore the original description after A commits
UPDATE perfume p
SET description = b.description FROM concurrency_backup b
    WHERE p.perfume_id = b.perfume_id;

-- Experiment 2: Repetable Read
-- Run B3 after Session A completes A3


-- B3: Update and commit again
BEGIN;

UPDATE perfume
SET description = COALESCE(description, '')
                  || ' [CONCURRENCY DEMO]'
    WHERE perfume_id = 'tom-ford-oud-wood';

COMMIT;

-- Return to Session A for A4 and its COMMIT


-- B4: Restore the original description
UPDATE perfume p
SET description = b.description FROM concurrency_backup b
    WHERE p.perfume_id = b.perfume_id;

-- Remove the temporary backup
DROP TABLE concurrency_backup;
