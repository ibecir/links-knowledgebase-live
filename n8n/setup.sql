-- The database role n8n uses for Link Manager. It can read what the workflows need and
-- update only a link's health and title. Safe to run again, e.g. to change the password.
--
--   psql -d linkknoledgebase -v password="$N8N_DB_PASSWORD" -f n8n/setup.sql

\set ON_ERROR_STOP on
\if :{?password}
\else
  \echo 'Set a password: -v password=...'
  \quit
\endif

SELECT 'CREATE ROLE n8n_link_manager'
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'n8n_link_manager') \gexec

ALTER ROLE n8n_link_manager LOGIN PASSWORD :'password';

GRANT USAGE ON SCHEMA public TO n8n_link_manager;
GRANT SELECT ON links TO n8n_link_manager;
GRANT SELECT (id, email) ON users TO n8n_link_manager;
GRANT UPDATE (health, health_detail, health_checked_at, title) ON links TO n8n_link_manager;
