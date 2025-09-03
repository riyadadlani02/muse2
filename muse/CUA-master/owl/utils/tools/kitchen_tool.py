from camel.toolkits import FunctionTool
from typing import List, Dict, Optional
import json
import os
import requests
from dotenv import load_dotenv
from camel.agents import ChatAgent

# Load environment variables
load_dotenv()

class SpoonacularAPI:
    """API client for Spoonacular food and recipe services."""

    def __init__(self, api_key=None):
        """Initialize the Spoonacular API client with API key."""
        self.api_key = api_key or os.getenv("SPOONACULAR_API_KEY")
        self.base_url = "https://api.spoonacular.com"

        if not self.api_key:
            raise ValueError("Spoonacular API key is required. Set SPOONACULAR_API_KEY environment variable or pass it to the constructor.")

    def search_recipes(self, query: str, diet: Optional[str] = None,
                      intolerances: Optional[str] = None, cuisine: Optional[str] = None) -> Dict:
        """
        Search for recipes with Spoonacular API.

        Args:
            query (str): Search term for recipes
            diet (str, optional): Diet restriction filter
            intolerances (str, optional): Food intolerances filter
            cuisine (str, optional): Cuisine type filter

        Returns:
            Dict: Recipe search results
        """
        endpoint = f"{self.base_url}/recipes/complexSearch"

        params = {
            "apiKey": self.api_key,
            "query": query,
            "number": 10,  # Number of results to return
            "instructionsRequired": True,
            "addRecipeInformation": True,
            "fillIngredients": True
        }

        if diet:
            params["diet"] = diet
        if intolerances:
            params["intolerances"] = intolerances
        if cuisine:
            params["cuisine"] = cuisine

        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "failed"}

    def get_recipe_information(self, recipe_id: int) -> Dict:
        """
        Get detailed information about a specific recipe.

        Args:
            recipe_id (int): The recipe ID

        Returns:
            Dict: Detailed recipe information
        """
        endpoint = f"{self.base_url}/recipes/{recipe_id}/information"

        params = {
            "apiKey": self.api_key,
            "includeNutrition": True
        }

        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "failed"}

    def analyze_ingredients(self, ingredients: List[str]) -> Dict:
        """
        Analyze a list of ingredients and provide nutrition information.

        Args:
            ingredients (List[str]): List of ingredient descriptions

        Returns:
            Dict: Ingredient analysis results
        """
        endpoint = f"{self.base_url}/recipes/parseIngredients"

        # The API expects form data, not JSON
        data = {
            "ingredientList": "\n".join(ingredients),
            "servings": 1,
            "includeNutrition": True
        }

        # Add the API key as a query parameter instead of in the form data
        params = {
            "apiKey": self.api_key
        }

        headers = {
            "Content-Type": "application/x-www-form-urlencoded"
        }

        try:
            response = requests.post(endpoint, headers=headers, data=data, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "failed"}

    def get_meal_plan(self, calories: int, diet: Optional[str] = None, exclude: Optional[str] = None) -> Dict:
        """
        Generate a meal plan based on calorie target and preferences.

        Args:
            calories (int): Target calories per day
            diet (str, optional): Diet restriction (e.g., "vegetarian", "paleo")
            exclude (str, optional): Ingredients to exclude

        Returns:
            Dict: Meal plan information
        """
        endpoint = f"{self.base_url}/mealplanner/generate"

        params = {
            "apiKey": self.api_key,
            "timeFrame": "day",
            "targetCalories": calories
        }

        if diet:
            params["diet"] = diet
        if exclude:
            params["exclude"] = exclude

        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "failed"}

class TheMealDBAPI:
    """API client for TheMealDB food and recipe services."""

    def __init__(self, api_key=None):
        """Initialize TheMealDB API client with API key (optional, uses free tier by default)."""
        # TheMealDB offers a free tier with API key = 1
        self.api_key = api_key or os.getenv("THEMEALDB_API_KEY", "1")
        self.base_url = "https://www.themealdb.com/api/json/v1"

    def search_recipes(self, query: str) -> Dict:
        """
        Search for recipes by name in TheMealDB.

        Args:
            query (str): Search term for recipes

        Returns:
            Dict: Recipe search results
        """
        endpoint = f"{self.base_url}/{self.api_key}/search.php"

        params = {
            "s": query
        }

        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "failed"}

    def get_recipe_by_id(self, meal_id: int) -> Dict:
        """
        Get a recipe by its ID from TheMealDB.

        Args:
            meal_id (int): The meal ID

        Returns:
            Dict: Recipe details
        """
        endpoint = f"{self.base_url}/{self.api_key}/lookup.php"

        params = {
            "i": meal_id
        }

        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "failed"}

    def list_categories(self) -> Dict:
        """
        Get a list of all meal categories from TheMealDB.

        Returns:
            Dict: List of meal categories
        """
        endpoint = f"{self.base_url}/{self.api_key}/categories.php"

        try:
            response = requests.get(endpoint)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "failed"}

    def filter_by_ingredient(self, ingredient: str) -> Dict:
        """
        Filter recipes by main ingredient.

        Args:
            ingredient (str): Main ingredient to filter by

        Returns:
            Dict: List of recipes with the specified ingredient
        """
        endpoint = f"{self.base_url}/{self.api_key}/filter.php"

        params = {
            "i": ingredient
        }

        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "failed"}

