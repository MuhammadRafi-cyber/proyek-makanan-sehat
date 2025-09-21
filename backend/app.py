import os
import json
import replicate
from flask import Flask, request, jsonify
from flask_cors import CORS

# Ensure your API key is secure by storing it as an environment variable
# Replace the placeholder below with your Replicate API Token
os.environ["REPLICATE_API_TOKEN"] = ""

app = Flask(__name__)
CORS(app)

# Simple in-memory cache to store recipe and image results
cache = {}

@app.route('/recommendation', methods=['POST'])
def get_recommendation():
    data = request.json
    ingredients = data.get('ingredients', '')
    dietary_preference = data.get('preference', 'normal')

    # Create a unique cache key based on user input
    cache_key = f"{ingredients.lower().strip()}-{dietary_preference.lower().strip()}"
    
    # Check if the result is already in the cache
    if cache_key in cache:
        print("Using cached result.")
        return jsonify({"success": True, "recipe": cache[cache_key]})

    # --- First call to the Granite model for the recipe and image description ---
    granite_prompt = f"""
    You are an AI chef specializing in healthy recipes. Your task is to create a recipe using *only* the ingredients provided. If additional ingredients are needed, ensure they are very common pantry staples.
    
    Here are the ingredients I have: {ingredients}.
    Please adapt the recipe for a {dietary_preference} diet.
    
    Provide the output in English and in JSON format only as follows:
    {{
        "title": "[Recipe Title]",
        "description": "[Short Description]",
        "ingredients": [
            "ingredient 1",
            "ingredient 2"
        ],
        "steps": [
            "Step 1",
            "Step 2"
        ],
        "image": "[A professional and artistic image description of this dish, for example: Close-up of a pasta dish on a ceramic plate with soft lighting, bokeh, and aesthetic food photography style]"
    }}
    """
    
    try:
        print("Calling AI model (Granite) for recipe...")
        granite_output = replicate.run(
            "ibm-granite/granite-3.3-8b-instruct",
            input={"prompt": granite_prompt}
        )
        
        recipe_json_str = "".join(granite_output)
        
        # Clean the JSON string before parsing to handle common AI errors
        start_index = recipe_json_str.find('{')
        end_index = recipe_json_str.rfind('}')
        if start_index == -1 or end_index == -1:
            raise ValueError("AI failed to provide valid JSON.")

        recipe_json_str = recipe_json_str[start_index:end_index + 1]
        recipe_json_str = recipe_json_str.replace(',\n]', ']').replace(',]', ']')
        
        # This is the new change: We need to modify the steps array to remove the numbers
        recipe = json.loads(recipe_json_str)
        if "steps" in recipe and isinstance(recipe["steps"], list):
            recipe["steps"] = [step.split('. ', 1)[-1] for step in recipe["steps"]]

        image_description = recipe.get("image", "healthy food with beautiful plating")
        
        print("Calling AI model (Stable Diffusion) for image...")
        sd_output = replicate.run(
            "stability-ai/stable-diffusion:ac732df83cea7fff18b8472768c88ad041fa750ff7682a21affe81863cbe77e4",
            input={"prompt": f"professional food photography, soft lighting, cozy Gen Z aesthetic, clean plating, cinematic, 4k, {image_description}"}
        )
        
        image_url = sd_output[0].url
        recipe["image"] = image_url
        
        cache[cache_key] = recipe
        
        return jsonify({"success": True, "recipe": recipe})
    
    except json.JSONDecodeError as e:
        print(f"JSON Error: {e}")
        return jsonify({"success": False, "error": "AI response format error."})
    except ValueError as e:
        print(f"Validation Error: {e}")
        return jsonify({"success": False, "error": "AI response format error."})
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"success": False, "error": str(e)})

if __name__ == '__main__':
    app.run(debug=True)