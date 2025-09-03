import os
import requests
from dotenv import load_dotenv
from typing import Dict, Any, Optional
import aiohttp
from datetime import datetime, timedelta
from contextlib import asynccontextmanager

# Load environment variables
load_dotenv()

class TokenManager:
    def __init__(self):
        self.access_token = None
        self.expires_at = None

    def get_valid_token(self):
        if not self.access_token or not self.expires_at or datetime.now() >= self.expires_at:
            self._refresh_token()
        return self.access_token

    def _refresh_token(self):
        auth_url = "https://test.api.amadeus.com/v1/security/oauth2/token"
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        response = requests.post(
            auth_url,
            headers=headers,
            data={
                "grant_type": "client_credentials",
                "client_id": os.getenv("AMADEUS_API_KEY"),
                "client_secret": os.getenv("AMADEUS_API_SECRET"),
            },
        )
        response.raise_for_status()
        data = response.json()
        self.access_token = data["access_token"]
        self.expires_at = datetime.now() + timedelta(seconds=data["expires_in"] - 60)

class OpenCageDataAPI:
    """Utility class for interacting with the OpenCage Data API for geocoding services."""

    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv('OPENCAGEDATA_API_KEY')
        self.base_url = "https://api.opencagedata.com/geocode/v1/json"

        if not self.api_key:
            raise ValueError("OpenCageData API key is required. Set OPENCAGEDATA_API_KEY environment variable or pass it to the constructor.")

    def geocode(self, query: str) -> Dict[str, Any]:
        """Convert an address or location name to coordinates."""
        params = {
            'q': query,
            'key': self.api_key
        }
        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "failed"}

    def reverse_geocode(self, lat: float, lng: float) -> Dict[str, Any]:
        """Convert coordinates to address and location information."""
        query = f"{lat},{lng}"
        return self.geocode(query)


class FreeCurrencyAPI:
    """
    Utility class for interacting with the free currency-api by fawazahmed0.
    This is a completely free alternative to ExchangeRatesAPI with no API key required.

    Features:
    - No API key required
    - No rate limits
    - 200+ currencies including cryptocurrencies
    - Any base currency supported
    - Daily updated rates
    """

    def __init__(self):
        """Initialize the FreeCurrencyAPI client."""
        # Primary URL using JSDelivr CDN
        self.primary_url = "https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1"
        # Fallback URL on Cloudflare
        self.fallback_url = "https://latest.currency-api.pages.dev/v1"

    def get_latest_rates(self, base_currency: str = 'usd') -> Dict[str, Any]:
        """
        Get latest exchange rates with specified base currency.

        Args:
            base_currency (str): Base currency code (e.g., 'usd', 'eur')

        Returns:
            Dict: Exchange rates data
        """
        # Convert to lowercase as the API requires lowercase currency codes
        base_currency = base_currency.lower()

        # Try primary URL first
        endpoint = f"{self.primary_url}/currencies/{base_currency}.json"

        try:
            response = requests.get(endpoint)
            response.raise_for_status()
            result = response.json()
            return {
                "base": base_currency.upper(),
                "date": result.get("date", ""),
                "rates": result.get(base_currency, {}),
                "status": "success"
            }
        except requests.exceptions.RequestException as e:
            # Try fallback URL if primary fails
            try:
                fallback_endpoint = f"{self.fallback_url}/currencies/{base_currency}.json"
                response = requests.get(fallback_endpoint)
                response.raise_for_status()
                result = response.json()
                return {
                    "base": base_currency.upper(),
                    "date": result.get("date", ""),
                    "rates": result.get(base_currency, {}),
                    "status": "success"
                }
            except requests.exceptions.RequestException as fallback_error:
                return {
                    "error": f"Primary error: {str(e)}. Fallback error: {str(fallback_error)}",
                    "status": "failed"
                }

    def convert_currency(self, from_currency: str, to_currency: str, amount: float) -> Dict[str, Any]:
        """
        Convert an amount from one currency to another.

        Args:
            from_currency (str): Source currency code
            to_currency (str): Target currency code
            amount (float): Amount to convert

        Returns:
            Dict: Currency conversion result
        """
        # Convert to lowercase as the API requires lowercase currency codes
        from_currency = from_currency.lower()
        to_currency = to_currency.lower()

        result = {
            "from": from_currency.upper(),
            "to": to_currency.upper(),
            "amount": amount,
            "status": "failed"
        }

        try:
            # Get latest rates with from_currency as base
            rates = self.get_latest_rates(from_currency)

            if rates["status"] == "failed":
                result["error"] = rates["error"]
                return result

            # Get the exchange rate for the target currency
            if to_currency in rates["rates"]:
                rate = rates["rates"][to_currency]
                converted_amount = amount * rate

                # Add conversion results
                result["converted_amount"] = converted_amount
                result["rate"] = rate
                result["date"] = rates.get("date", "")
                result["status"] = "success"
                return result
            else:
                result["error"] = f"Currency {to_currency.upper()} not found in exchange rates"
                return result

        except Exception as e:
            result["error"] = str(e)
            return result

    def get_available_currencies(self) -> Dict[str, Any]:
        """
        Get a list of all available currencies.

        Returns:
            Dict: List of available currencies with their names
        """
        endpoint = f"{self.primary_url}/currencies.json"

        try:
            response = requests.get(endpoint)
            response.raise_for_status()
            return {
                "currencies": response.json(),
                "status": "success"
            }
        except requests.exceptions.RequestException as e:
            # Try fallback URL if primary fails
            try:
                fallback_endpoint = f"{self.fallback_url}/currencies.json"
                response = requests.get(fallback_endpoint)
                response.raise_for_status()
                return {
                    "currencies": response.json(),
                    "status": "success"
                }
            except requests.exceptions.RequestException as fallback_error:
                return {
                    "error": f"Primary error: {str(e)}. Fallback error: {str(fallback_error)}",
                    "status": "failed"
                }


