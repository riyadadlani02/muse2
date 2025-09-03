from datetime import datetime, timedelta
from camel.toolkits import FunctionTool
from typing import List, Optional
import json
from dotenv import load_dotenv

# Import the travel API services
from owl.utils.tools.travel_api import (
    OpenCageDataAPI,
    ExchangeRatesAPI,
    FreeCurrencyAPI,
    OpenWeatherMapAPI,
    AmadeusAPI
)

# Load environment variables
load_dotenv()

class TravelToolkit:
    """A toolkit for travel-related operations using various travel APIs."""

    def __init__(self,
                opencagedata_api_key=None,
                exchangerates_api_key=None,
                openweathermap_api_key=None,
                amadeus_api_key=None,
                amadeus_api_secret=None,
                use_free_currency_api=True):  # Added parameter to choose which currency API to use
        """Initialize the TravelToolkit with API credentials."""
        # Initialize API clients
        try:
            self.geocoder_api = OpenCageDataAPI(api_key=opencagedata_api_key)
        except ValueError as e:
            print(f"Warning: {e}")
            self.geocoder_api = None

        # Use FreeCurrencyAPI by default (no API key required)
        if use_free_currency_api:
            try:
                self.exchange_api = FreeCurrencyAPI()
                print("Using FreeCurrencyAPI for currency conversion (no API key required)")
            except Exception as e:
                print(f"Warning: Error initializing FreeCurrencyAPI: {e}")
                self.exchange_api = None
        else:
            # Fall back to ExchangeRatesAPI if specifically requested
            try:
                self.exchange_api = ExchangeRatesAPI(api_key=exchangerates_api_key)
                print("Using ExchangeRatesAPI for currency conversion")
            except ValueError as e:
                print(f"Warning: {e}")
                self.exchange_api = None

        try:
            self.weather_api = OpenWeatherMapAPI(api_key=openweathermap_api_key)
        except ValueError as e:
            print(f"Warning: {e}")
            self.weather_api = None

        try:
            self.flight_api = AmadeusAPI(api_key=amadeus_api_key, api_secret=amadeus_api_secret)
        except ValueError as e:
            print(f"Warning: {e}")
            self.flight_api = None

    # OpenCageData API tools
    def geocode_location(self, query: str) -> str:
        """
        Convert an address or location name to coordinates.

        Args:
            query (str): The location or address to geocode

        Returns:
            str: JSON string of geocoding results
        """
        if not self.geocoder_api:
            return json.dumps({"error": "Geocoder API not available", "status": "failed"})

        result = self.geocoder_api.geocode(query)
        return json.dumps(result)

    def reverse_geocode(self, lat: float, lng: float) -> str:
        """
        Convert coordinates to address and location information.

        Args:
            lat (float): Latitude
            lng (float): Longitude

        Returns:
            str: JSON string of reverse geocoding results
        """
        if not self.geocoder_api:
            return json.dumps({"error": "Geocoder API not available", "status": "failed"})

        result = self.geocoder_api.reverse_geocode(lat, lng)
        return json.dumps(result)

    # Currency API tools
    def get_latest_rates(self, base_currency: str = 'USD') -> str:
        """
        Get latest exchange rates with specified base currency.

        Args:
            base_currency (str): Base currency code (e.g., 'USD', 'EUR')

        Returns:
            str: JSON string of exchange rates
        """
        if not self.exchange_api:
            return json.dumps({"error": "Currency API not available", "status": "failed"})

        result = self.exchange_api.get_latest_rates(base_currency)
        return json.dumps(result)

    def convert_currency(self, from_currency: str, to_currency: str, amount: float) -> str:
        """
        Convert an amount from one currency to another.

        Args:
            from_currency (str): Source currency code
            to_currency (str): Target currency code
            amount (float): Amount to convert

        Returns:
            str: JSON string of currency conversion result
        """
        if not self.exchange_api:
            return json.dumps({"error": "Currency API not available", "status": "failed"})

        result = self.exchange_api.convert_currency(from_currency, to_currency, amount)
        return json.dumps(result)

    def get_available_currencies(self) -> str:
        """
        Get a list of all available currencies.

        Returns:
            str: JSON string of available currencies
        """
        if not self.exchange_api:
            return json.dumps({"error": "Currency API not available", "status": "failed"})

        # Check if we're using FreeCurrencyAPI which has this method
        if isinstance(self.exchange_api, FreeCurrencyAPI):
            result = self.exchange_api.get_available_currencies()
            return json.dumps(result)
        else:
            # For ExchangeRatesAPI, we don't have a direct method, so return a message
            return json.dumps({
                "error": "This method is only available with FreeCurrencyAPI",
                "status": "failed"
            })

    # OpenWeatherMap API tools
    def get_current_weather(self, city: str, units: str = 'metric') -> str:
        """
        Get current weather data for a city.

        Args:
            city (str): City name
            units (str): Units of measurement ('metric', 'imperial', or 'standard')

        Returns:
            str: JSON string of current weather data
        """
        if not self.weather_api:
            return json.dumps({"error": "Weather API not available", "status": "failed"})

        result = self.weather_api.get_current_weather(city, units)
        return json.dumps(result)

    def get_weather_by_coordinates(self, lat: float, lon: float, units: str = 'metric') -> str:
        """
        Get current weather data by geographic coordinates.

        Args:
            lat (float): Latitude
            lon (float): Longitude
            units (str): Units of measurement ('metric', 'imperial', or 'standard')

        Returns:
            str: JSON string of current weather data
        """
        if not self.weather_api:
            return json.dumps({"error": "Weather API not available", "status": "failed"})

        result = self.weather_api.get_weather_by_coordinates(lat, lon, units)
        return json.dumps(result)

    def get_weather_forecast(self, city: str, units: str = 'metric') -> str:
        """
        Get 5-day weather forecast for a city.

        Args:
            city (str): City name
            units (str): Units of measurement ('metric', 'imperial', or 'standard')

        Returns:
            str: JSON string of weather forecast data
        """
        if not self.weather_api:
            return json.dumps({"error": "Weather API not available", "status": "failed"})

        result = self.weather_api.get_forecast(city, units)
        return json.dumps(result)

    # Flight API tools
    def search_flights(self,
                      origin: str,
                      destination: str,
                      departure_date: str,
                      return_date: Optional[str] = None,
                      currency: str = "USD",
                      adults: int = 1,
                      max_results: int = 10,
                      travel_class: str = "ECONOMY") -> str:
        """
        Search for flights with various parameters.

        Args:
            origin (str): The IATA code of the origin airport (e.g., 'JFK')
            destination (str): The IATA code of the destination airport (e.g., 'LAX')
            departure_date (str): Departure date in YYYY-MM-DD format
            return_date (str, optional): Return date in YYYY-MM-DD format
            currency (str): Currency code (e.g., 'USD', 'EUR')
            adults (int): Number of adult passengers
            max_results (int): Maximum number of results to return
            travel_class (str): Travel class ('ECONOMY', 'PREMIUM_ECONOMY', 'BUSINESS', 'FIRST')

        Returns:
            str: JSON string of flight search results
        """
        if not self.flight_api:
            return json.dumps({"error": "Flight API not available", "status": "failed"})

        result = self.flight_api.search_flights(
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            return_date=return_date,
            currency=currency,
            adults=adults,
            max_results=max_results,
            travel_class=travel_class
        )
        return json.dumps(result)

    async def search_flights_async(self,
                                origin: str,
                                destination: str,
                                departure_date: str,
                                return_date: Optional[str] = None,
                                currency: str = "USD",
                                adults: int = 1,
                                max_results: int = 10,
                                travel_class: str = "ECONOMY") -> str:
        """
        Async version of flight search using aiohttp.

        Args:
            origin (str): The IATA code of the origin airport (e.g., 'JFK')
            destination (str): The IATA code of the destination airport (e.g., 'LAX')
            departure_date (str): Departure date in YYYY-MM-DD format
            return_date (str, optional): Return date in YYYY-MM-DD format
            currency (str): Currency code (e.g., 'USD', 'EUR')
            adults (int): Number of adult passengers
            max_results (int): Maximum number of results to return
            travel_class (str): Travel class ('ECONOMY', 'PREMIUM_ECONOMY', 'BUSINESS', 'FIRST')

        Returns:
            str: JSON string of flight search results
        """
        if not self.flight_api:
            return json.dumps({"error": "Flight API not available", "status": "failed"})

        result = await self.flight_api.search_flights_async(
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            return_date=return_date,
            currency=currency,
            adults=adults,
            max_results=max_results,
            travel_class=travel_class
        )
        return json.dumps(result)

    def get_tools(self) -> List[FunctionTool]:
        """
        Returns a list of all travel tools.

        Returns:
            List[FunctionTool]: A list of travel-related function tools.
        """
        tools = []

        # Add OpenCageData API tools if available
        if self.geocoder_api:
            tools.extend([
                FunctionTool(self.geocode_location),
                FunctionTool(self.reverse_geocode)
            ])

        # Add Currency API tools if available
        if self.exchange_api:
            tools.extend([
                FunctionTool(self.get_latest_rates),
                FunctionTool(self.convert_currency)
            ])

            # Add get_available_currencies if using FreeCurrencyAPI
            if isinstance(self.exchange_api, FreeCurrencyAPI):
                tools.append(FunctionTool(self.get_available_currencies))

        # Add OpenWeatherMap API tools if available
        if self.weather_api:
            tools.extend([
                FunctionTool(self.get_current_weather),
                FunctionTool(self.get_weather_by_coordinates),
                FunctionTool(self.get_weather_forecast)
            ])

        # Add Flight API tools if available
        if self.flight_api:
            tools.extend([
                FunctionTool(self.search_flights),
            ])

        tools.extend([
                FunctionTool(self.get_date_after_days),
                FunctionTool(self.get_current_date),
            ])
        return tools
    def get_date_after_days(self,num_days:int=0) -> str:
        """
        Get the date after a given number of days.
        """
        return (datetime.now() + timedelta(days=num_days)).strftime("%Y-%m-%d")
    def get_current_date(self) -> str:
        """
        Get the current date.
        """
        return datetime.now().strftime("%Y-%m-%d")

