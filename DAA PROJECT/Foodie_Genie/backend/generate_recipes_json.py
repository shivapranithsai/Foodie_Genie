# generate_recipes_json.py
import json
import random

cuisines = ["Indian", "Italian", "Chinese", "Mexican", "American"]
diets = ["Vegetarian", "Non-Vegetarian", "Vegan"]

ingredients_pool = [
    "chicken", "paneer", "rice", "tomato", "onion", "garlic", "ginger",
    "butter", "cheese", "flour", "egg", "potato", "carrot", "peas",
    "capsicum", "spinach", "broccoli", "pasta", "beef", "fish", "shrimp",
    "milk", "yogurt", "lentils", "beans", "corn", "mushroom", "tofu",
    "cabbage", "pepper", "salt", "oil", "chili", "coriander", "cumin"
]

dish_names = [
    "Curry", "Fry", "Masala", "Soup", "Salad", "Biryani", "Sandwich",
    "Pasta", "Rice Bowl", "Tacos", "Pizza", "Stir Fry", "Gravy",
    "Wrap", "Roll", "Burger", "Noodles"
]

def generate_recipe(id_num):
    cuisine = random.choice(cuisines)
    diet = random.choice(diets)
    
    # Ensure diet matches ingredients (vegetarian won't have chicken/beef/fish etc.)
    if diet == "Vegetarian":
        allowed_ingredients = [i for i in ingredients_pool if i not in ["chicken", "beef", "fish", "shrimp"]]
    elif diet == "Vegan":
        allowed_ingredients = [i for i in ingredients_pool if i not in ["chicken", "beef", "fish", "shrimp", "milk", "yogurt", "butter", "cheese", "egg"]]
    else:
        allowed_ingredients = ingredients_pool
    
    ingredients = random.sample(allowed_ingredients, k=random.randint(4, 8))
    
    name = f"{random.choice(ingredients).capitalize()} {random.choice(dish_names)}"
    
    return {
        "id": id_num,
        "name": name,
        "cuisine": cuisine,
        "diet": diet,
        "ingredients": ingredients
    }

def generate_dataset(n=1000):
    recipes = [generate_recipe(i+1) for i in range(n)]
    with open("recipes.json", "w", encoding="utf-8") as f:
        json.dump(recipes, f, indent=2, ensure_ascii=False)
    print(f"✅ Generated {n} recipes into recipes.json")

if __name__ == "__main__":
    generate_dataset(1000)
