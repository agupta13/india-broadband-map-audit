"""Ookla open data (github.com/teamookla/ookla-open-data), one quarter's parquet file:
count tiles and tests inside India's bounding box, and the distribution of tests per tile.
Box: lat 6.5-35.7, lon 68.1-97.4 (includes parts of neighbours; a coarse check only).
Usage: python ookla_india.py <parquet file>   (needs duckdb)"""
import sys, duckdb
f = sys.argv[1]
q = f"""SELECT count(*) tiles, sum(tests) tests, sum(devices) devices,
  quantile_cont(tests,0.5) med_tests, avg(CASE WHEN tests=1 THEN 1.0 ELSE 0 END) share_one_test,
  avg(CASE WHEN tests<5 THEN 1.0 ELSE 0 END) share_lt5, max(tests) max_tests,
  sum(avg_d_kbps*tests)/sum(tests)/1000.0 test_weighted_mean_dl_mbps
FROM read_parquet('{f}') WHERE tile_y BETWEEN 6.5 AND 35.7 AND tile_x BETWEEN 68.1 AND 97.4"""
cols = ['tiles','tests','devices','median tests/tile','share tiles with 1 test','share <5','max tests','test-weighted mean download Mbps']
for c, v in zip(cols, duckdb.sql(q).fetchall()[0]): print(f'{c}: {v}')
print('world tiles/tests:', duckdb.sql(f"SELECT count(*), sum(tests) FROM read_parquet('{f}')").fetchall()[0])
print('schema:', [d[0] for d in duckdb.sql(f"DESCRIBE SELECT * FROM read_parquet('{f}')").fetchall()])
# Delhi box around the MySpeed default point
print('tiles within 0.01 deg of 28.5658,77.197:', duckdb.sql(f"SELECT quadkey, tests, devices, avg_d_kbps FROM read_parquet('{f}') WHERE abs(tile_y-28.5658)<0.01 AND abs(tile_x-77.197)<0.01").fetchall())
