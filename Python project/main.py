RECIPES_FILE = "recipes.txt"
INGREDIENTS_FILE = "ingredients.txt"
STEPS_FILE = "steps.txt"

def clean_text(prompt):
    while True:
        value = input(prompt).strip()
        if value == "":
            print("Input cannot be empty. Try again.")
        elif "|" in value:
            print("The | character is not allowed.")
        else:
            return value

def read_int(prompt, low, high):
    while True:
        try:
            value = int(input(prompt).strip())
            if value < low or value > high:
                print("Enter a number from", low, "to", high)
            else:
                return value
        except ValueError:
            print("Please enter a whole number.")

def read_quantity(prompt):
    while True:
        try:
            value = float(input(prompt).strip())
            if value <= 0:
                print("Quantity must be greater than zero.")
            else:
                return value
        except ValueError:
            print("Enter a valid number, such as 1 or 0.5.")

def load_data(filename):
    records = []
    try:
        file = open(filename, "r")
        for line in file:
            line = line.strip()
            if line != "":
                records.append(line.split("|"))
        file.close()
    except FileNotFoundError:
        # On the first run, if a missing collection found then it means it is empty collection
        pass
    return records

def save_data(filename, records):
    file = open(filename, "w")
    for record in records:
        file.write("|".join(str(value) for value in record) + "\n")
    file.close()

def save_all(recipes, ingredients, steps):
    save_data(RECIPES_FILE, recipes)
    save_data(INGREDIENTS_FILE, ingredients)
    save_data(STEPS_FILE, steps)

def next_recipe_id(recipes):
    largest = 0
    for recipe in recipes:
        try:
            number = int(recipe[0][1:])
            if number > largest:
                largest = number
        except (ValueError, IndexError):
            pass
    return "R" + str(largest + 1).zfill(2)

def find_recipe(recipes, recipe_id):
    for recipe in recipes:
        if recipe[0].lower() == recipe_id.lower():
            return recipe
    return None

def recipe_ingredients(ingredients, recipe_id):
    result = []
    for item in ingredients:
        if item[0].lower() == recipe_id.lower():
            result.append(item)
    return result

def recipe_steps(steps, recipe_id):
    result = []
    for step in steps:
        if step[0].lower() == recipe_id.lower():
            result.append(step)
    result.sort(key=lambda item: int(item[1]))
    return result

def read_ingredients():
    items = []
    count = read_int("Number of ingredients: ", 1, 50)
    for number in range(count):
        print("Ingredient", number + 1)
        quantity = read_quantity("  Quantity: ")
        unit = clean_text("  Unit (cup, tbsp, pcs, g, ml...): ")
        name = clean_text("  Ingredient name: ").lower()
        items.append([quantity, unit, name])
    return items

def read_steps():
    items = []
    count = read_int("Number of steps: ", 1, 50)
    for number in range(count):
        instruction = clean_text("  Step " + str(number + 1) + ": ")
        items.append(instruction)
    return items

def add_recipe(recipes, ingredients, steps):
    print("\n--- ADD RECIPE ---")
    recipe_id = next_recipe_id(recipes)
    name = clean_text("Recipe name: ")
    cuisine = clean_text("Cuisine: ")
    prep = read_int("Preparation time in minutes: ", 1, 10000)
    servings = read_int("Number of servings: ", 1, 1000)
    new_ingredients = read_ingredients()
    new_steps = read_steps()

    recipes.append([recipe_id, name, cuisine, str(prep), str(servings)])
    for item in new_ingredients:
        ingredients.append([recipe_id, str(item[0]), item[1], item[2]])
    for number, instruction in enumerate(new_steps, start=1):
        steps.append([recipe_id, str(number), instruction])
    save_all(recipes, ingredients, steps)
    print("Recipe saved successfully. Recipe ID:", recipe_id)

def show_recipe(recipes, ingredients, steps):
    recipe_id = clean_text("Enter recipe ID: ")
    recipe = find_recipe(recipes, recipe_id)
    if recipe is None:
        print("Recipe not found.")
        return

    print("\n" + "=" * 45)
    print(recipe[1], "(" + recipe[0] + ")")
    print("Cuisine:", recipe[2])
    print("Preparation time:", recipe[3], "minutes")
    print("Servings:", recipe[4])
    print("\nINGREDIENTS")
    for item in recipe_ingredients(ingredients, recipe[0]):
        print("-", item[1], item[2], item[3])
    print("\nSTEPS")
    for step in recipe_steps(steps, recipe[0]):
        print(step[1] + ".", step[2])
    print("=" * 45)

def search_by_ingredient(recipes, ingredients):
    keyword = clean_text("Ingredient to search for: ").lower()
    matches = []
    for recipe in recipes:
        for item in recipe_ingredients(ingredients, recipe[0]):
            if keyword in item[3].lower():
                matches.append(recipe)
                break
    if len(matches) == 0:
        print("No recipes use that ingredient.")
    else:
        print("\nRecipes containing", keyword + ":")
        for recipe in matches:
            print(recipe[0], "-", recipe[1], "|", recipe[2])

def scale_recipe(recipes, ingredients):
    recipe_id = clean_text("Recipe ID to scale: ")
    recipe = find_recipe(recipes, recipe_id)
    if recipe is None:
        print("Recipe not found.")
        return
    new_servings = read_int("New number of servings: ", 1, 1000)
    old_servings = int(recipe[4])
    factor = new_servings / old_servings
    print("\nScaled recipe:", recipe[1])
    print("From", old_servings, "to", new_servings, "servings")
    for item in recipe_ingredients(ingredients, recipe[0]):
        scaled = round(float(item[1]) * factor, 1)
        print(str(scaled), item[2], item[3])

