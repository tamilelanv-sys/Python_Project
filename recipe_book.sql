CREATE DATABASE recipe_book;
USE recipe_book;

CREATE TABLE recipes (
    recipe_id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    cuisine VARCHAR(50),
    prep_time INT NOT NULL,
    servings INT NOT NULL
);


CREATE TABLE ingredients (
    ingredient_id INT AUTO_INCREMENT PRIMARY KEY,
    recipe_id VARCHAR(10) NOT NULL,
    quantity DECIMAL(10, 2) NOT NULL,
    unit VARCHAR(20) NOT NULL,
    ingredient_name VARCHAR(100) NOT NULL,
    CONSTRAINT fk_ingredients_recipe
        FOREIGN KEY (recipe_id)
        REFERENCES recipes(recipe_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

CREATE TABLE steps (
    step_id INT AUTO_INCREMENT PRIMARY KEY,
    recipe_id VARCHAR(10) NOT NULL,
    step_number INT NOT NULL,
    instruction TEXT NOT NULL,
    CONSTRAINT fk_steps_recipe
        FOREIGN KEY (recipe_id)
        REFERENCES recipes(recipe_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT uq_recipe_step
        UNIQUE (recipe_id, step_number)
);


INSERT INTO recipes (recipe_id, name, cuisine, prep_time, servings) VALUES
('R01', 'Tomato Rice', 'South Indian', 30, 2),
('R02', 'Vegetable Upma', 'South Indian', 25, 2),
('R03', 'Onion Uttapam', 'South Indian', 20, 2),
('R04', 'Lemon Rice', 'South Indian', 20, 2),
('R05', 'Paneer Butter Masala', 'North Indian', 40, 3),
('R06', 'Vegetable Fried Rice', 'Indo Chinese', 35, 2),
('R07', 'Potato Curry', 'South Indian', 30, 3),
('R08', 'Mango Smoothie', 'Fusion', 10, 2),
('R09', 'Chickpea Salad', 'Mediterranean', 15, 2),
('R10', 'Masala Dosa', 'South Indian', 45, 4),
('R11', 'lemon juice', 'indian', 10, 2);
    
INSERT INTO ingredients (recipe_id, quantity, unit, ingredient_name) VALUES
('R01', 1, 'cup', 'rice'),
('R01', 2, 'pcs', 'tomato'),
('R01', 2, 'tbsp', 'oil'),
('R01', 1, 'pcs', 'onion'),
('R02', 1, 'cup', 'rava'),
('R02', 1, 'pcs', 'onion'),
('R02', 1, 'pcs', 'carrot'),
('R02', 2, 'tbsp', 'oil'),
('R03', 1, 'cup', 'rava'),
('R03', 2, 'pcs', 'onion'),
('R03', 1, 'pcs', 'tomato'),
('R04', 1, 'cup', 'rice'),
('R04', 1, 'pcs', 'lemon'),
('R04', 1, 'tbsp', 'oil'),
('R05', 200, 'g', 'paneer'),
('R05', 2, 'pcs', 'tomato'),
('R05', 2, 'tbsp', 'butter'),
('R05', 1, 'tsp', 'garam masala'),
('R06', 2, 'cup', 'rice'),
('R06', 1, 'pcs', 'carrot'),
('R06', 1, 'pcs', 'capsicum'),
('R06', 2, 'tbsp', 'soy sauce'),
('R07', 3, 'pcs', 'potato'),
('R07', 1, 'pcs', 'onion'),
('R07', 2, 'pcs', 'tomato'),
('R07', 1, 'tsp', 'chilli powder'),
('R08', 1, 'pcs', 'mango'),
('R08', 1, 'cup', 'milk'),
('R08', 1, 'tbsp', 'honey'),
('R09', 1, 'cup', 'chickpea'),
('R09', 1, 'pcs', 'cucumber'),
('R09', 1, 'pcs', 'tomato'),
('R09', 1, 'tbsp', 'lemon juice'),
('R10', 2, 'cup', 'rice'),
('R10', 1, 'cup', 'urad dal'),
('R10', 2, 'pcs', 'potato'),
('R10', 1, 'pcs', 'onion'),
('R10', 2, 'tbsp', 'oil'),
('R11', 1.0, 'pcs', 'lemon'),
('R11', 2.0, 'spn', 'sugar'),
('R11', 500.0, 'ml', 'water');

INSERT INTO steps (recipe_id, step_number, instruction) VALUES
('R01', 1, 'Cook the rice and let it cool.'),
('R01', 2, 'Heat oil and saute chopped onion and tomato.'),
('R01', 3, 'Add the rice, salt and spices; mix well.'),
('R02', 1, 'Roast the rava in a pan and keep it aside.'),
('R02', 2, 'Saute onion and carrot in oil.'),
('R02', 3, 'Add water and salt, then stir in rava until cooked.'),
('R03', 1, 'Mix rava with water to make a thick batter.'),
('R03', 2, 'Spread batter on a hot pan.'),
('R03', 3, 'Add chopped onion and tomato; cook both sides.'),
('R04', 1, 'Cook rice and allow it to cool.'),
('R04', 2, 'Heat oil and add seasoning.'),
('R04', 3, 'Mix in lemon juice and rice.'),
('R05', 1, 'Saute tomato and spices in butter.'),
('R05', 2, 'Add paneer and a little water.'),
('R05', 3, 'Simmer until the gravy thickens.'),
('R06', 1, 'Cook rice and cool it completely.'),
('R06', 2, 'Stir fry vegetables in a hot pan.'),
('R06', 3, 'Add rice and soy sauce; toss well.'),
('R07', 1, 'Boil and chop the potatoes.'),
('R07', 2, 'Cook onion and tomato with spices.'),
('R07', 3, 'Add potatoes and simmer until coated.'),
('R08', 1, 'Peel and chop the mango.'),
('R08', 2, 'Add mango, milk and honey to a blender.'),
('R08', 3, 'Blend until smooth and serve chilled.'),
('R09', 1, 'Rinse and drain the cooked chickpeas.'),
('R09', 2, 'Chop cucumber and tomato.'),
('R09', 3, 'Mix all ingredients with lemon juice.'),
('R10', 1, 'Soak rice and urad dal, then grind into batter.'),
('R10', 2, 'Ferment the batter.'),
('R10', 3, 'Prepare potato masala with onion.'),
('R10', 4, 'Spread batter on a hot pan and cook until crisp.'),
('R10', 5, 'Place potato masala inside and fold the dosa.'),
('R11', 1, 'cut the lemon'),
('R11', 2, 'add sugar and water'),
('R11', 3, 'mix it well');
