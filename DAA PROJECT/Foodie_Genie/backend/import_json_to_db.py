import sqlite3
import os
import random

DB_FILE = "recipes.db"

# Reset the database
if os.path.exists(DB_FILE):
    os.remove(DB_FILE)

# Connect to SQLite
conn = sqlite3.connect(DB_FILE)
c = conn.cursor()

# Create table with cuisine and diet columns
c.execute("""
CREATE TABLE recipes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    ingredients TEXT NOT NULL,
    instructions TEXT NOT NULL,
    cuisine TEXT,
    diet TEXT
)
""")

# Sample pools for generating fake recipes
ingredients_pool = {
    "Indian": ["paneer", "dal", "rice", "masala", "garam masala", "butter", "garlic naan", "chili"],
    "Italian": ["pasta", "tomato", "basil", "mozzarella", "olive oil", "parmesan", "garlic bread"],
    "Mexican": ["tortilla", "beans", "salsa", "avocado", "corn", "jalapeno", "queso", "lime"],
    "American": ["burger", "fries", "chicken wings", "cheese", "bbq sauce", "bacon", "eggs"],
    "Chinese": ["noodles", "soy sauce", "ginger", "spring onion", "dumplings", "chili oil"],
}

diet_map = {
    "paneer": "Vegetarian",
    "dal": "Vegetarian",
    "pasta": "Vegetarian",
    "burger": "Non-Vegetarian",
    "chicken": "Non-Vegetarian",
    "fish": "Non-Vegetarian",
    "beans": "Vegan",
    "avocado": "Vegan",
    "tofu": "Vegan"
}

def guess_diet(ingredients):
    for ing in ingredients:
        for key, value in diet_map.items():
            if key in ing.lower():
                return value
    return "Vegetarian"  # default fallback

recipes = []

# Generate 1000+ fake recipes
for i in range(1000):
    cuisine = random.choice(list(ingredients_pool.keys()))
    chosen_ingredients = random.sample(ingredients_pool[cuisine], k=min(4, len(ingredients_pool[cuisine])))
    diet = guess_diet(chosen_ingredients)

    recipe = (
        f"{cuisine} Dish {i+1}",
        ", ".join(chosen_ingredients),
        f"Cook {', '.join(chosen_ingredients)} together. Serve hot.",
        cuisine,
        diet
    )
    recipes.append(recipe)

# Insert into DB
c.executemany("INSERT INTO recipes (name, ingredients, instructions, cuisine, diet) VALUES (?, ?, ?, ?, ?)", recipes)

conn.commit()
conn.close()

print(f"Inserted {len(recipes)} recipes into {DB_FILE}")
