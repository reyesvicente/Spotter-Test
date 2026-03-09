from rest_framework import serializers

class RouteRequestSerializer(serializers.Serializer):
    start = serializers.CharField(max_length=255)
    end = serializers.CharField(max_length=255)

class FuelStopSerializer(serializers.Serializer):
    station_name = serializers.CharField()
    city = serializers.CharField()
    state = serializers.CharField()
    latitude = serializers.FloatField()
    longitude = serializers.FloatField()
    price_per_gallon = serializers.FloatField()
    gallons_purchased = serializers.FloatField()
    cost = serializers.FloatField()

class RouteResponseSerializer(serializers.Serializer):
    distance_miles = serializers.FloatField()
    fuel_efficiency_mpg = serializers.IntegerField()
    total_gallons_used = serializers.FloatField()
    fuel_stops = FuelStopSerializer(many=True)
    total_fuel_cost = serializers.FloatField()
    route_polyline = serializers.CharField()
    map_url = serializers.URLField()