class ExchangeRatesAPI:
    """Utility class for interacting with ExchangeRates API for currency conversion."""

    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv('EXCHANGERATESAPI_API_KEY')
        self.base_url = "http://api.exchangeratesapi.io/v1"
        self.is_free_tier = True  # Assume free tier by default

        if not self.api_key:
            raise ValueError("ExchangeRates API key is required. Set EXCHANGERATESAPI_API_KEY environment variable or pass it to the constructor.")

    def get_latest_rates(self, base_currency: str = 'EUR') -> Dict[str, Any]:
        """
        Get latest exchange rates with specified base currency.
        Note: Free tier only supports EUR as base currency.

        Args:
            base_currency (str): Base currency code (e.g., 'USD', 'EUR')

        Returns:
            Dict: Exchange rates data
        """
        endpoint = f"{self.base_url}/latest"

        # For free tier, only EUR is allowed as base currency
        params = {
            'access_key': self.api_key
        }

        # Only add base parameter if not using free tier or if base is EUR
        if not self.is_free_tier or base_currency == 'EUR':
            params['base'] = base_currency

        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            result = response.json()

            # If we requested a non-EUR base but got EUR (free tier limitation),
            # add a note to the result
            if base_currency != 'EUR' and self.is_free_tier:
                result['note'] = "Free tier only supports EUR as base currency. Results are in EUR."

            return result
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "failed"}

    def convert_currency(self, from_currency: str, to_currency: str, amount: float) -> Dict[str, Any]:
        """
        Convert an amount from one currency to another.
        Note: Free tier only supports EUR as base currency, so conversions are done via EUR.

        Args:
            from_currency (str): Source currency code
            to_currency (str): Target currency code
            amount (float): Amount to convert

        Returns:
            Dict: Currency conversion result
        """
        result = {
            "from": from_currency,
            "to": to_currency,
            "amount": amount,
            "status": "failed"
        }

        try:
            # Get latest rates with EUR as base (free tier limitation)
            rates = self.get_latest_rates('EUR')

            if 'rates' not in rates:
                result["error"] = f"Could not retrieve exchange rates: {rates.get('error', 'Unknown error')}"
                return result

            # If from_currency is not EUR, we need to convert via EUR
            if from_currency != 'EUR':
                if from_currency not in rates['rates']:
                    result["error"] = f"Currency {from_currency} not found in exchange rates"
                    return result

                # Convert amount to EUR first
                eur_rate = rates['rates'][from_currency]
                amount_in_eur = amount / eur_rate
            else:
                # Amount is already in EUR
                amount_in_eur = amount

            # Now convert from EUR to target currency
            if to_currency == 'EUR':
                converted_amount = amount_in_eur
                rate = 1.0
            elif to_currency in rates['rates']:
                rate = rates['rates'][to_currency]
                converted_amount = amount_in_eur * rate
            else:
                result["error"] = f"Currency {to_currency} not found in exchange rates"
                return result

            # Add conversion results
            result["converted_amount"] = converted_amount
            result["rate"] = rate if from_currency == 'EUR' else rate / rates['rates'][from_currency]
            result["status"] = "success"

            # Add note about free tier limitation if applicable
            if self.is_free_tier and from_currency != 'EUR':
                result["note"] = "Free tier conversion done via EUR as intermediate currency"

            return result
        except Exception as e:
            result["error"] = str(e)
            return result


