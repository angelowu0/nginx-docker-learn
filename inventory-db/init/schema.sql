CREATE TABLE IF NOT EXISTS product_stock (
    product_id INTEGER PRIMARY KEY,
    sku        TEXT NOT NULL,
    quantity   INTEGER NOT NULL
);

INSERT INTO product_stock (product_id, sku, quantity) VALUES
    (42, 'WIDGET-RED-M', 17),
    (7,  'GADGET-BLUE-L', 3)
ON CONFLICT (product_id) DO NOTHING;
