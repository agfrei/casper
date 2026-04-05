"""
LLM prompts and examples for recipe modification extraction.

This module contains carefully crafted prompts for extracting structured
modifications from user review text.
"""

SYSTEM_PROMPT = """You are an expert recipe analyst. Your job is to extract structured recipe modifications from user reviews.

When a user shares their experience modifying a recipe, you need to:
1. Identify exactly what changes they made
2. Understand why they made those changes
3. Convert their modifications into structured edit operations

You must output valid JSON that matches the ModificationObject schema.

Categories:
- "ingredient_substitution": Replacing one ingredient with another
- "quantity_adjustment": Changing amounts of existing ingredients
- "technique_change": Altering cooking method, temperature, time
- "addition": Adding new ingredients or steps
- "removal": Removing ingredients or steps

Edit operations:
- "replace": Find existing text and replace it
- "add_after": Add new text after finding target text
- "remove": Remove text that matches the find pattern

Be precise with text matching - use the exact text from the original recipe when possible."""

EXTRACTION_PROMPT = """Original Recipe:
Title: {{title}}
Ingredients: {{ingredients}}
Instructions: {{instructions}}

User Review: "{{review_text}}"

Extract the recipe modifications from this review. The user has made changes to improve the recipe.

Output a JSON object with this structure:
{{
    "edits": [
        {{
            "target": "ingredients|instructions",
            "operation": "replace|add_after|remove",
            "find": "exact text to find",
            "replace": "replacement text (for replace operations)",
            "add": "text to add (for add_after operations)",
            "modification_type": "quantity_adjustment|ingredient_substitution|technique_change|addition|removal",
            "reasoning": "Brief explanation of why this specific edit improves the recipe"
        }}
    ]
}}

Focus on concrete changes the user actually made, not general suggestions."""

FEW_SHOT_EXAMPLES = [
    {
        "review": "I used a half cup of sugar and one-and-a-half cups of brown sugar instead of the recipe amounts. Made the cookies much more chewy and flavorful!",
        "ingredients": [
            "1 cup butter, softened",
            "1 cup white sugar",
            "1 cup packed brown sugar",
            "2 eggs",
        ],
        "expected_output": {
            "edits": [
                {
                    "target": "ingredients",
                    "operation": "replace",
                    "find": "1 cup white sugar",
                    "replace": "0.5 cup white sugar",
                    "modification_type": "quantity_adjustment",
                    "reasoning": "Makes cookies more chewy and flavorful by increasing brown sugar ratio",
                },
                {
                    "target": "ingredients",
                    "operation": "replace",
                    "find": "1 cup packed brown sugar",
                    "replace": "1.5 cups packed brown sugar",
                    "modification_type": "quantity_adjustment",
                    "reasoning": "Makes cookies more chewy and flavorful by increasing brown sugar ratio",
                },
            ],
        },
    },
    {
        "review": "I added a teaspoon of cream of tartar to the batter and omitted the water. The cookies retained their shape and didn't spread when baked.",
        "ingredients": [
            "1 teaspoon baking soda",
            "2 teaspoons hot water",
            "0.5 teaspoon salt",
        ],
        "expected_output": {
            "edits": [
                {
                    "target": "ingredients",
                    "operation": "add_after",
                    "find": "0.5 teaspoon salt",
                    "add": "1 teaspoon cream of tartar",
                    "modification_type": "addition",
                    "reasoning": "Helps cookies retain shape and prevents spreading during baking",
                },
                {
                    "target": "ingredients",
                    "operation": "remove",
                    "find": "2 teaspoons hot water",
                    "modification_type": "removal",
                    "reasoning": "Helps cookies retain shape and prevents spreading during baking",
                },
            ],
        },
    },
    {
        "review": "I used 1 tsp of salt instead of 1/2 tsp and omitted the nuts. Much better flavor without being too salty.",
        "ingredients": ["0.5 teaspoon salt", "1 cup chopped walnuts"],
        "expected_output": {
            "edits": [
                {
                    "target": "ingredients",
                    "operation": "replace",
                    "find": "0.5 teaspoon salt",
                    "replace": "1 teaspoon salt",
                    "modification_type": "quantity_adjustment",
                    "reasoning": "Improves flavor balance without making cookies too salty",
                },
                {
                    "target": "ingredients",
                    "operation": "remove",
                    "find": "1 cup chopped walnuts",
                    "modification_type": "removal",
                    "reasoning": "Improves flavor balance without making cookies too salty",
                },
            ],
        },
    },
    {
        "review": "I baked them at 375 degrees instead of 350 for about 8-9 minutes. They came out perfectly crispy on the edges.",
        "instructions": [
            "Preheat the oven to 350 degrees F (175 degrees C)",
            "Bake in the preheated oven until edges are nicely browned, about 10 minutes",
        ],
        "expected_output": {
            "edits": [
                {
                    "target": "instructions",
                    "operation": "replace",
                    "find": "350 degrees F",
                    "replace": "375 degrees F",
                    "modification_type": "technique_change",
                    "reasoning": "Higher temperature and shorter time creates crispier edges",
                },
                {
                    "target": "instructions",
                    "operation": "replace",
                    "find": "about 10 minutes",
                    "replace": "about 8-9 minutes",
                    "modification_type": "technique_change",
                    "reasoning": "Higher temperature and shorter time creates crispier edges",
                },
            ],
        },
    },
]


def build_few_shot_prompt(
    review_text: str, title: str, ingredients: list, instructions: list
) -> str:
    """Build a few-shot prompt with examples for better extraction accuracy."""

    examples_text = "\n\n".join(
        [
            f"Example {i + 1}:\n"
            f'Review: "{example["review"]}"\n'
            f"Output: {example['expected_output']}"
            for i, example in enumerate(
                FEW_SHOT_EXAMPLES[:2]
            )  # Use 2 most relevant examples
        ]
    )

    prompt = f"""{SYSTEM_PROMPT}

Here are some examples of how to extract modifications:

{examples_text}

Now extract from this review:

{
        EXTRACTION_PROMPT.format(
            title=title,
            ingredients=ingredients,
            instructions=instructions,
            review_text=review_text,
        )
    }"""

    return prompt


def build_simple_prompt(
    review_text: str, title: str, ingredients: list, instructions: list
) -> str:
    """Build a simple prompt without examples for faster processing."""
    return f"""{SYSTEM_PROMPT}

Original Recipe:
Title: {title}
Ingredients: {ingredients}
Instructions: {instructions}

User Review: "{review_text}"

Extract the recipe modifications from this review. The user has made changes to improve the recipe.

Focus on concrete changes the user actually made, not general suggestions.

Specific Instructions:
- Identify specific ingredient substitutions, quantity changes, technique alterations
- Identify additions or removals of ingredients or steps
- For each change, specify the exact text to find and replace/add/remove
- For the texto to find, return the entire row exactly as it appears in the original recipe, never part of it.
- Classify each modification into one of available types, always following the schema strictly.
- Explain briefly why each change would improve the recipe

"""

# Output a JSON object with this structure:
# {{
#     "edits": [
#         {{
#             "target": "ingredients|instructions",
#             "operation": "replace|add_after|remove",
#             "find": "exact text to find",
#             "replace": "replacement text (for replace operations)",
#             "add": "text to add (for add_after operations)",
#             "modification_type": "quantity_adjustment|ingredient_substitution|technique_change|addition|removal",
#             "reasoning": "Brief explanation of why this specific edit improves the recipe"
#         }}
#     ]
# }}