class KitchenToolkit:
    """A toolkit for kitchen-related operations using food APIs."""

    def __init__(self, spoonacular_api_key=None, mealdb_api_key=None):
        """Initialize the KitchenToolkit with API credentials."""
        # Initialize API clients
        self.spoonacular_api = SpoonacularAPI(api_key=spoonacular_api_key)
        self.mealdb_api = TheMealDBAPI(api_key=mealdb_api_key)

    # Spoonacular API tools
    def spoonacular_search_recipes(self, query: str, diet: Optional[str] = None,
                                  intolerances: Optional[str] = None, cuisine: Optional[str] = None) -> str:
        """
        Search for recipes with Spoonacular API.

        Args:
            query (str): Search term for recipes
            diet (str, optional): Diet restriction filter
            intolerances (str, optional): Food intolerances filter
            cuisine (str, optional): Cuisine type filter

        Returns:
            str: JSON string of recipe search results
        """
        result = self.spoonacular_api.search_recipes(query, diet, intolerances, cuisine)
        return json.dumps(result)

    def spoonacular_get_recipe_information(self, recipe_id: int) -> str:
        """
        Get detailed information about a specific recipe.

        Args:
            recipe_id (int): The recipe ID

        Returns:
            str: JSON string of detailed recipe information
        """
        result = self.spoonacular_api.get_recipe_information(recipe_id)
        return json.dumps(result)

    def spoonacular_analyze_ingredients(self, ingredients: List[str]) -> str:
        """
        Analyze a list of ingredients and provide nutrition information.

        Args:
            ingredients (List[str]): List of ingredient descriptions

        Returns:
            str: JSON string of ingredient analysis results
        """
        result = self.spoonacular_api.analyze_ingredients(ingredients)
        return json.dumps(result)

    def spoonacular_get_meal_plan(self, calories: int, diet: Optional[str] = None,
                                 exclude: Optional[str] = None) -> str:
        """
        Generate a meal plan based on calorie target and preferences.

        Args:
            calories (int): Target calories per day
            diet (str, optional): Diet restriction (e.g., "vegetarian", "paleo")
            exclude (str, optional): Ingredients to exclude

        Returns:
            str: JSON string of meal plan information
        """
        result = self.spoonacular_api.get_meal_plan(calories, diet, exclude)
        return json.dumps(result)

    # TheMealDB API tools
    def mealdb_search_recipes(self, query: str) -> str:
        """
        Search for recipes by name in TheMealDB.

        Args:
            query (str): Search term for recipes

        Returns:
            str: JSON string of recipe search results
        """
        result = self.mealdb_api.search_recipes(query)
        return json.dumps(result)

    def mealdb_get_recipe_by_id(self, meal_id: int) -> str:
        """
        Get a recipe by its ID from TheMealDB.

        Args:
            meal_id (int): The meal ID

        Returns:
            str: JSON string of recipe details
        """
        result = self.mealdb_api.get_recipe_by_id(meal_id)
        return json.dumps(result)

    def mealdb_list_categories(self) -> str:
        """
        Get a list of all meal categories from TheMealDB.

        Returns:
            str: JSON string of meal categories
        """
        result = self.mealdb_api.list_categories()
        return json.dumps(result)

    def mealdb_filter_by_ingredient(self, ingredient: str) -> str:
        """
        Filter recipes by main ingredient.

        Args:
            ingredient (str): Main ingredient to filter by

        Returns:
            str: JSON string of recipes with the specified ingredient
        """
        result = self.mealdb_api.filter_by_ingredient(ingredient)
        return json.dumps(result)

    def get_tools(self) -> List[FunctionTool]:
        """
        Returns a list of all kitchen tools.

        Returns:
            List[FunctionTool]: A list of kitchen-related function tools.
        """
        return [
            # Spoonacular API tools
            FunctionTool(self.spoonacular_search_recipes),
            FunctionTool(self.spoonacular_get_recipe_information),
            FunctionTool(self.spoonacular_analyze_ingredients),
            FunctionTool(self.spoonacular_get_meal_plan),

            # TheMealDB API tools
            FunctionTool(self.mealdb_search_recipes),
            FunctionTool(self.mealdb_get_recipe_by_id),
            FunctionTool(self.mealdb_list_categories),
            FunctionTool(self.mealdb_filter_by_ingredient)
        ]

# Create individual function tools for direct use
try:
    spoonacular_api = SpoonacularAPI()
    # Spoonacular API tools
    spoonacular_search_recipes_tool = FunctionTool(spoonacular_api.search_recipes)
    spoonacular_get_recipe_information_tool = FunctionTool(spoonacular_api.get_recipe_information)
    spoonacular_analyze_ingredients_tool = FunctionTool(spoonacular_api.analyze_ingredients)
    spoonacular_get_meal_plan_tool = FunctionTool(spoonacular_api.get_meal_plan)