class OpenWeatherMapAPI:
    """Utility class for interacting with the OpenWeatherMap API for weather data."""

    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv('OPENWEATHERMAP_API_KEY')
        self.base_url = "https://api.openweathermap.org/data/2.5"

        if not self.api_key:
            raise ValueError("OpenWeatherMap API key is required. Set OPENWEATHERMAP_API_KEY environment variable or pass it to the constructor.")

    def get_current_weather(self, city: str, units: str = 'metric') -> Dict[str, Any]:
        """Get current weather data for a city."""
        endpoint = f"{self.base_url}/weather"
        params = {
            'q': city,
            'appid': self.api_key,
            'units': units
        }
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "failed"}

    def get_weather_by_coordinates(self, lat: float, lon: float, units: str = 'metric') -> Dict[str, Any]:
        """Get current weather data by geographic coordinates."""
        endpoint = f"{self.base_url}/weather"
        params = {
            'lat': lat,
            'lon': lon,
            'appid': self.api_key,
            'units': units
        }
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "failed"}

    def get_forecast(self, city: str, units: str = 'metric') -> Dict[str, Any]:
        """Get 5-day weather forecast for a city."""
        endpoint = f"{self.base_url}/forecast"
        params = {
            'q': city,
            'appid': self.api_key,
            'units': units
        }
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "failed"}


