#!/usr/bin/env bash
# Official image runs this only while initializing an empty, owned volume.
# Do not enable shell tracing or psql query echo: passwords must remain private.
set -eu
export PGPASSWORD="$(cat /run/secrets/bootstrap_password)"
export TC_API_PASSWORD="$(cat /run/secrets/api_password)"
export TC_MIGRATION_PASSWORD="$(cat /run/secrets/migration_password)"
export TC_ALLOCATOR_PASSWORD="$(cat /run/secrets/allocator_password)"

if ! psql -X -q -w -h /var/run/postgresql -p 5432 -U tc_local_admin -d postgres -v ON_ERROR_STOP=1 >/dev/null 2>&1 <<'SQL'
\getenv api_password TC_API_PASSWORD
\getenv migration_password TC_MIGRATION_PASSWORD
\getenv allocator_password TC_ALLOCATOR_PASSWORD
SELECT format('CREATE ROLE tc_api LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD %L', :'api_password')
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'tc_api') \gexec
SELECT format('CREATE ROLE tc_migration LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD %L', :'migration_password')
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'tc_migration') \gexec
SELECT format('CREATE ROLE tc_test_allocator LOGIN NOINHERIT NOSUPERUSER CREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD %L', :'allocator_password')
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'tc_test_allocator') \gexec
DO $guard$
BEGIN
    IF EXISTS (
        SELECT FROM pg_roles WHERE rolname IN ('tc_api', 'tc_migration', 'tc_test_allocator')
        AND (rolsuper OR rolcreaterole OR rolreplication OR rolbypassrls OR NOT rolcanlogin
             OR rolcreatedb <> (rolname = 'tc_test_allocator'))
    ) OR EXISTS (
        SELECT FROM pg_auth_members WHERE member IN
        (SELECT oid FROM pg_roles WHERE rolname IN ('tc_api', 'tc_migration', 'tc_test_allocator'))
    ) THEN RAISE EXCEPTION 'Unexpected local role state'; END IF;
END
$guard$;
SELECT 'CREATE DATABASE travel_concierge_dev OWNER tc_migration TEMPLATE template0'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'travel_concierge_dev') \gexec
SELECT 'CREATE DATABASE travel_concierge_test_admin OWNER tc_test_allocator TEMPLATE template0'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'travel_concierge_test_admin') \gexec
DO $guard$
BEGIN
    IF EXISTS (
        SELECT FROM pg_database d JOIN pg_roles r ON r.oid = d.datdba
        WHERE (d.datname = 'travel_concierge_dev' AND r.rolname <> 'tc_migration')
           OR (d.datname = 'travel_concierge_test_admin' AND r.rolname <> 'tc_test_allocator')
    ) THEN RAISE EXCEPTION 'Unexpected local database owner'; END IF;
END
$guard$;
REVOKE ALL ON DATABASE postgres, template1 FROM PUBLIC;
REVOKE ALL ON DATABASE travel_concierge_dev, travel_concierge_test_admin FROM PUBLIC;
GRANT CONNECT ON DATABASE travel_concierge_dev TO tc_api;
ALTER DATABASE travel_concierge_dev SET timezone = 'UTC';
ALTER DATABASE travel_concierge_test_admin SET timezone = 'UTC';
\connect travel_concierge_dev
REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO tc_api;
\connect travel_concierge_test_admin
REVOKE ALL ON SCHEMA public FROM PUBLIC;
SQL
then
    echo 'Local role initialization failed; inspect ownership/configuration before retrying.' >&2
    exit 1
fi
unset PGPASSWORD TC_API_PASSWORD TC_MIGRATION_PASSWORD TC_ALLOCATOR_PASSWORD
echo 'Local roles initialized; no application tables or migrations were created.'
