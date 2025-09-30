import sqlite3
import json

DB_FILE = "recipes.db"
JSON_FILE = "recipes.json"

def main():
    # Connect to DB
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    # Load recipes from JSON
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        recipes = json.load(f)

    # Insert recipes and ingredients
    for recipe in recipes:
        name = recipe.get("name", "Unnamed Recipe")
        steps = "|".join(recipe.get("steps", ["No steps provided"])) if "steps" in recipe else "No steps provided"
        ingredients = recipe.get("ingredients", [])

        # Insert into recipes table
        c.execute("INSERT INTO recipes (name, steps) VALUES (?, ?)", (name, steps))
        recipe_id = c.lastrowid

        # Insert each ingredient
        for ing in ingredients:
            c.execute("INSERT INTO ingredients (recipe_id, name) VALUES (?, ?)", (recipe_id, ing))

    conn.commit()
    conn.close()
    print(f"Imported {len(recipes)} recipes and their ingredients into the database.")

if __name__ == "__main__":
    main()