# Create individual function tools for direct use
try:
    geocoder_api = OpenCageDataAPI()
    geocode_location_tool = FunctionTool(geocoder_api.geocode)
    reverse_geocode_tool = FunctionTool(geocoder_api.reverse_geocode)
except ValueError as e:
    print(f"Warning: {e}")
    print("OpenCageData API tools will not be available.")
    geocode_location_tool = None
    reverse_geocode_tool = None

# Use FreeCurrencyAPI by default (no API key required)
try:
    currency_api = FreeCurrencyAPI()
    get_latest_rates_tool = FunctionTool(currency_api.get_latest_rates)
    convert_currency_tool = FunctionTool(currency_api.convert_currency)
    get_available_currencies_tool = FunctionTool(currency_api.get_available_currencies)
    print("Using FreeCurrencyAPI for currency conversion (no API key required)")
except Exception as e:
    print(f"Warning: Error initializing FreeCurrencyAPI: {e}")
    # Fall back to ExchangeRatesAPI if FreeCurrencyAPI fails
    try:
        exchange_api = ExchangeRatesAPI()
        get_latest_rates_tool = FunctionTool(exchange_api.get_latest_rates)
        convert_currency_tool = FunctionTool(exchange_api.convert_currency)
        get_available_currencies_tool = None
        print("Using ExchangeRatesAPI for currency conversion")
    except ValueError as e:
        print(f"Warning: {e}")
        print("Currency API tools will not be available.")
        get_latest_rates_tool = None
        convert_currency_tool = None
        get_available_currencies_tool = None

