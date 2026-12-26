
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

# Read database credentials
DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME")
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)



def print_table(headers, rows):
    """Print rows as a bordered table, like the MySQL command line."""
    text_rows = [["NULL" if v is None else str(v) for v in row] for row in rows]
    widths = [
        max(len(str(cell)) for cell in column)
        for column in zip(headers, *text_rows)
    ]
    border = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

    def line(cells):
        return "|" + "|".join(
            " " + str(c).ljust(w) + " " for c, w in zip(cells, widths)
        ) + "|"

    print(border)
    print(line(headers))
    print(border)
    for row in text_rows:
        print(line(row))
    if text_rows:
        print(border)
    print(len(text_rows), "row(s) returned")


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


def next_recipe_id(cursor):
    cursor.execute("SELECT recipe_id FROM recipes")
    largest = 0

    for row in cursor.fetchall():
        try:
            number = int(row[0][1:])
            largest = max(largest, number)
        except (ValueError, IndexError, TypeError):
            pass

    return "R" + str(largest + 1).zfill(2)


def find_recipe(cursor, recipe_id):
    cursor.execute(
        "SELECT recipe_id, name, cuisine, prep_time, servings "
        "FROM recipes WHERE LOWER(recipe_id) = LOWER(%s)",
        (recipe_id,)
    )
    return cursor.fetchone()


def recipe_ingredients(cursor, recipe_id):
    cursor.execute(
        """SELECT quantity, unit, ingredient_name
           FROM ingredients
           WHERE recipe_id = %s
           ORDER BY ingredient_id""",
        (recipe_id,)
    )
    return cursor.fetchall()


def recipe_steps(cursor, recipe_id):
    cursor.execute(
        """SELECT step_number, instruction
           FROM steps
           WHERE recipe_id = %s
           ORDER BY step_number""",
        (recipe_id,)
    )
    return cursor.fetchall()


def read_ingredients():
    items = []
    count = read_int("Number of ingredients: ", 1, 50)

    for number in range(count):
        print("Ingredient", number + 1)
        quantity = read_quantity("  Quantity: ")
        unit = clean_text("  Unit (cup, tbsp, pcs, g, ml...): ")
        name = clean_text("  Ingredient name: ").lower()
        items.append((quantity, unit, name))

    return items


def read_steps():
    items = []
    count = read_int("Number of steps: ", 1, 50)

    for number in range(count):
        instruction = clean_text("  Step " + str(number + 1) + ": ")
        items.append(instruction)

    return items


def insert_ingredients(cursor, recipe_id, items):
    for quantity, unit, name in items:
        cursor.execute(
            """INSERT INTO ingredients
               (recipe_id, quantity, unit, ingredient_name)
               VALUES (%s, %s, %s, %s)""",
            (recipe_id, quantity, unit, name)
        )


def insert_steps(cursor, recipe_id, items):
    for number, instruction in enumerate(items, start=1):
        cursor.execute(
            """INSERT INTO steps
               (recipe_id, step_number, instruction)
               VALUES (%s, %s, %s)""",
            (recipe_id, number, instruction)
        )


def add_recipe(connection, cursor):
    print("\n--- ADD RECIPE ---")
    recipe_id = next_recipe_id(cursor)
    name = clean_text("Recipe name: ")
    cuisine = clean_text("Cuisine: ")
    prep = read_int("Preparation time in minutes: ", 1, 10000)
    servings = read_int("Number of servings: ", 1, 1000)
    new_ingredients = read_ingredients()
    new_steps = read_steps()

    try:
        cursor.execute(
            """INSERT INTO recipes
               (recipe_id, name, cuisine, prep_time, servings)
               VALUES (%s, %s, %s, %s, %s)""",
            (recipe_id, name, cuisine, prep, servings)
        )
        insert_ingredients(cursor, recipe_id, new_ingredients)
        insert_steps(cursor, recipe_id, new_steps)
        connection.commit()
        print("Recipe saved successfully. Recipe ID:", recipe_id)
    except Error as error:
        connection.rollback()
        print("Could not save recipe:", error)


def show_recipe(cursor):
    recipe_id = clean_text("Enter recipe ID: ")
    recipe = find_recipe(cursor, recipe_id)

    if recipe is None:
        print("Recipe not found.")
        return

    print("\nRECIPE")
    print_table(["recipe_id", "name", "cuisine", "prep_time", "servings"], [recipe])

    print("\nINGREDIENTS")
    print_table(["quantity", "unit", "ingredient_name"],
                recipe_ingredients(cursor, recipe[0]))

    print("\nSTEPS")
    print_table(["step_number", "instruction"],
                recipe_steps(cursor, recipe[0]))


