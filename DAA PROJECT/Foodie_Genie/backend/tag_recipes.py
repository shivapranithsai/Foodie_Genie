import sqlite3

conn = sqlite3.connect("recipes.db")
c = conn.cursor()

# Add missing columns
try:
    c.execute("ALTER TABLE recipes ADD COLUMN cuisine TEXT")
except sqlite3.OperationalError:
    print("Column 'cuisine' already exists")

try:
    c.execute("ALTER TABLE recipes ADD COLUMN diet TEXT")
except sqlite3.OperationalError:
    print("Column 'diet' already exists")

conn.commit()
conn.close()

print("✅ Added cuisine and diet columns!")
