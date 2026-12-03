
BEGIN;

CREATE TABLE IF NOT EXISTS user_invitations (
    invitation_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    email VARCHAR(255) NOT NULL,

    role VARCHAR(20) NOT NULL DEFAULT 'viewer'
        CHECK (
            role IN (
                'super_admin',
                'admin',
                'analyst',
                'viewer'
            )
        ),

    token_hash CHAR(64) NOT NULL UNIQUE,

    expires_at TIMESTAMPTZ NOT NULL,

    accepted_at TIMESTAMPTZ,
    revoked_at TIMESTAMPTZ,

    created_by BIGINT NOT NULL
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT invitation_status_check
        CHECK (
            NOT (
                accepted_at IS NOT NULL
                AND revoked_at IS NOT NULL
            )
        )
);

-- Only one outstanding invitation per email.
CREATE UNIQUE INDEX IF NOT EXISTS idx_pending_invitation_email
ON user_invitations (LOWER(email))
WHERE accepted_at IS NULL
AND revoked_at IS NULL;

-- Support expiry and token lookups.
CREATE INDEX IF NOT EXISTS idx_invitation_expiry
ON user_invitations (expires_at);

COMMIT;
