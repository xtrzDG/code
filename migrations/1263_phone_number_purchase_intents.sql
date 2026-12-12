-- Own account inventory is a platform collection. An outstanding receipt
-- survives erasure of tenant rows until the carrier purchase is accounted for.
-- Online-safe: this transaction creates an empty table and its standard indexes.
select workshop.create_platform_collection('phone_number_purchase_intents');