class AmadeusAPI:
    """Utility class for interacting with the Amadeus API for flight data."""

    def __init__(self, api_key=None, api_secret=None):
        self.api_key = api_key or os.getenv('AMADEUS_API_KEY')
        self.api_secret = api_secret or os.getenv('AMADEUS_API_SECRET')
        self.token_manager = TokenManager()
        self.base_url = "https://test.api.amadeus.com/v2"

        if not self.api_key or not self.api_secret:
            raise ValueError("Amadeus API key and secret are required. Set AMADEUS_API_KEY and AMADEUS_API_SECRET environment variables or pass them to the constructor.")

    def _get_headers(self):
        """Get headers with valid access token."""
        return {
            "Authorization": f"Bearer {self.token_manager.get_valid_token()}",
            "Accept": "application/json",
        }

    def search_flights(self,
                      origin: str,
                      destination: str,
                      departure_date: str,
                      return_date: Optional[str] = None,
                      currency: str = "USD",
                      adults: int = 1,
                      max_results: int = 10,
                      travel_class: str = "ECONOMY") -> Dict[str, Any]:
        """Search for flights with various parameters."""
        endpoint = f"{self.base_url}/shopping/flight-offers"
        params = {
            "originLocationCode": origin,
            "destinationLocationCode": destination,
            "departureDate": departure_date,
            "adults": str(adults),
            "max": str(max_results),
            "currencyCode": currency,
            "nonStop": "false",
            "travelClass": travel_class,
        }

        if return_date:
            params["returnDate"] = return_date

        try:
            response = requests.get(endpoint, headers=self._get_headers(), params=params)
            response.raise_for_status()
            data = response.json()

            if not data.get("data"):
                return {
                    "status": "error",
                    "message": "No flight offers found"
                }

            formatted_flights = []
            for offer in data["data"]:
                itinerary = offer["itineraries"][0]
                segment = itinerary["segments"][0]

                booking_link = (
                    f"https://test.api.amadeus.com/v1/booking/flight-orders?"
                    f"offerId={offer['id']}&"
                    f"originLocationCode={origin}&"
                    f"destinationLocationCode={destination}&"
                    f"departureDate={departure_date}&"
                    f"adults={adults}"
                )

                flight_info = {
                    'id': offer['id'],
                    'price': float(offer["price"]["total"]),
                    'currency': offer["price"]["currency"],
                    'airline': segment["carrierCode"],
                    'departure': {
                        'airport': segment["departure"]["iataCode"],
                        'scheduled': segment["departure"]["at"],
                    },
                    'arrival': {
                        'airport': segment["arrival"]["iataCode"],
                        'scheduled': segment["arrival"]["at"],
                    },
                    'duration': itinerary["duration"],
                    'stops': len(itinerary["segments"]) - 1,
                    'booking_link': booking_link
                }
                formatted_flights.append(flight_info)

            return {
                'status': 'success',
                'data': formatted_flights
            }

        except requests.exceptions.RequestException as e:
            error_data = {}
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_data = e.response.json()
                except:
                    pass

            error_detail = error_data.get("errors", [{}])[0].get("detail", "No detail provided")
            error_code = error_data.get("errors", [{}])[0].get("code", "Unknown code")

            return {
                "status": "error",
                "code": error_code,
                "message": f"Failed to connect to Amadeus API: {error_detail}",
                "details": str(e)
            }

    async def search_flights_async(self,
                                origin: str,
                                destination: str,
                                departure_date: str,
                                return_date: Optional[str] = None,
                                currency: str = "USD",
                                adults: int = 1,
                                max_results: int = 10,
                                travel_class: str = "ECONOMY") -> Dict[str, Any]:
        """Async version of flight search using aiohttp"""
        async with self._get_aiohttp_session() as session:
            endpoint = f"{self.base_url}/shopping/flight-offers"
            params = {
                "originLocationCode": origin,
                "destinationLocationCode": destination,
                "departureDate": departure_date,
                "adults": str(adults),
                "max": str(max_results),
                "currencyCode": currency,
                "nonStop": "false",
                "travelClass": travel_class,
            }

            if return_date:
                params["returnDate"] = return_date

            try:
                async with session.get(endpoint, headers=self._get_headers(), params=params) as response:
                    if not response.ok:
                        error_data = await response.json()
                        error_detail = error_data.get("errors", [{}])[0].get("detail", "No detail provided")
                        error_code = error_data.get("errors", [{}])[0].get("code", "Unknown code")
                        return {
                            "status": "error",
                            "code": error_code,
                            "message": f"Amadeus API error: {error_detail}"
                        }

                    data = await response.json()

                    if not data.get("data"):
                        return {
                            "status": "error",
                            "message": "No flight offers found"
                        }

                    formatted_flights = []
                    for offer in data["data"]:
                        itinerary = offer["itineraries"][0]
                        segment = itinerary["segments"][0]

                        booking_link = (
                            f"https://test.api.amadeus.com/v1/booking/flight-orders?"
                            f"offerId={offer['id']}&"
                            f"originLocationCode={origin}&"
                            f"destinationLocationCode={destination}&"
                            f"departureDate={departure_date}&"
                            f"adults={adults}"
                        )

                        flight_info = {
                            'id': offer['id'],
                            'price': float(offer["price"]["total"]),
                            'currency': offer["price"]["currency"],
                            'airline': segment["carrierCode"],
                            'departure': {
                                'airport': segment["departure"]["iataCode"],
                                'scheduled': segment["departure"]["at"],
                            },
                            'arrival': {
                                'airport': segment["arrival"]["iataCode"],
                                'scheduled': segment["arrival"]["at"],
                            },
                            'duration': itinerary["duration"],
                            'stops': len(itinerary["segments"]) - 1,
                            'booking_link': booking_link
                        }
                        formatted_flights.append(flight_info)

                    return {
                        'status': 'success',
                        'data': formatted_flights
                    }

            except Exception as e:
                return {
                    "status": "error",
                    "message": f"Failed to connect to Amadeus API: {str(e)}"
                }

    @asynccontextmanager
    async def _get_aiohttp_session(self):
        """Create and manage aiohttp ClientSession with connection pooling"""
        async with aiohttp.ClientSession(
            connector=aiohttp.TCPConnector(
                limit=20,
                ttl_dns_cache=300,
                use_dns_cache=True,
            )
        ) as session:
            yield session


