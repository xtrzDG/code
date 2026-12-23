-- 1268_campaign_visits
--
-- The founder's outreach page (GET /v1/admin/outreach): who opens the
-- public site by a campaign link and which invoices were paid lately.
--
-- campaign_visits (platform collection): one visit of a public page by a
--   link with a `ref` code or utm_* values (POST /v1/site/campaign-visits):
--   the page, the link's code and campaign, the referring host, the
--   country and browser; never the address. Its rows name no business, so
--   the tenant role holds no privilege on it (1200).
--     (doc_created_at) including the code and country
--                      counts per code (and country) within the last 7 or
--                      30 days, the newest visits, and the daily purge of
--                      visits older than 90 days
-- invoices (business collection): `paid_at` becomes a lookup column, so
--   the paid invoices of every business within a time range are read
--   newest first. Its index is built by 1269 (no-transaction), after which
--   `workshop backfill-lookup --collection invoices --field paid_at` fills
--   the invoices paid before this deploy (until then the page lists the
--   payments made since).
--
-- Online-safe (migrations/README.md): one transaction; campaign_visits is
-- new and empty, so its lookup columns and index are built right here;
-- on invoices only a nullable column and its filling trigger are added
-- (a catalog change, no rewrite).

select workshop.create_platform_collection('campaign_visits');
select workshop.add_lookup_column('campaign_visits', 'referral_code', 'text');
select workshop.add_lookup_column('campaign_visits', 'country_code', 'text');
select workshop.add_lookup_column('campaign_visits', 'created_at', 'bigint');
create index if not exists campaign_visits_doc_created_at_idx
    on workshop.campaign_visits (doc_created_at)
    include (doc_referral_code, doc_country_code);

select workshop.add_lookup_column('invoices', 'paid_at', 'bigint');
