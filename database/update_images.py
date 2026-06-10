import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database.db')
conn = sqlite3.connect(db_path)
c = conn.cursor()

c.execute("UPDATE cities SET image='images/izmir/izmir.jpg' WHERE id=3")
c.execute("UPDATE cities SET image='images/canakkale/canakkale.jpg' WHERE id=5")
c.execute("UPDATE cities SET image='images/gaziantep/gaziantep.jpg' WHERE id=6")
c.execute("UPDATE cities SET image='images/nevsehir/nevsehir.jpg' WHERE id=8")
c.execute("UPDATE cities SET image='images/sanliurfa/sanliurfa.jpg' WHERE id=9")
c.execute("UPDATE cities SET image='images/tokat/tokat.jpg' WHERE id=10")
c.execute("UPDATE cities SET image='images/amasya/amasya.jpg' WHERE id=12")

conn.commit()
conn.close()
print("Tamam!")