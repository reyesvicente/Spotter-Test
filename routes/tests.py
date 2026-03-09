from django.test import TestCase
from rest_framework.test import APIClient
from unittest.mock import patch
from routes.models import FuelStation

class RouteOptimizationTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        # Create a station in Columbus, OH (roughly halfway between NY-LA for test logic)
        FuelStation.objects.create(
            truck_stop_id=1,
            name="Test Stop",
            address="123 Test St",
            city="Columbus",
            state="OH",
            latitude=39.9612,
            longitude=-82.9988,
            price=3.00
        )

    @patch('routes.services.routing_service.RoutingService.get_coordinates')
    @patch('routes.services.routing_service.RoutingService.get_route')
    @patch('routes.services.routing_service.RoutingService.get_city_state')
    def test_geocoding_and_routing_flow(self, mock_city_state, mock_route, mock_coords):
        # Mocking NY and LA coordinates
        mock_coords.side_effect = [(40.7128, -74.0060), (34.0522, -118.2437)]
        
        # Mocking route data
        mock_route.return_value = {
            'distance_miles': 2800.0,
            'polyline': 'encoded_polyline_data',
            'waypoints': [
                (40.7128, -74.0060), # NY
                (39.9612, -82.9988), # Columbus (at ~500 miles)
                (34.0522, -118.2437) # LA
            ]
        }
        
        # Mocking reverse geocoding for Columbus
        mock_city_state.return_value = ("Columbus", "OH")

        response = self.client.post('/api/route/', {
            "start": "New York, NY",
            "end": "Los Angeles, CA"
        }, format='json')
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('distance_miles', response.data)
        self.assertEqual(response.data['distance_miles'], 2800.0)
        self.assertTrue(len(response.data['fuel_stops']) >= 1)
        self.assertEqual(response.data['fuel_stops'][0]['city'], "Columbus")
        self.assertEqual(response.data['total_fuel_cost'], sum(stop['cost'] for stop in response.data['fuel_stops']))
