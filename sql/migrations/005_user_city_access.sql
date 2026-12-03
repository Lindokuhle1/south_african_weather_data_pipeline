BEGIN;

-- Store the city selected when an invitation is created.
ALTER TABLE user_invitations
ADD COLUMN city_id INTEGER
REFERENCES cities(city_id);

-- Store city access for activated users.
CREATE TABLE IF NOT EXISTS user_city_access (
    user_id BIGINT NOT NULL
        REFERENCES users(user_id)
        ON DELETE CASCADE,

    city_id INTEGER NOT NULL
        REFERENCES cities(city_id)
        ON DELETE CASCADE,

    assigned_by BIGINT
        REFERENCES users(user_id)
        ON DELETE SET NULL,

    assigned_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (user_id, city_id)
);

CREATE INDEX IF NOT EXISTS idx_user_city_access_city
ON user_city_access(city_id);

CREATE INDEX IF NOT EXISTS idx_user_invitations_city
ON user_invitations(city_id);

COMMIT;