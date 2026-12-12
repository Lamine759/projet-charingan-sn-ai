-- Initialisation de la base de données PostgreSQL pour CHARINGAN-SN-AI

CREATE TABLE IF NOT EXISTS chat_sessions (
    id VARCHAR(120) PRIMARY KEY,
    title VARCHAR(255) NOT NULL DEFAULT 'Nouvelle session',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS conversation_messages (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(120) NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    agent VARCHAR(50),
    model VARCHAR(100),
    content TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_messages_session_id ON conversation_messages(session_id);
CREATE INDEX IF NOT EXISTS idx_messages_created_at ON conversation_messages(created_at);

INSERT INTO chat_sessions (id, title)
VALUES ('session-principale', 'Session de démonstration')
ON CONFLICT (id) DO NOTHING;
