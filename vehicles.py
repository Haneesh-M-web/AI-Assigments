# Vehicle data and helper functions for the AI mechanic app

VEHICLE_DATABASE = {
    "toyota": {
        "camry": {
            "engine": "2.5L 4-cylinder / 3.5L V6",
            "oil_type": "0W-20",
            "oil_capacity": "4.8 quarts (2.5L) / 6.4 quarts (3.5L)",
            "tire_pressure": "32 PSI front / 32 PSI rear",
            "coolant": "Toyota Super Long Life Coolant",
            "brake_fluid": "DOT 3",
            "spark_plug_gap": "0.044 inches",
            "transmission_fluid": "Toyota Type T-IV"
        },
        "corolla": {
            "engine": "1.8L 4-cylinder / 2.0L 4-cylinder",
            "oil_type": "0W-20",
            "oil_capacity": "4.4 quarts",
            "tire_pressure": "30 PSI front / 30 PSI rear",
            "coolant": "Toyota Super Long Life Coolant",
            "brake_fluid": "DOT 3",
            "spark_plug_gap": "0.044 inches",
            "transmission_fluid": "Toyota Type T-IV"
        }
    },
    "honda": {
        "civic": {
            "engine": "2.0L 4-cylinder / 1.5L Turbo 4-cylinder",
            "oil_type": "0W-20",
            "oil_capacity": "4.4 quarts",
            "tire_pressure": "32 PSI front / 30 PSI rear",
            "coolant": "Honda Long Life Coolant",
            "brake_fluid": "DOT 3",
            "spark_plug_gap": "0.044 inches",
            "transmission_fluid": "Honda ATF-Z1 / DW-1"
        },
        "accord": {
            "engine": "1.5L Turbo 4-cylinder / 2.0L Turbo 4-cylinder",
            "oil_type": "0W-20",
            "oil_capacity": "4.7 quarts",
            "tire_pressure": "33 PSI front / 33 PSI rear",
            "coolant": "Honda Long Life Coolant",
            "brake_fluid": "DOT 3",
            "spark_plug_gap": "0.044 inches",
            "transmission_fluid": "Honda ATF-Z1 / DW-1"
        }
    }
}


def get_vehicle_brands():
    return [brand.title() for brand in sorted(VEHICLE_DATABASE.keys())]


def get_vehicle_models(brand_name):
    if not brand_name:
        return []
    brand_key = brand_name.lower()
    brand_data = VEHICLE_DATABASE.get(brand_key)
    if not brand_data:
        return []
    return [model.title() for model in sorted(brand_data.keys())]


def get_vehicle_specs(brand_name, model_name):
    if not brand_name or not model_name:
        return None
    brand_key = brand_name.lower()
    model_key = model_name.lower()
    brand_data = VEHICLE_DATABASE.get(brand_key)
    if not brand_data:
        return None
    return brand_data.get(model_key)


def get_maintenance_schedule(brand_name, model_name, mileage):
    specs = get_vehicle_specs(brand_name, model_name)
    if not specs:
        return {
            "message": "Vehicle data not available for this brand/model.",
            "items": []
        }
    schedule = [
        {"miles": 3000, "service": "Oil change, check tires, fluid level inspection"},
        {"miles": 15000, "service": "Replace air filter, inspect brakes, rotate tires"},
        {"miles": 30000, "service": "Replace spark plugs, inspect belts and hoses, coolant inspection"}
    ]
    due_items = [item for item in schedule if mileage <= item["miles"]]
    if not due_items:
        due_items = schedule[-1:]
    return {
        "vehicle": f"{brand_name.title()} {model_name.title()}",
        "mileage": mileage,
        "due_services": due_items
    }