def test_apis():
    """Test function to demonstrate usage of all travel API services."""
    print("Testing Travel API Services...\n")

    # Test OpenCageData API
    print("=== Testing OpenCageData API ===")
    try:
        geocoder = OpenCageDataAPI()
        location = "Eiffel Tower, Paris"
        print(f"Geocoding: {location}")
        result = geocoder.geocode(location)
        print(result)
    except Exception as e:
        print(f"Error with OpenCageData API: {e}")
    print()

    # Test FreeCurrencyAPI (No API key required)
    print("=== Testing FreeCurrencyAPI (No API key required) ===")
    try:
        currency_api = FreeCurrencyAPI()

        # Get available currencies
        print("Getting available currencies:")
        currencies = currency_api.get_available_currencies()
        if currencies["status"] == "success":
            print(f"Found {len(currencies['currencies'])} currencies")
            # Print first 5 currencies as example
            print("Sample currencies:", list(currencies["currencies"].items())[:5])
        else:
            print(f"Error: {currencies.get('error')}")

        # Get latest rates with USD as base
        print("\nGetting latest exchange rates (base: USD)")
        rates = currency_api.get_latest_rates("USD")
        if rates["status"] == "success":
            print(f"Base currency: {rates['base']}")
            print(f"Date: {rates['date']}")
            # Print first 5 rates as example
            sample_rates = {k: rates["rates"][k] for k in list(rates["rates"])[:5]}
            print("Sample rates:", sample_rates)
        else:
            print(f"Error: {rates.get('error')}")

        # Test currency conversion (USD to EUR)
        print("\nConverting 100 USD to EUR:")
        result = currency_api.convert_currency("USD", "EUR", 100)
        if result["status"] == "success":
            print(f"100 USD = {result['converted_amount']} EUR")
            print(f"Exchange rate: 1 USD = {result['rate']} EUR")
        else:
            print(f"Error: {result.get('error')}")

        # Test currency conversion (EUR to USD)
        print("\nConverting 100 EUR to USD:")
        result = currency_api.convert_currency("EUR", "USD", 100)
        if result["status"] == "success":
            print(f"100 EUR = {result['converted_amount']} USD")
            print(f"Exchange rate: 1 EUR = {result['rate']} USD")
        else:
            print(f"Error: {result.get('error')}")
    except Exception as e:
        print(f"Error with FreeCurrencyAPI: {e}")
    print()

    # Test ExchangeRatesAPI
    print("=== Testing ExchangeRatesAPI ===")
    try:
        exchange = ExchangeRatesAPI()
        print("Getting latest exchange rates (base: EUR)")
        rates = exchange.get_latest_rates()
        print(rates)

        # Test currency conversion
        print("\nConverting 100 USD to EUR:")
        result = exchange.convert_currency("USD", "EUR", 100)
        print(result)

        print("\nConverting 100 EUR to USD:")
        result = exchange.convert_currency("EUR", "USD", 100)
        print(result)
    except Exception as e:
        print(f"Error with ExchangeRatesAPI: {e}")
    print()

    # Test OpenWeatherMapAPI
    print("=== Testing OpenWeatherMapAPI ===")
    try:
        weather = OpenWeatherMapAPI()
        city = "London"
        print(f"Getting current weather for {city}")
        current_weather = weather.get_current_weather(city)
        print(current_weather)
    except Exception as e:
        print(f"Error with OpenWeatherMapAPI: {e}")
    print()

    # Test Flight APIs
    print("=== Testing Flight APIs ===")
    try:
        # Test AmadeusAPI (No API key required)
        print("\nTesting AmadeusAPI:")
        amadeus = AmadeusAPI()
        print("Getting flight data (limit: 2)")
        flights = amadeus.search_flights(origin="JFK", destination="LAX", departure_date="2025-05-01", return_date="2025-05-08", max_results=2)
        print(flights)

        # Get flights between airports
        flights = amadeus.search_flights(origin="JFK", destination="LAX", departure_date="2025-05-01", return_date="2025-05-08", max_results=10)

        # Search for specific flights
        flights = amadeus.search_flights(origin="JFK", destination="LAX", departure_date="2025-05-01", return_date="2025-05-08", max_results=10)
    except Exception as e:
        print(f"Error with Flight APIs: {e}")


if __name__ == "__main__":
    test_apis()
