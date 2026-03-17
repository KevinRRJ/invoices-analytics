-- Dimensión clientes
CREATE TABLE dim_cliente (
    dim_cliente_id  SERIAL          PRIMARY KEY,
    customer_id     VARCHAR(20)     NOT NULL UNIQUE,
    customer_name   VARCHAR(100)
);

-- Dimensión items
CREATE TABLE dim_item (
    dim_item_id      SERIAL          PRIMARY KEY,
    item_description VARCHAR(255)    NOT NULL UNIQUE
);

-- Dimensión status
CREATE TABLE dim_status (
    dim_status_id   SERIAL          PRIMARY KEY,
    status          VARCHAR(50)     NOT NULL UNIQUE
);

-- Dimensión fecha
CREATE TABLE dim_fecha (
    dim_fecha_id    SERIAL          PRIMARY KEY,
    fecha_completa  DATE            NOT NULL UNIQUE,
    anio            SMALLINT        NOT NULL,
    mes             SMALLINT        NOT NULL,
    dia             SMALLINT        NOT NULL,
    trimestre       SMALLINT        NOT NULL,
    nombre_mes      VARCHAR(20)     NOT NULL
);

-- Tabla de hechos
CREATE TABLE fact_ventas (
    invoice_id      VARCHAR(20)     PRIMARY KEY,
    dim_cliente_id  INT             REFERENCES dim_cliente(dim_cliente_id),
    dim_item_id     INT             NOT NULL REFERENCES dim_item(dim_item_id),
    dim_status_id   INT             NOT NULL REFERENCES dim_status(dim_status_id),
    dim_fecha_id    INT             REFERENCES dim_fecha(dim_fecha_id),
    qty             SMALLINT        NOT NULL,
    unit_price      NUMERIC(10,2)   NOT NULL,
    total           NUMERIC(12,2)   NOT NULL
);