def search_by_ingredient(cursor):
    keyword = clean_text("Ingredient to search for: ").lower()

    cursor.execute(
        """SELECT DISTINCT r.recipe_id, r.name, r.cuisine
           FROM recipes AS r
           JOIN ingredients AS i ON r.recipe_id = i.recipe_id
           WHERE LOWER(i.ingredient_name) LIKE %s
           ORDER BY r.recipe_id""",
        ("%" + keyword + "%",)
    )
    matches = cursor.fetchall()

    if not matches:
        print("No recipes use that ingredient.")
    else:
        print("\nRecipes containing", keyword + ":")
        print_table(["recipe_id", "name", "cuisine"], matches)


def scale_recipe(cursor):
    recipe_id = clean_text("Recipe ID to scale: ")
    recipe = find_recipe(cursor, recipe_id)

    if recipe is None:
        print("Recipe not found.")
        return

    new_servings = read_int("New number of servings: ", 1, 1000)
    old_servings = recipe[4]
    factor = new_servings / old_servings

    print("\nScaled recipe:", recipe[1])
    print("From", old_servings, "to", new_servings, "servings")

    rows = [
        (round(float(item[0]) * factor, 1), item[1], item[2])
        for item in recipe_ingredients(cursor, recipe[0])
    ]
    print_table(["quantity", "unit", "ingredient_name"], rows)


def what_can_i_cook(cursor):
    raw = clean_text("Ingredients you have (comma-separated): ")
    available = {
        name.strip().lower()
        for name in raw.split(",")
        if name.strip() != ""
    }

    cursor.execute("SELECT recipe_id, name FROM recipes ORDER BY recipe_id")
    recipes = cursor.fetchall()

    fully_available = []
    one_missing = []

    for recipe_id, recipe_name in recipes:
        required = recipe_ingredients(cursor, recipe_id)
        missing = [
            item[2] for item in required
            if item[2].lower() not in available
        ]

        if len(missing) == 0 and len(required) > 0:
            fully_available.append(recipe_name)
        elif len(missing) == 1:
            one_missing.append((recipe_name, missing[0]))

    print("\n--- WHAT CAN I COOK? ---")
    print("Recipes you can make fully:")
    print_table(["name"], [(name,) for name in fully_available])

    print("\nRecipes missing only one ingredient:")
    print_table(["name", "missing_ingredient"], one_missing)


def list_recipes(cursor):
    cursor.execute(
        """SELECT recipe_id, name, cuisine, prep_time, servings
           FROM recipes
           ORDER BY prep_time"""
    )
    recipes = cursor.fetchall()

    if not recipes:
        print("No recipes have been added.")
        return

    print("\n--- RECIPES BY PREPARATION TIME ---")
    print_table(["recipe_id", "name", "cuisine", "prep_time", "servings"], recipes)


def find_max_min(cursor):
    cursor.execute(
        """SELECT recipe_id, name, prep_time
           FROM recipes
           ORDER BY prep_time"""
    )
    recipes = cursor.fetchall()

    if not recipes:
        print("No recipes have been added.")
        return

    fastest, slowest = recipes[0], recipes[-1]
    print_table(
        ["type", "recipe_id", "name", "prep_time"],
        [("Minimum", *fastest), ("Maximum", *slowest)]
    )


def edit_recipe(connection, cursor):
    recipe_id = clean_text("Recipe ID to edit: ")
    recipe = find_recipe(cursor, recipe_id)

    if recipe is None:
        print("Recipe not found.")
        return

    print("Editing:", recipe[1])
    print("Enter new details. Existing ingredients and steps will be replaced.")

    name = clean_text("New recipe name: ")
    cuisine = clean_text("New cuisine: ")
    prep = read_int("New preparation time in minutes: ", 1, 10000)
    servings = read_int("New number of servings: ", 1, 1000)
    new_ingredients = read_ingredients()
    new_steps = read_steps()

    try:
        cursor.execute(
            """UPDATE recipes
               SET name = %s, cuisine = %s, prep_time = %s, servings = %s
               WHERE recipe_id = %s""",
            (name, cuisine, prep, servings, recipe[0])
        )

        cursor.execute(
            "DELETE FROM ingredients WHERE recipe_id = %s",
            (recipe[0],)
        )
        cursor.execute(
            "DELETE FROM steps WHERE recipe_id = %s",
            (recipe[0],)
        )

        insert_ingredients(cursor, recipe[0], new_ingredients)
        insert_steps(cursor, recipe[0], new_steps)
        connection.commit()
        print("Recipe updated successfully.")
    except Error as error:
        connection.rollback()
        print("Could not update recipe:", error)


