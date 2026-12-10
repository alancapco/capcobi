-- Load data from CSV files into PostgreSQL
-- Files are automatically available in /docker-entrypoint-initdb.d/

-- Load independent tables first
\echo 'Loading customers...'
COPY customers FROM '/docker-entrypoint-initdb.d/customers.csv' WITH (FORMAT csv, HEADER true, QUOTE '"', ESCAPE '"', DELIMITER ',');

\echo 'Loading merchants...'
COPY merchants FROM '/docker-entrypoint-initdb.d/merchants.csv' WITH (FORMAT csv, HEADER true, QUOTE '"', ESCAPE '"', DELIMITER ',');

\echo 'Loading branches...'
COPY branches FROM '/docker-entrypoint-initdb.d/branches.csv' WITH (FORMAT csv, HEADER true, QUOTE '"', ESCAPE '"', DELIMITER ',');

-- Load tables with dependencies
\echo 'Loading accounts...'
COPY accounts FROM '/docker-entrypoint-initdb.d/accounts.csv' WITH (FORMAT csv, HEADER true, QUOTE '"', ESCAPE '"', DELIMITER ',');

\echo 'Loading cards...'
COPY cards FROM '/docker-entrypoint-initdb.d/cards.csv' WITH (FORMAT csv, HEADER true, QUOTE '"', ESCAPE '"', DELIMITER ',');

\echo 'Loading loans...'
COPY loans FROM '/docker-entrypoint-initdb.d/loans.csv' WITH (FORMAT csv, HEADER true, QUOTE '"', ESCAPE '"', DELIMITER ',');

\echo 'Data loading complete! Table counts:'
SELECT 'customers' as table_name, COUNT(*) as row_count FROM customers
UNION ALL
SELECT 'merchants', COUNT(*) FROM merchants
UNION ALL
SELECT 'branches', COUNT(*) FROM branches
UNION ALL
SELECT 'accounts', COUNT(*) FROM accounts
UNION ALL
SELECT 'cards', COUNT(*) FROM cards
UNION ALL
SELECT 'loans', COUNT(*) FROM loans
UNION ALL
SELECT 'transactions', COUNT(*) FROM transactions;

\echo ''
\echo '✅ Capco Banking Database loaded successfully!'
\echo 'Connect with: psql -h localhost -p 5432 -U capco -d banking'
