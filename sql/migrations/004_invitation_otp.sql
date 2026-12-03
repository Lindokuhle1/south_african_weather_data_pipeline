BEGIN;

ALTER TABLE user_invitations
    ADD COLUMN otp_hash CHAR(64),
    ADD COLUMN otp_expires_at TIMESTAMPTZ,
    ADD COLUMN otp_attempts INTEGER NOT NULL DEFAULT 0,
    ADD COLUMN otp_verified_at TIMESTAMPTZ;

ALTER TABLE user_invitations
    ADD CONSTRAINT invitation_otp_attempts_check
    CHECK (otp_attempts BETWEEN 0 AND 5);

COMMIT;
