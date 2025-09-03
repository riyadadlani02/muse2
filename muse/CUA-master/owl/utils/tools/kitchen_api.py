from typing import Dict, List, Any, Optional
import requests


class SpoonacularAPI:
    """Wrapper for the Spoonacular API."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.spoonacular.com"

    def search_recipes(self, query: str, diet: Optional[str] = None,
                      intolerances: Optional[List[str]] = None,
                      cuisine: Optional[str] = None) -> Dict[str, Any]:
        """
        Search for recipes with various filters.

        Args:
            query: Search term
            diet: Diet restriction (e.g., "vegetarian", "vegan")
            intolerances: List of intolerances (e.g., ["gluten", "dairy"])
            cuisine: Cuisine type (e.g., "italian", "chinese")

        Returns:
            Dictionary containing recipe search results
        """
        try:
            endpoint = f"{self.base_url}/recipes/complexSearch"
            params = {
                "apiKey": self.api_key,
                "query": query,
                "number": 10
            }

            if diet:
                params["diet"] = diet
            if intolerances:
                params["intolerances"] = ",".join(intolerances)
            if cuisine:
                params["cuisine"] = cuisine

            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def get_recipe_information(self, recipe_id: int) -> Dict[str, Any]:
        """
        Get detailed information about a specific recipe.

        Args:
            recipe_id: ID of the recipe

        Returns:
            Dictionary containing detailed recipe information
        """
        try:
            endpoint = f"{self.base_url}/recipes/{recipe_id}/information"
            params = {"apiKey": self.api_key}
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def analyze_ingredients(self, ingredients: List[str]) -> Dict[str, Any]:
        """
        Analyze a list of ingredients and provide nutrition information.

        Args:
            ingredients: List of ingredient strings

        Returns:
            Dictionary containing ingredient analysis
        """
        try:
            endpoint = f"{self.base_url}/recipes/parseIngredients"
            headers = {"Content-Type": "application/x-www-form-urlencoded"}
            params = {"apiKey": self.api_key}
            data = {
                "ingredientList": "\n".join(ingredients),
                "servings": 1
            }

            response = requests.post(endpoint, headers=headers, params=params, data=data)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

class TheMealDBAPI:
    """Wrapper for TheMealDB API."""

    def __init__(self, api_key: str = "1"):  # Free API uses key "1"
        self.api_key = api_key
        self.base_url = "https://www.themealdb.com/api/json/v1"

    def search_recipes(self, query: str) -> Dict[str, Any]:
        """
        Search for recipes by name.

        Args:
            query: Recipe name to search for

        Returns:
            Dictionary containing search results
        """
        try:
            endpoint = f"{self.base_url}/{self.api_key}/search.php"
            params = {"s": query}
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def get_recipe_by_id(self, meal_id: int) -> Dict[str, Any]:
        """
        Get a recipe by its ID.

        Args:
            meal_id: ID of the meal

        Returns:
            Dictionary containing recipe details
        """
        try:
            endpoint = f"{self.base_url}/{self.api_key}/lookup.php"
            params = {"i": meal_id}
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def list_categories(self) -> Dict[str, Any]:
        """
        Get a list of all meal categories.

        Returns:
            Dictionary containing meal categories
        """
        try:
            endpoint = f"{self.base_url}/{self.api_key}/categories.php"
            response = requests.get(endpoint)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

class TheMealDBAPI:
    """Wrapper for TheMealDB API."""

    def __init__(self, api_key: str = "1"):  # Free API uses key "1"
        self.api_key = api_key
        self.base_url = "https://www.themealdb.com/api/json/v1"

    def search_recipes(self, query: str) -> Dict[str, Any]:
        """
        Search for recipes by name.

        Args:
            query: Recipe name to search for

        Returns:
            Dictionary containing search results
        """
        try:
            endpoint = f"{self.base_url}/{self.api_key}/search.php"
            params = {"s": query}
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def get_recipe_by_id(self, meal_id: int) -> Dict[str, Any]:
        """
        Get a recipe by its ID.

        Args:
            meal_id: ID of the meal

        Returns:
            Dictionary containing recipe details
        """
        try:
            endpoint = f"{self.base_url}/{self.api_key}/lookup.php"
            params = {"i": meal_id}
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def list_categories(self) -> Dict[str, Any]:
        """
        Get a list of all meal categories.

        Returns:
            Dictionary containing meal categories
        """
        try:
            endpoint = f"{self.base_url}/{self.api_key}/categories.php"
            response = requests.get(endpoint)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}


class InstacartAPI:
    """Wrapper for the Instacart API."""

    def __init__(self, api_key: str, access_token: str):
        self.api_key = api_key
        self.access_token = access_token
        self.base_url = "https://www.instacart.com/v3"
        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "X-Instacart-Api-Key": self.api_key
        }

    def search_products(self, query: str, store_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Search for products on Instacart.

        Args:
            query: Search term
            store_id: ID of the specific store to search in

        Returns:
            Dictionary containing search results
        """
        try:
            endpoint = f"{self.base_url}/search"
            params = {"query": query}

            if store_id:
                params["store_id"] = store_id

            response = requests.get(endpoint, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def add_to_cart(self, product_id: str, quantity: int = 1) -> Dict[str, Any]:
        """
        Add a product to the shopping cart.

        Args:
            product_id: ID of the product to add
            quantity: Quantity to add (default: 1)

        Returns:
            Dictionary containing cart update status
        """
        try:
            endpoint = f"{self.base_url}/cart/add_item"
            data = {
                "item_id": product_id,
                "quantity": quantity
            }

            response = requests.post(endpoint, headers=self.headers, json=data)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def get_cart(self) -> Dict[str, Any]:
        """
        Get the current shopping cart.

        Returns:
            Dictionary containing cart contents
        """
        try:
            endpoint = f"{self.base_url}/cart"
            response = requests.get(endpoint, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}


class WalmartAPI:
    """Wrapper for the Walmart API."""

    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.base_url = "https://marketplace.walmartapis.com/v3"
        self.headers = {
            "WM_SEC.ACCESS_TOKEN": self._get_access_token(),
            "WM_QOS.CORRELATION_ID": "123456",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }

    def _get_access_token(self) -> str:
        """Get access token for Walmart API."""
        try:
            token_url = "https://marketplace.walmartapis.com/v3/token"
            headers = {
                "WM_CONSUMER.ID": self.client_id,
                "WM_CONSUMER.INTIMESTAMP": "123456789",
                "WM_SEC.KEY_VERSION": "1",
                "Accept": "application/json"
            }
            data = {"grant_type": "client_credentials"}

            response = requests.post(token_url, headers=headers, data=data)
            response.raise_for_status()
            return response.json().get("access_token", "")
        except requests.exceptions.RequestException as e:
            print(f"Error getting access token: {str(e)}")
            return ""

    def search_products(self, query: str) -> Dict[str, Any]:
        """
        Search for products on Walmart.

        Args:
            query: Search term

        Returns:
            Dictionary containing search results
        """
        try:
            endpoint = f"{self.base_url}/items/search"
            params = {"query": query}

            response = requests.get(endpoint, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def get_product_details(self, product_id: str) -> Dict[str, Any]:
        """
        Get details for a specific product.

        Args:
            product_id: ID of the product

        Returns:
            Dictionary containing product details
        """
        try:
            endpoint = f"{self.base_url}/items/{product_id}"
            response = requests.get(endpoint, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}


class KrogerAPI:
    """Wrapper for the Kroger API."""

    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.base_url = "https://api.kroger.com/v1"
        self.access_token = self._get_access_token()
        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }

    def _get_access_token(self) -> str:
        """Get access token for Kroger API."""
        try:
            token_url = f"{self.base_url}/connect/oauth2/token"
            headers = {
                "Content-Type": "application/x-www-form-urlencoded"
            }
            data = {
                "grant_type": "client_credentials",
                "scope": "product.compact"
            }

            response = requests.post(
                token_url,
                headers=headers,
                data=data,
                auth=(self.client_id, self.client_secret)
            )
            response.raise_for_status()
            return response.json().get("access_token", "")
        except requests.exceptions.RequestException as e:
            print(f"Error getting access token: {str(e)}")
            return ""

    def search_products(self, term: str, location_id: str, limit: int = 10) -> Dict[str, Any]:
        """
        Search for products in a specific Kroger store.

        Args:
            term: Search term
            location_id: ID of the Kroger store location
            limit: Maximum number of results to return

        Returns:
            Dictionary containing product search results
        """
        try:
            endpoint = f"{self.base_url}/products"
            params = {
                "filter.term": term,
                "filter.locationId": location_id,
                "filter.limit": limit
            }

            response = requests.get(endpoint, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def get_product_details(self, product_id: str, location_id: str) -> Dict[str, Any]:
        """
        Get details for a specific product at a specific location.

        Args:
            product_id: ID of the product
            location_id: ID of the Kroger store location

        Returns:
            Dictionary containing product details
        """
        try:
            endpoint = f"{self.base_url}/products/{product_id}"
            params = {"filter.locationId": location_id}

            response = requests.get(endpoint, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def get_locations(self, zipcode: str, radius: int = 10) -> Dict[str, Any]:
        """
        Find Kroger store locations near a zipcode.

        Args:
            zipcode: Zipcode to search near
            radius: Search radius in miles

        Returns:
            Dictionary containing nearby store locations
        """
        try:
            endpoint = f"{self.base_url}/locations"
            params = {
                "filter.zipCode.near": zipcode,
                "filter.radiusInMiles": radius
            }

            response = requests.get(endpoint, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}
