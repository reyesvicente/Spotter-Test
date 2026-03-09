import math
from geopy.distance import geodesic
from .routing_service import RoutingService
from ..models import FuelStation

class FuelOptimizer:
    VEHICLE_RANGE_MILES = 500
    FUEL_EFFICIENCY_MPG = 10
    
    STATE_MAPPING = {
        'Alabama': 'AL', 'Alaska': 'AK', 'Arizona': 'AZ', 'Arkansas': 'AR', 'California': 'CA',
        'Colorado': 'CO', 'Connecticut': 'CT', 'Delaware': 'DE', 'Florida': 'FL', 'Georgia': 'GA',
        'Hawaii': 'HI', 'Idaho': 'ID', 'Illinois': 'IL', 'Indiana': 'IN', 'Iowa': 'IA',
        'Kansas': 'KS', 'Kentucky': 'KY', 'Louisiana': 'LA', 'Maine': 'ME', 'Maryland': 'MD',
        'Massachusetts': 'MA', 'Michigan': 'MI', 'Minnesota': 'MN', 'Mississippi': 'MS',
        'Missouri': 'MO', 'Montana': 'MT', 'Nebraska': 'NE', 'Nevada': 'NV', 'New Hampshire': 'NH',
        'New Jersey': 'NJ', 'New Mexico': 'NM', 'New York': 'NY', 'North Carolina': 'NC',
        'North Dakota': 'ND', 'Ohio': 'OH', 'Oklahoma': 'OK', 'Oregon': 'OR', 'Pennsylvania': 'PA',
        'Rhode Island': 'RI', 'South Carolina': 'SC', 'South Dakota': 'SD', 'Tennessee': 'TN',
        'Texas': 'TX', 'Utah': 'UT', 'Vermont': 'VT', 'Virginia': 'VA', 'Washington': 'WA',
        'West Virginia': 'WV', 'Wisconsin': 'WI', 'Wyoming': 'WY'
    }

    @classmethod
    def optimize(cls, waypoints, total_distance_miles):
        stops = []
        current_distance = 0
        
        journey_points = [] # list of (distance_from_start, lat, lon)
        dist = 0
        for i in range(len(waypoints)):
            if i > 0:
                dist += geodesic(waypoints[i-1], waypoints[i]).miles
            journey_points.append((dist, waypoints[i][0], waypoints[i][1]))

        last_stop_distance = 0
        
        for i, (dist, lat, lon) in enumerate(journey_points):
            distance_since_last_stop = dist - last_stop_distance
            
            # If we've driven more than 400 miles
            if distance_since_last_stop > 400:
                # Find best station near this point by city/state
                city, state_full = RoutingService.get_city_state(lat, lon)
                state_code = cls.STATE_MAPPING.get(state_full, state_full)
                
                station = cls._find_cheapest_in_city(city, state_code)
                if not station and city:
                    # Try next few points if no station in this city
                    continue

                if station:
                    gallons_needed = distance_since_last_stop / cls.FUEL_EFFICIENCY_MPG
                    stops.append({
                        "station_name": station.name,
                        "city": station.city,
                        "state": station.state,
                        "latitude": station.latitude or lat, # Fallback to path lat if station lat is missing
                        "longitude": station.longitude or lon, # Fallback to path lon if station lon is missing
                        "price_per_gallon": station.price,
                        "gallons_purchased": round(gallons_needed, 2),
                        "cost": round(gallons_needed * station.price, 2)
                    })
                    last_stop_distance = dist
                
        total_fuel_cost = sum(stop['cost'] for stop in stops)
        return stops, total_fuel_cost

    @staticmethod
    def _find_cheapest_in_city(city, state_code):
        """Finds the cheapest fuel station in a given city/state."""
        if not city:
            return None
            
        stations = FuelStation.objects.filter(city__iexact=city)
        if state_code:
            stations = stations.filter(state__iexact=state_code)
            
        return stations.order_by('price').first()
