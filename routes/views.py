from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import RouteRequestSerializer, RouteResponseSerializer
from .services.routing_service import RoutingService
from .services.fuel_optimizer import FuelOptimizer

class RouteOptimizationView(APIView):
    def post(self, request):
        serializer = RouteRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        start_loc = serializer.validated_data['start']
        end_loc = serializer.validated_data['end']

        # 1. Geocode
        start_coords = RoutingService.get_coordinates(start_loc)
        end_coords = RoutingService.get_coordinates(end_loc)
        
        if not start_coords or not end_coords:
            return Response({"error": "Could not geocode locations. Please ensure the city names are correct and try again."}, status=status.HTTP_400_BAD_REQUEST)

        # 2. Get Route
        route_data = RoutingService.get_route(start_coords[0], start_coords[1], end_coords[0], end_coords[1])
        if not route_data:
            return Response({"error": "Could not calculate a driving route between these locations."}, status=status.HTTP_400_BAD_REQUEST)

        # 3. Optimize Fuel Stops
        fuel_stops, total_cost = FuelOptimizer.optimize(
            route_data['waypoints'], 
            route_data['distance_miles']
        )

        # 4. Prepare Response
        # Create a Google Maps URL for easy visualization of stops
        stops_str = "|".join([f"{s['latitude']},{s['longitude']}" for s in fuel_stops])
        map_url = f"https://www.google.com/maps/dir/?api=1&origin={start_coords[0]},{start_coords[1]}&destination={end_coords[0]},{end_coords[1]}&waypoints={stops_str}"

        response_data = {
            "distance_miles": round(route_data['distance_miles'], 2),
            "fuel_efficiency_mpg": FuelOptimizer.FUEL_EFFICIENCY_MPG,
            "total_gallons_used": round(route_data['distance_miles'] / FuelOptimizer.FUEL_EFFICIENCY_MPG, 2),
            "fuel_stops": fuel_stops,
            "total_fuel_cost": round(total_cost, 2),
            "route_polyline": route_data['polyline'],
            "map_url": map_url
        }

        return Response(response_data)
