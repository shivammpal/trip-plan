# File: app/services/flight_service.py

from amadeus import Client, ResponseError
from fastapi import HTTPException
from pydantic import BaseModel
from typing import List, Optional

from app.core.config import settings

# --- Pydantic Models for our Clean Flight Data ---
class FlightSegment(BaseModel):
    departure_airport: str
    arrival_airport: str
    departure_time: str
    arrival_time: str
    carrier: str

class FlightOffer(BaseModel):
    id: str
    price: float
    currency: str
    segments: List[FlightSegment]

# --- Initialize the Amadeus Client ---
# The Amadeus SDK is synchronous, but FastAPI runs it in a thread pool
# so it doesn't block the main application.
amadeus_client = Client(
    client_id=settings.AMADEUS_API_KEY,
    client_secret=settings.AMADEUS_API_SECRET
)

# --- Service Functions ---
async def get_iata_code(city_name: str) -> str:
    """Converts a city name (e.g., 'London') to its IATA airport code (e.g., 'LON')."""
    try:
        response = amadeus_client.reference_data.locations.get(
            keyword=city_name,
            subType='CITY,AIRPORT'
        )
        # Return the IATA code of the first result
        return response.data[0]['iataCode']
    except ResponseError as error:
        print(f"Amadeus IATA lookup error: {error}")
        raise HTTPException(status_code=400, detail=f"Could not find IATA code for city: {city_name}")
    except (IndexError, KeyError):
         raise HTTPException(status_code=404, detail=f"No IATA code found for city: {city_name}")


async def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    max_price: Optional[int] = None
) -> List[FlightOffer]:
    """Searches for flights using the Amadeus API and returns a simplified list."""
    
    # Get IATA codes for the origin and destination cities
    origin_code = await get_iata_code(origin)
    destination_code = await get_iata_code(destination)

    try:
        # Make the API call to Amadeus Flight Offers Search
        response = amadeus_client.shopping.flight_offers_search.get(
            originLocationCode=origin_code,
            destinationLocationCode=destination_code,
            departureDate=departure_date,
            adults=1,
            maxPrice=max_price,
            currencyCode='USD',
            max=10 # Limit number of offers
        )

        simplified_offers = []
        for offer in response.data:
            # Extract segments for the first itinerary (simplest journey)
            itinerary = offer['itineraries'][0]
            segments_data = []
            for segment in itinerary['segments']:
                segments_data.append(FlightSegment(
                    departure_airport=segment['departure']['iataCode'],
                    arrival_airport=segment['arrival']['iataCode'],
                    departure_time=segment['departure']['at'],
                    arrival_time=segment['arrival']['at'],
                    carrier=segment['carrierCode'] # Typically a 2-letter airline code
                ))
            
            simplified_offers.append(FlightOffer(
                id=offer['id'],
                price=float(offer['price']['total']),
                currency=offer['price']['currency'],
                segments=segments_data
            ))
            
        return simplified_offers

    except ResponseError as error:
        print(f"Amadeus flight search error: {error}")
        raise HTTPException(status_code=500, detail="Error searching for flights.")