except ValueError as e:
    print(f"Warning: {e}")
    print("Spoonacular API tools will not be available.")
    spoonacular_search_recipes_tool = None
    spoonacular_get_recipe_information_tool = None
    spoonacular_analyze_ingredients_tool = None
    spoonacular_get_meal_plan_tool = None

# TheMealDB API tools (free tier available)
mealdb_api = TheMealDBAPI()
mealdb_search_recipes_tool = FunctionTool(mealdb_api.search_recipes)
mealdb_get_recipe_by_id_tool = FunctionTool(mealdb_api.get_recipe_by_id)
mealdb_list_categories_tool = FunctionTool(mealdb_api.list_categories)
mealdb_filter_by_ingredient_tool = FunctionTool(mealdb_api.filter_by_ingredient)

def test_spoonacular_api():
    """Test all Spoonacular API functions."""
    print("\n===== Testing Spoonacular API =====")

    try:
        api = SpoonacularAPI()

        # Test search_recipes
        print("\n1. Testing search_recipes:")
        result = api.search_recipes("pasta", diet="vegetarian", cuisine="Italian")
        print(json.dumps(result, indent=2))

        # Test get_recipe_information
        if "results" in result and len(result["results"]) > 0:
            recipe_id = result["results"][0]["id"]
            print(f"\n2. Testing get_recipe_information for recipe ID {recipe_id}:")
            result = api.get_recipe_information(recipe_id)
            print(json.dumps(result, indent=2))
        else:
            print("\n2. Skipping get_recipe_information (no recipe ID available)")

        # Test analyze_ingredients
        print("\n3. Testing analyze_ingredients:")
        result = api.analyze_ingredients(["1 cup flour", "2 eggs", "1/2 cup milk"])
        print(json.dumps(result, indent=2))

        # Test get_meal_plan
        print("\n4. Testing get_meal_plan:")
        result = api.get_meal_plan(2000, diet="vegetarian", exclude="shellfish")
        print(json.dumps(result, indent=2))

    except ValueError as e:
        print(f"Error: {e}")
        print("Make sure you have set the SPOONACULAR_API_KEY environment variable.")

def test_mealdb_api():
    """Test all TheMealDB API functions."""
    print("\n===== Testing TheMealDB API =====")

    api = TheMealDBAPI()

    # Test search_recipes
    print("\n1. Testing search_recipes:")
    result = api.search_recipes("chicken")
    print(json.dumps(result, indent=2))

    # Test get_recipe_by_id
    if "meals" in result and result["meals"] and len(result["meals"]) > 0:
        meal_id = result["meals"][0]["idMeal"]
        print(f"\n2. Testing get_recipe_by_id for meal ID {meal_id}:")
        result = api.get_recipe_by_id(meal_id)
        print(json.dumps(result, indent=2))
    else:
        print("\n2. Skipping get_recipe_by_id (no meal ID available)")

    # Test list_categories
    print("\n3. Testing list_categories:")
    result = api.list_categories()
    print(json.dumps(result, indent=2))

    # Test filter_by_ingredient
    print("\n4. Testing filter_by_ingredient:")
    result = api.filter_by_ingredient("chicken")
    print(json.dumps(result, indent=2))

def test_kitchen_toolkit():
    """Test the KitchenToolkit with Camel AI tools."""
    print("\n===== Testing KitchenToolkit with Camel AI =====")

    try:
        # Initialize the toolkit
        toolkit = KitchenToolkit()

        # Get all tools
        tools = toolkit.get_tools()
        print(f"\nNumber of tools available: {len(tools)}")

        # Print tool names
        print("\nAvailable tools:")
        for i, tool in enumerate(tools, 1):
            print(f"{i}. {tool.get_function_name()}")

        # Test a Spoonacular tool
        print("\nTesting spoonacular_search_recipes tool:")
        result = json.loads(toolkit.spoonacular_search_recipes("pizza", cuisine="Italian"))
        print(json.dumps(result, indent=2))

        # Test a MealDB tool
        print("\nTesting mealdb_list_categories tool:")
        result = json.loads(toolkit.mealdb_list_categories())
        print(json.dumps(result, indent=2))

    except ValueError as e:
        print(f"Error: {e}")
        print("Some tools may not be available due to missing API keys.")



def main():
    """Main function to test all API functionality."""
    print("===== Kitchen Tool API Tests =====")
    print("This script tests the functionality of the kitchen tool APIs.")
    tool_agent = ChatAgent(
    tools=KitchenToolkit().get_tools(),
)
    result = tool_agent.step("What is the best pizza recipe?")
    print(result)
    # Test Spoonacular API
    test_spoonacular_api()

    # Test TheMealDB API
    test_mealdb_api()

    # # Test KitchenToolkit
    test_kitchen_toolkit()


    print("\n===== All tests completed =====")

if __name__ == "__main__":
    main()
