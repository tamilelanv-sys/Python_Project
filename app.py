import streamlit as st
from mysql.connector import Error

# we reuse the database functions from main.py
from main import (get_connection, next_recipe_id, find_recipe,
                  recipe_ingredients, recipe_steps,
                  insert_ingredients, insert_steps)


def show_ingredients(rows):
    for quantity, unit, name in rows:
        st.write("-", format(float(quantity), "g"), unit, name)


# one ingredient per line: quantity, unit, name
def get_ingredients(text):
    items = []
    for line in text.splitlines():
        if line.strip() == "":
            continue
        parts = line.split(",", 2)
        if len(parts) != 3:
            return None
        try:
            quantity = float(parts[0])
        except ValueError:
            return None
        unit = parts[1].strip()
        name = parts[2].strip().lower()
        if not 0 < quantity < 100000000 or unit == "" or name == "":
            return None
        items.append((quantity, unit, name))
    return items


def get_steps(text):
    steps = []
    for line in text.splitlines():
        if line.strip() != "":
            steps.append(line.strip())
    return steps


# key keeps each form's boxes separate, recipe fills in old values when editing
def recipe_form(key, recipe=None, old_ingredients="", old_steps=""):
    if recipe is None:
        recipe = ("", "", "", 10, 2)
    name = st.text_input("Recipe name", recipe[1], key=key + "name")
    cuisine = st.text_input("Cuisine", recipe[2] or "", key=key + "cuisine")
    prep = st.number_input("Preparation time (minutes)", 1, 10000, recipe[3], key=key + "prep")
    servings = st.number_input("Servings", 1, 1000, recipe[4], key=key + "servings")
    ingredients = st.text_area("Ingredients (one per line: quantity, unit, name)",
                               old_ingredients, placeholder="1, cup, rice\n2, pcs, tomato",
                               key=key + "ingredients")
    steps = st.text_area("Steps (one step per line)", old_steps, key=key + "steps")
    return name.strip(), cuisine.strip(), prep, servings, ingredients, steps


def show_full_recipe(cursor, recipe_id):
    recipe = find_recipe(cursor, recipe_id)
    st.subheader(recipe[0] + " - " + recipe[1])
    st.write("Cuisine:", recipe[2])
    st.write("Preparation time:", recipe[3], "minutes")
    st.write("Servings:", recipe[4])
    st.write("**Ingredients**")
    show_ingredients(recipe_ingredients(cursor, recipe[0]))
    st.write("**Steps**")
    for number, instruction in recipe_steps(cursor, recipe[0]):
        st.write("Step", number, ":", instruction)


def show_all_recipes(cursor):
    st.subheader("Recipes in the database")
    cursor.execute("SELECT recipe_id, name FROM recipes ORDER BY recipe_id")
    for recipe_id, name in cursor.fetchall():
        st.write(recipe_id, "-", name)


# show the success message after the page reruns
def saved(message):
    st.session_state.message = message
    st.rerun()


st.title("Recipe Book")

pages = [
    "Add recipe",
    "Show full recipe",
    "Search by ingredient",
    "Scale a recipe",
    "What can I cook?",
    "List by preparation time",
    "Edit a recipe",
    "Delete a recipe",
    "Max and min preparation time"
]

if "page" not in st.session_state:
    st.session_state.page = pages[0]
    st.session_state.form_number = 0


def open_page(page):
    st.session_state.page = page


st.sidebar.header("Menu")
for page in pages:
    st.sidebar.button(page, on_click=open_page, args=(page,),
                      type="primary" if page == st.session_state.page else "secondary",
                      use_container_width=True)

menu = st.session_state.page

try:
    connection = get_connection()
    cursor = connection.cursor()
except Error as error:
    st.error("Could not connect to MySQL: " + str(error))
    st.stop()

st.header(menu)

if "message" in st.session_state:
    st.success(st.session_state.pop("message"))