def what_can_i_cook(recipes, ingredients):
    raw = clean_text("Ingredients you have (comma-separated): ")
    available = []
    for name in raw.split(","):
        name = name.strip().lower()
        if name != "":
            available.append(name)

    fully_available = []
    one_missing = []
    for recipe in recipes:
        required = recipe_ingredients(ingredients, recipe[0])
        missing = []
        for item in required:
            found = False
            for have in available:
                if have == item[3].lower():
                    found = True
                    break
            if not found:
                missing.append(item[3])
        if len(missing) == 0 and len(required) > 0:
            fully_available.append(recipe)
        elif len(missing) == 1:
            one_missing.append([recipe, missing[0]])

    print("\n--- WHAT CAN I COOK? ---")
    if len(fully_available) == 0:
        print("Recipes you can make fully: None")
    else:
        print("Recipes you can make fully:")
        for recipe in fully_available:
            print("-", recipe[1])
    if len(one_missing) == 0:
        print("Recipes missing only one ingredient: None")
    else:
        print("Recipes missing only one ingredient:")
        for entry in one_missing:
            print("-", entry[0][1], "(missing:", entry[1] + ")")

def list_recipes(recipes):
    if len(recipes) == 0:
        print("No recipes have been added.")
        return
    ordered = sorted(recipes, key=lambda item: int(item[3]))
    print("\n--- RECIPES BY PREPARATION TIME ---")
    print("ID    Name                         Cuisine          Minutes  Servings")
    for recipe in ordered:
        print(recipe[0].ljust(6), recipe[1].ljust(28),
              recipe[2].ljust(16), recipe[3].rjust(7), recipe[4].rjust(8))
        
def find_max_min(recipes):
    order = sorted(recipes, key = lambda item: int(item[3]))
    print(f"The recipe that takes minimum time to complete is : {order[0]}")
    print(f"The recipe that takes maximum time to complete is : {order[-1]}")

def edit_recipe(recipes, ingredients, steps):
    recipe_id = clean_text("Recipe ID to edit: ")
    recipe = find_recipe(recipes, recipe_id)
    if recipe is None:
        print("Recipe not found.")
        return

    print("Editing:", recipe[1])
    print("Enter new details. Existing ingredients and steps will be replaced.")
    recipe[1] = clean_text("New recipe name: ")
    recipe[2] = clean_text("New cuisine: ")
    recipe[3] = str(read_int("New preparation time in minutes: ", 1, 10000))
    recipe[4] = str(read_int("New number of servings: ", 1, 1000))

    ingredients[:] = [item for item in ingredients
                      if item[0].lower() != recipe[0].lower()]
    steps[:] = [item for item in steps
                if item[0].lower() != recipe[0].lower()]

    for item in read_ingredients():
        ingredients.append([recipe[0], str(item[0]), item[1], item[2]])
    for number, instruction in enumerate(read_steps(), start=1):
        steps.append([recipe[0], str(number), instruction])

    save_all(recipes, ingredients, steps)
    print("Recipe updated successfully.")

def delete_recipe(recipes, ingredients, steps):
    recipe_id = clean_text("Recipe ID to delete: ")
    recipe = find_recipe(recipes, recipe_id)
    if recipe is None:
        print("Recipe not found.")
        return
    print("Recipe:", recipe[1])
    confirm = input("Are you sure you want to delete it? (Y/N): ").strip().lower()
    if confirm == "y":
        recipes.remove(recipe)
        ingredients[:] = [item for item in ingredients
                          if item[0].lower() != recipe[0].lower()]
        steps[:] = [item for item in steps
                    if item[0].lower() != recipe[0].lower()]
        save_all(recipes, ingredients, steps)
        print("Recipe and its ingredients/steps deleted.")
    else:
        print("Deletion cancelled.")


def show_menu():
    print("\n========== RECIPE BOOK ==========")
    print("1. Add recipe")
    print("2. Show full recipe")
    print("3. Search recipes by ingredient")
    print("4. Scale a recipe")
    print("5. What can I cook?")
    print("6. List recipes by preparation time")
    print("7. Edit a recipe")
    print("8. Delete a recipe")
    print("9. Find the maximum and minimum Minutes for dish")
    print("0. Exit")

def main():
    recipes = load_data(RECIPES_FILE)
    ingredients = load_data(INGREDIENTS_FILE)
    steps = load_data(STEPS_FILE)

    # Ignore malformed rows rather than allowing one bad line to crash the menu.
    recipes = [item for item in recipes if len(item) == 5]
    ingredients = [item for item in ingredients if len(item) == 4]
    steps = [item for item in steps if len(item) == 3]

    while True:
        show_menu()
        choice = input("Enter choice: ").strip()
        if choice == "1":
            add_recipe(recipes, ingredients, steps)
        elif choice == "2":
            show_recipe(recipes, ingredients, steps)
        elif choice == "3":
            search_by_ingredient(recipes, ingredients)
        elif choice == "4":
            scale_recipe(recipes, ingredients)
        elif choice == "5":
            what_can_i_cook(recipes, ingredients)
        elif choice == "6":
            list_recipes(recipes)
        elif choice == "7":
            edit_recipe(recipes, ingredients, steps)
        elif choice == "8":
            delete_recipe(recipes, ingredients, steps)
        elif choice == "9":
            find_max_min(recipes)
        elif choice == "0":
            print("Recipe Book closed. Data has been saved.")
            save_all(recipes, ingredients, steps)
            break
        else:
            print("Invalid choice. Enter a number from 0 to 8.")

if __name__ == "__main__":
    main()