
BEGIN;

-- Change the default role for newly registered users.
ALTER TABLE users
ALTER COLUMN role SET DEFAULT 'viewer';

-- Remove the existing two-role constraint.
ALTER TABLE users
DROP CONSTRAINT IF EXISTS users_role_check;

-- Convert existing normal users to the new viewer role.
-- Existing administrators remain administrators.
UPDATE users
SET role = 'viewer'
WHERE role = 'user';

-- Allow the four application roles.
ALTER TABLE users
ADD CONSTRAINT users_role_check
CHECK (
    role IN (
        'super_admin',
        'admin',
        'analyst',
        'viewer'
    )
);

COMMIT;
