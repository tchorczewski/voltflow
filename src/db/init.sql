CREATE TABLE IF NOT EXISTS dayaheadprices (
    time_utc TIMESTAMP NOT NULL,
    time_dk TIMESTAMP NOT NULL,
    price_area VARCHAR(10) NOT NULL,
    day_ahead_price_dkk NUMERIC(10,6) NOT NULL,
    day_ahead_price_eur NUMERIC(10,6) NOT NULL,
    PRIMARY KEY (time_utc, price_area)
);