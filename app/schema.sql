DROP TABLE IF EXISTS stock_data;

CREATE TABLE stock_data (
    date DATE PRIMARY KEY,
    high NUMERIC,
    low NUMERIC,
    open NUMERIC,
    close NUMERIC,
    volume BIGINT
);