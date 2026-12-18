-- Run this migration against the existing todo_database.
-- Existing users receive the Employee role.
-- Existing users have NULL password_hash and must complete a secure
-- password-reset process before they can log in.
-- Do not assign a default password or store plaintext passwords.

ALTER TABLE users
    ADD COLUMN IF NOT EXISTS password_hash VARCHAR(255);

ALTER TABLE users
    ADD COLUMN IF NOT EXISTS role VARCHAR(20) NOT NULL DEFAULT 'employee';

-- Optional constraint to restrict role values.
ALTER TABLE users
    ADD CONSTRAINT users_role_check
    CHECK (role IN ('admin', 'employee'));
