# Overture addresses by country (release 2026-11-18.0), queried 2026-12-07

Query (DuckDB 1.x/2.0.1 with httpfs, scratch venv):
SELECT country, count(*) FROM read_parquet('s3://overturemaps-us-west-2/release/2026-11-18.0/theme=addresses/type=address/*', hive_partitioning=1) GROUP BY country ORDER BY 2 DESC;

Result: 41 countries, 475,239,461 addresses in total. India (IN): 0 rows.
Top: US 126,202,222; BR 89,887,635; MX 30,726,687; IT 26,841,754; FR 26,055,980. Smallest: PF 2,000. Asia present: JP, TW, HK, SG only.