try:
    if menu == "Add recipe":
        # a new form number gives empty boxes after saving
        form_key = "add" + str(st.session_state.form_number)
        name, cuisine, prep, servings, ing_text, step_text = recipe_form(form_key)
        if st.button("Save"):
            ingredients = get_ingredients(ing_text)
            steps = get_steps(step_text)
            if name == "" or cuisine == "" or not ingredients or not steps:
                st.error("Fill all fields. Ingredients must be: quantity, unit, name")
            else:
                recipe_id = next_recipe_id(cursor)
                cursor.execute(
                    "INSERT INTO recipes (recipe_id, name, cuisine, prep_time, servings) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (recipe_id, name, cuisine, prep, servings))
                insert_ingredients(cursor, recipe_id, ingredients)
                insert_steps(cursor, recipe_id, steps)
                connection.commit()
                st.session_state.form_number += 1
                saved("Recipe saved. Recipe ID: " + recipe_id)
        show_all_recipes(cursor)

    elif menu == "Show full recipe":
        recipe_id = st.text_input("Recipe ID (example: R01)")
        if st.button("Show"):
            recipe = find_recipe(cursor, recipe_id.strip())
            if recipe is None:
                st.error("Recipe not found.")
            else:
                st.subheader(recipe[1])
                st.write("Cuisine:", recipe[2])
                st.write("Preparation time:", recipe[3], "minutes")
                st.write("Servings:", recipe[4])
                st.write("**Ingredients**")
                show_ingredients(recipe_ingredients(cursor, recipe[0]))
                st.write("**Steps**")
                for number, instruction in recipe_steps(cursor, recipe[0]):
                    st.write("Step", number, ":", instruction)

    elif menu == "Search by ingredient":
        keyword = st.text_input("Ingredient").strip().lower()
        if st.button("Search"):
            if keyword == "":
                st.error("Enter an ingredient.")
            else:
                cursor.execute(
                    "SELECT DISTINCT r.recipe_id, r.name, r.cuisine FROM recipes AS r "
                    "JOIN ingredients AS i ON r.recipe_id = i.recipe_id "
                    "WHERE LOWER(i.ingredient_name) LIKE %s ORDER BY r.recipe_id",
                    ("%" + keyword + "%",))
                matches = cursor.fetchall()
                if not matches:
                    st.warning("No recipes use that ingredient.")
                for recipe_id, name, cuisine in matches:
                    st.write(recipe_id, "-", name, "-", cuisine)

    elif menu == "Scale a recipe":
        recipe_id = st.text_input("Recipe ID")
        new_servings = st.number_input("New number of servings", 1, 1000, 4)
        if st.button("Scale"):
            recipe = find_recipe(cursor, recipe_id.strip())
            if recipe is None:
                st.error("Recipe not found.")
            else:
                factor = new_servings / recipe[4]
                st.subheader(recipe[1])
                st.write("From", recipe[4], "to", new_servings, "servings")
                rows = []
                for quantity, unit, name in recipe_ingredients(cursor, recipe[0]):
                    rows.append((round(float(quantity) * factor, 2), unit, name))
                show_ingredients(rows)

    elif menu == "What can I cook?":
        raw = st.text_input("Ingredients you have (separated by commas)")
        if st.button("Check"):
            available = [x.strip().lower() for x in raw.split(",") if x.strip()]
            cursor.execute("SELECT recipe_id, name FROM recipes ORDER BY recipe_id")
            full = []
            one_missing = []
            for recipe_id, name in cursor.fetchall():
                required = recipe_ingredients(cursor, recipe_id)
                missing = [i[2] for i in required if i[2].lower() not in available]
                if required and len(missing) == 0:
                    full.append(name)
                elif len(missing) == 1:
                    one_missing.append((name, missing[0]))

            st.subheader("You can make")
            if not full:
                st.write("None")
            for name in full:
                st.write("-", name)

            st.subheader("Missing only one ingredient")
            if not one_missing:
                st.write("None")
            for name, item in one_missing:
                st.write("-", name, "(missing:", item + ")")

    elif menu == "List by preparation time":
        cursor.execute("SELECT recipe_id, name, cuisine, prep_time, servings "
                       "FROM recipes ORDER BY prep_time")
        recipes = cursor.fetchall()
        if not recipes:
            st.write("No recipes have been added.")
        for recipe_id, name, cuisine, prep, servings in recipes:
            st.write(recipe_id, "-", name, "-", cuisine, "-",
                     prep, "minutes -", servings, "servings")

    elif menu == "Edit a recipe":
        recipe_id = st.text_input("Recipe ID to edit (press Enter to load)").strip()
        recipe = find_recipe(cursor, recipe_id) if recipe_id else None

        if recipe is None:
            if recipe_id:
                st.error("Recipe not found.")
            show_all_recipes(cursor)
        else:
            lines = []
            for quantity, unit, item in recipe_ingredients(cursor, recipe[0]):
                number = f"{float(quantity):.2f}".rstrip("0").rstrip(".")
                lines.append(number + ", " + unit + ", " + item)
            old_steps = [row[1] for row in recipe_steps(cursor, recipe[0])]

            name, cuisine, prep, servings, ing_text, step_text = recipe_form(
                "edit" + recipe[0], recipe, "\n".join(lines), "\n".join(old_steps))

            if st.button("Save"):
                ingredients = get_ingredients(ing_text)
                steps = get_steps(step_text)
                if name == "" or cuisine == "" or not ingredients or not steps:
                    st.error("Fill all fields. Ingredients must be: quantity, unit, name")
                else:
                    cursor.execute(
                        "UPDATE recipes SET name = %s, cuisine = %s, prep_time = %s, "
                        "servings = %s WHERE recipe_id = %s",
                        (name, cuisine, prep, servings, recipe[0]))
                    cursor.execute("DELETE FROM ingredients WHERE recipe_id = %s", (recipe[0],))
                    cursor.execute("DELETE FROM steps WHERE recipe_id = %s", (recipe[0],))
                    insert_ingredients(cursor, recipe[0], ingredients)
                    insert_steps(cursor, recipe[0], steps)
                    connection.commit()
                    saved("Changes saved to the database.")

            st.divider()
            st.write("Saved in the database now:")
            show_full_recipe(cursor, recipe[0])

    elif menu == "Delete a recipe":
        recipe_id = st.text_input("Recipe ID to delete",
                                  key="delete" + str(st.session_state.form_number)).strip()
        recipe = find_recipe(cursor, recipe_id) if recipe_id else None
        if recipe_id and recipe is None:
            st.error("Recipe not found.")
        if recipe is not None:
            st.write("Selected:", recipe[1])
        sure = st.checkbox("Yes, delete this recipe", key="sure" + str(st.session_state.form_number) + recipe_id)
        if st.button("Save"):
            if recipe is None:
                st.error("Enter a valid recipe ID.")
            elif not sure:
                st.warning("Tick the box first.")
            else:
                cursor.execute("DELETE FROM recipes WHERE recipe_id = %s", (recipe[0],))
                connection.commit()
                st.session_state.form_number += 1
                saved("Deleted " + recipe[1])
        show_all_recipes(cursor)

    else:
        cursor.execute("SELECT recipe_id, name, prep_time FROM recipes ORDER BY prep_time")
        recipes = cursor.fetchall()
        if not recipes:
            st.write("No recipes have been added.")
        else:
            fastest = recipes[0]
            slowest = recipes[-1]
            st.write("Minimum:", fastest[1], "-", fastest[2], "minutes")
            st.write("Maximum:", slowest[1], "-", slowest[2], "minutes")

except Error as error:
    connection.rollback()
    st.error("Database error: " + str(error))

finally:
    cursor.close()
    connection.close()
