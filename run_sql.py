import duckdb, re
c = duckdb.connect()
c.sql("CREATE VIEW o AS SELECT * FROM 'data/orders_clean.parquet'")
c.sql("CREATE VIEW log AS SELECT * FROM read_csv_auto('data/cleaning_log.csv')")
out = '# Answer table\n'
for block in re.split(r'(?=^-- Q\d+)', open('sql/questions.sql').read(), flags=re.M):
    if not block.strip(): continue
    q = block.split('\n')[0][3:]
    res = c.sql(block).df().to_string(index=False)
    print(q); print(res)
    out += f'\n## {q}\n```\n{res}\n```\n```sql\n{block.split(chr(10),1)[1].strip()}\n```\n'
open('answers.md','w').write(out)