try:
    weather_api = OpenWeatherMapAPI()
    get_current_weather_tool = FunctionTool(weather_api.get_current_weather)
    get_weather_by_coordinates_tool = FunctionTool(weather_api.get_weather_by_coordinates)
    get_weather_forecast_tool = FunctionTool(weather_api.get_forecast)
except ValueError as e:
    print(f"Warning: {e}")
    print("OpenWeatherMap API tools will not be available.")
    get_current_weather_tool = None
    get_weather_by_coordinates_tool = None
    get_weather_forecast_tool = None

try:
    flight_api = AmadeusAPI()
    search_flights_tool = FunctionTool(flight_api.search_flights)
    search_flights_async_tool = FunctionTool(flight_api.search_flights_async)
except ValueError as e:
    print(f"Warning: {e}")
    print("Amadeus API tools will not be available.")
    search_flights_tool = None
    search_flights_async_tool = None

def test_geocoder_tools():
    """Test OpenCageData API tools."""
    print("\n===== Testing OpenCageData API Tools =====")

    try:
        toolkit = TravelToolkit()

        if toolkit.geocoder_api:
            # Test geocode_location
            print("\n1. Testing geocode_location:")
            location = "Eiffel Tower, Paris"
            print(f"Geocoding: {location}")
            result = json.loads(toolkit.geocode_location(location))
            print(json.dumps(result, indent=2))

            # Test reverse_geocode if coordinates are available
            if "results" in result and len(result["results"]) > 0:
                coords = result["results"][0]["geometry"]
                print(f"\n2. Testing reverse_geocode for coordinates {coords['lat']}, {coords['lng']}:")
                result = json.loads(toolkit.reverse_geocode(coords["lat"], coords["lng"]))
                print(json.dumps(result, indent=2))
            else:
                print("\n2. Skipping reverse_geocode (no coordinates available)")
        else:
            print("OpenCageData API not available.")
    except Exception as e:
        print(f"Error: {e}")