def delete_recipe(connection, cursor):
    recipe_id = clean_text("Recipe ID to delete: ")
    recipe = find_recipe(cursor, recipe_id)

    if recipe is None:
        print("Recipe not found.")
        return

    print("Recipe:", recipe[1])
    confirm = input("Are you sure you want to delete it? (Y/N): ").strip().lower()

    if confirm == "y":
        try:
            cursor.execute(
                "DELETE FROM recipes WHERE recipe_id = %s",
                (recipe[0],)
            )
            connection.commit()
            print("Recipe and its ingredients/steps deleted.")
        except Error as error:
            connection.rollback()
            print("Could not delete recipe:", error)
    else:
        print("Deletion cancelled.")


def import_text_files_if_database_empty(connection, cursor):
    """One-time import of the old pipe-separated files, if recipes table is empty."""
    cursor.execute("SELECT COUNT(*) FROM recipes")
    if cursor.fetchone()[0] > 0:
        return

    recipes_path = Path("recipes.txt")
    ingredients_path = Path("ingredients.txt")
    steps_path = Path("steps.txt")

    if not recipes_path.exists():
        return

    try:
        recipe_rows = []
        with recipes_path.open("r", encoding="utf-8") as file:
            for line in file:
                fields = line.strip().split("|")
                if len(fields) == 5:
                    recipe_rows.append((
                        fields[0], fields[1], fields[2],
                        int(float(fields[3])), int(float(fields[4]))
                    ))

        cursor.executemany(
            """INSERT INTO recipes
               (recipe_id, name, cuisine, prep_time, servings)
               VALUES (%s, %s, %s, %s, %s)""",
            recipe_rows
        )

        if ingredients_path.exists():
            ingredient_rows = []
            with ingredients_path.open("r", encoding="utf-8") as file:
                for line in file:
                    fields = line.strip().split("|")
                    if len(fields) == 4:
                        ingredient_rows.append((
                            fields[0], float(fields[1]), fields[2], fields[3]
                        ))

            cursor.executemany(
                """INSERT INTO ingredients
                   (recipe_id, quantity, unit, ingredient_name)
                   VALUES (%s, %s, %s, %s)""",
                ingredient_rows
            )

        if steps_path.exists():
            step_rows = []
            with steps_path.open("r", encoding="utf-8") as file:
                for line in file:
                    fields = line.strip().split("|", 2)
                    if len(fields) == 3:
                        step_rows.append((
                            fields[0], int(fields[1]), fields[2]
                        ))

            cursor.executemany(
                """INSERT INTO steps
                   (recipe_id, step_number, instruction)
                   VALUES (%s, %s, %s)""",
                step_rows
            )

        connection.commit()
        print("Existing text-file data imported into MySQL.")
        if not steps_path.exists():
            print("steps.txt was not found; no preparation steps were imported.")
    except (Error, ValueError) as error:
        connection.rollback()
        print("Text-file import failed:", error)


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
    print("9. Find maximum and minimum preparation time")
    print("0. Exit")


def main():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()
        print("Connected to MySQL successfully.")

        import_text_files_if_database_empty(connection, cursor)

        while True:
            show_menu()
            choice = input("Enter choice: ").strip()

            if choice == "1":
                add_recipe(connection, cursor)
            elif choice == "2":
                show_recipe(cursor)
            elif choice == "3":
                search_by_ingredient(cursor)
            elif choice == "4":
                scale_recipe(cursor)
            elif choice == "5":
                what_can_i_cook(cursor)
            elif choice == "6":
                list_recipes(cursor)
            elif choice == "7":
                edit_recipe(connection, cursor)
            elif choice == "8":
                delete_recipe(connection, cursor)
            elif choice == "9":
                find_max_min(cursor)
            elif choice == "0":
                print("Recipe Book closed. Data is stored in MySQL.")
                break
            else:
                print("Invalid choice. Enter a number from 0 to 9.")

    except Error as error:
        print("MySQL connection/database error:", error)
        print("Check that MySQL Server is running, the database exists,")
        print("and DB_CONFIG contains the correct username and password.")
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()
            print("MySQL connection closed.")


if __name__ == "__main__":
    main()
