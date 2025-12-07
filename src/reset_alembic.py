import sqlite3
conn = sqlite3.connect('./database/users.db')
cur = conn.cursor()
cur.execute("DROP TABLE IF EXISTS alembic_version;")
conn.commit()
conn.close()
print("yaay")