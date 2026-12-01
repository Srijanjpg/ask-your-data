\set ON_ERROR_STOP on
\getenv app_password CI_DB_PASSWORD

BEGIN;

CREATE ROLE north_manager NOLOGIN;
CREATE ROLE national_analyst NOLOGIN;

CREATE ROLE north_app
    LOGIN INHERIT PASSWORD :'app_password'
    IN ROLE north_manager;

CREATE ROLE national_app
    LOGIN INHERIT PASSWORD :'app_password'
    IN ROLE national_analyst;

COMMIT;