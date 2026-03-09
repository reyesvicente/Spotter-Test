# Fuel Route API - Django Submission

This project is a high-performance Django REST API designed to calculate driving routes within the USA and determine optimal fuel stops based on fuel prices and vehicle constraints.

## Technical Highlights
- **Framework**: Built with Django 6.0 and Django REST Framework.
- **Efficient Routing**: Optimized to make exactly **one call** to the routing service (OSRM) per request.
- **Intelligent Fuel stops**: Implements a distance-aware algorithm that identifies the cheapest fuel stations within a 20-mile corridor of the route every 400 miles.
- **Performance Caching**: Includes a local geocoding cache to bypass external API rate limits and ensure sub-second response times for common routes.

## Prerequisites
- Python 3.12+
- `pip`

## Quick Start
1. **Activate Environment**:
   ```bash
   source env/bin/activate
   ```
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run Migrations & Load Data**:
   ```bash
   python manage.py migrate
   python manage.py load_fuel_data
   ```
4. **Start Server**:
   ```bash
   python manage.py runserver
   ```

## API Usage
**Endpoint**: `POST /api/route/`

**Request**:
```json
{
  "start": "New York, NY",
  "end": "Los Angeles, CA"
}
```

**Response**:
The response includes the total distance, fuel efficiency, gallons used, a list of optimal fuel stops (with station name, city, price, and cost), and the total fuel cost for the trip.

## Solution Architecture
- `routes/services/routing_service.py`: Handles external OSRM and Nominatim integrations with a caching layer.
- `routes/services/fuel_optimizer.py`: Contains the core logic for route segmentation and cost-minimization.
- `routes/management/commands/load_fuel_data.py`: Efficiently loads the 8,000+ station dataset into the database.