def test_currency_tools():
    """Test Currency API tools."""
    print("\n===== Testing Currency API Tools =====")

    try:
        toolkit = TravelToolkit()

        if toolkit.exchange_api:
            # Test get_available_currencies if using FreeCurrencyAPI
            if isinstance(toolkit.exchange_api, FreeCurrencyAPI):
                print("\n1. Testing get_available_currencies:")
                result = json.loads(toolkit.get_available_currencies())
                if result["status"] == "success":
                    print(f"Found {len(result['currencies'])} currencies")
                    # Print first 5 currencies as example
                    print("Sample currencies:", list(result["currencies"].items())[:5])
                else:
                    print(f"Error: {result.get('error')}")

            # Test get_latest_rates
            print("\n2. Testing get_latest_rates:")
            result = json.loads(toolkit.get_latest_rates("USD"))
            print(json.dumps(result, indent=2))

            # Test convert_currency (USD to EUR)
            print("\n3. Testing convert_currency (USD to EUR):")
            amount = 100
            from_currency = "USD"
            to_currency = "EUR"
            print(f"Converting {amount} {from_currency} to {to_currency}")
            result = json.loads(toolkit.convert_currency(from_currency, to_currency, amount))
            print(json.dumps(result, indent=2))

            # Test convert_currency (EUR to USD)
            print("\n4. Testing convert_currency (EUR to USD):")
            amount = 100
            from_currency = "EUR"
            to_currency = "USD"
            print(f"Converting {amount} {from_currency} to {to_currency}")
            result = json.loads(toolkit.convert_currency(from_currency, to_currency, amount))
            print(json.dumps(result, indent=2))
        else:
            print("Currency API not available.")
    except Exception as e:
        print(f"Error: {e}")

