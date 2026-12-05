-- Run these queries individually in a terminal ("Terminal A")
-- To be used after psql is opened
-- Do not execute the whole file at once

-- Experiment 1: Read Committed
-- Demonstrates a non-repeatable read

BEGIN ISOLATION LEVEL READ COMMITTED;

-- A1: Read the original description
SELECT perfume_id, description FROM perfume
    WHERE perfume_id = 'tom-ford-oud-wood';

-- Pause. In Terminal B, do B1: update and COMMIT
-- Then continue below

-- A2: Read same perfume again
SELECT perfume_id, description FROM perfume
    WHERE perfume_id = 'tom-ford-oud-wood';

-- Expected: The description now includes
-- [CONCURRENCY DEMO]
-- READ COMMITTED gives each statement a fresh snapshot

COMMIT;

-- Pause. In Terminal B, perform B2 to restore description
-- Then continue below

-- Experiment 2: Repeatable Read
-- Demonstrtes a consistent transaction snapshot

BEGIN ISOLATION LEVEL REPEATABLE READ;

-- A3: Establish snapshot and read description
SELECT perfume_id, description FROM perfume
    WHERE perfume_id = 'tom-ford-oud-wood';

-- Pause. In Terminal B, perform B3: update and COMMIT
-- Then continue below

-- A4: Read same perfume again
SELECT perfume_id, description FROM perfume
    WHERE perfume_id = 'tom-ford-oud-wood';

-- Expected: Description is unchanged rom A3
-- REPEATABLE READ retains transaction snapshot despite B's update committed

COMMIT;

-- In Terminal B, perform B4 to restore description