def test_weather_tools():
    """Test OpenWeatherMap API tools."""
    print("\n===== Testing OpenWeatherMap API Tools =====")

    try:
        toolkit = TravelToolkit()

        if toolkit.weather_api:
            # Test get_current_weather
            print("\n1. Testing get_current_weather:")
            city = "London"
            print(f"Getting current weather for {city}")
            result = json.loads(toolkit.get_current_weather(city))
            print(json.dumps(result, indent=2))

            # Test get_weather_forecast
            print("\n2. Testing get_weather_forecast:")
            print(f"Getting weather forecast for {city}")
            result = json.loads(toolkit.get_weather_forecast(city))
            print(json.dumps(result, indent=2))

            # Test get_weather_by_coordinates if coordinates are available
            if "coord" in result:
                lat = result["coord"]["lat"]
                lon = result["coord"]["lon"]
                print(f"\n3. Testing get_weather_by_coordinates for coordinates {lat}, {lon}:")
                result = json.loads(toolkit.get_weather_by_coordinates(lat, lon))
                print(json.dumps(result, indent=2))
            else:
                print("\n3. Skipping get_weather_by_coordinates (no coordinates available)")
        else:
            print("OpenWeatherMap API not available.")
    except Exception as e:
        print(f"Error: {e}")

async def test_flight_tools():
    """Test Flight API tools."""
    print("\n===== Testing Flight API Tools =====")

    try:
        toolkit = TravelToolkit()

        if toolkit.flight_api:
            # Test search_flights
            print("\n1. Testing search_flights:")
            origin = "JFK"
            destination = "LAX"
            departure_date = "2024-05-01"
            return_date = "2024-05-08"
            currency = "USD"
            adults = 2
            max_results = 5
            travel_class = "ECONOMY"
            print(f"Searching flights from {origin} to {destination} with parameters:")
            print(f"Departure date: {departure_date}, Return date: {return_date}, Currency: {currency}, Adults: {adults}, Max results: {max_results}, Travel class: {travel_class}")
            result = json.loads(toolkit.search_flights(origin, destination, departure_date, return_date, currency, adults, max_results, travel_class))
            print(json.dumps(result, indent=2))

            # Test search_flights_async
            print("\n2. Testing search_flights_async:")
            print(f"Searching flights from {origin} to {destination} asynchronously")
            result = json.loads(await toolkit.search_flights_async(origin, destination, departure_date, return_date, currency, adults, max_results, travel_class))
            print(json.dumps(result, indent=2))
        else:
            print("Flight API not available.")
    except Exception as e:
        print(f"Error: {e}")

def test_travel_toolkit():
    """Test the TravelToolkit with Camel AI tools."""
    print("\n===== Testing TravelToolkit with Camel AI =====")

    try:
        # Initialize the toolkit
        toolkit = TravelToolkit()

        # Get all tools
        tools = toolkit.get_tools()
        print(f"\nNumber of tools available: {len(tools)}")

        # Print tool names
        print("\nAvailable tools:")
        for i, tool in enumerate(tools, 1):
            print(f"{i}. {tool.get_function_name()}")

        # Print a tool schema example
        if tools:
            print("\nTool Schema Example:")
            schema = tools[0].get_openai_function_schema()
            print(json.dumps(schema, indent=2))

    except Exception as e:
        print(f"Error: {e}")
        print("Some tools may not be available due to missing API keys.")

async def main():
    """Main function to test all API functionality."""
    print("===== Travel Tool API Tests =====")
    print("This script tests the functionality of the travel tool APIs.")

    # Test OpenCageData API tools
    test_geocoder_tools()

    # Test Currency API tools
    test_currency_tools()

    # Test OpenWeatherMap API tools
    test_weather_tools()

    # Test Flight API tools
    await test_flight_tools()

    # Test TravelToolkit
    test_travel_toolkit()

    print("\n===== All tests completed =====")

if __name__ == "__main__":
    asyncio.run(main())
