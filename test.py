import requests
import json

def determine_state_district_code(lat, lon):
    """
    Determine the state and district code based on coordinates
    This is a simplified approach - in a real application, you'd use a GIS database
    """
    # This is a simplified mapping - you would need a proper GIS lookup in production
    # Tamil Nadu districts roughly
    tamil_nadu_codes = {
        "madurai": "33_572",
        "chennai": "33_565",
        "coimbatore": "33_569",
        # Add more mappings as needed
    }
    
    # For Madurai coordinates, return the code we know works
    if 9.8 <= lat <= 10.0 and 77.8 <= lon <= 78.3:
        return "33_572"
    
    # Default to the code we know works for some areas
    return "33_572"

def get_soil_health_data(lat, lon, bbox_size=0.02):
    """
    Fetch soil health data for a given latitude and longitude
    """
    # Calculate bounding box coordinates
    min_lon = lon - bbox_size/2
    max_lon = lon + bbox_size/2
    min_lat = lat - bbox_size/2
    max_lat = lat + bbox_size/2
    
    # Determine the appropriate layer code
    layer_code = determine_state_district_code(lat, lon)
    layer_name = f"{layer_code}_shc_2024-25"
    
    # Construct the URL with parameters
    base_url = "https://soilhealth.dac.gov.in/jW8X3zM5Y7pQvLr4K2Tn6HqPbD0tZmN9R6JfO1wCiG8xV5eTk2CdMoF9YsQr0Z7LmN1YxU4pTb2K5LvHqX7F3aCmGzR4Pw0D8UtYnJ9oZ2SvNlQ7Tz1PjR5LcX0Qf8HkV9OrG4V7YxU3pJk6TnMm5CdX8B9tRi1Lw2Qn7F4ZzJk8WvP1GrZ6Sx0JoH5C3oV7fNi2/shc/wms/wms"
    
    params = {
        "service": "WMS",
        "version": "1.1.1",
        "request": "GetFeatureInfo",
        "format": "image/png",
        "transparent": "true",
        "layers": layer_name,
        "query_layers": layer_name,
        "exceptions": "application/vnd.ogc.se_inimage",
        "srs": "EPSG:4326",
        "width": "101",
        "X": "50",
        "Y": "50",
        "height": "101",
        "feature_count": "50",
        "info_format": "application/json",
        "bbox": f"{min_lon},{min_lat},{max_lon},{max_lat}",
        "HIDE_GEOMETRY": "true"
    }
    
    try:
        # Make the GET request
        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()
        
        return response.json()
        
    except requests.exceptions.RequestException as e:
        print(f"Error making request: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON response: {e}")
        if 'response' in locals():
            print(f"Response text: {response.text[:200]}...")  # Show first 200 chars
        return None

def get_capabilities():
    """
    Get WMS capabilities to understand available layers
    """
    capabilities_url = "https://soilhealth.dac.gov.in/jW8X3zM5Y7pQvLr4K2Tn6HqPbD0tZmN9R6JfO1wCiG8xV5eTk2CdMoF9YsQr0Z7LmN1YxU4pTb2K5LvHqX7F3aCmGzR4Pw0D8UtYnJ9oZ2SvNlQ7Tz1PjR5LcX0Qf8HkV9OrG4V7YxU3pJk6TnMm5CdX8B9tRi1Lw2Qn7F4ZzJk8WvP1GrZ6Sx0JoH5C3oV7fNi2/shc/wms/wms"
    
    params = {
        "service": "WMS",
        "version": "1.1.1",
        "request": "GetCapabilities"
    }
    
    try:
        response = requests.get(capabilities_url, params=params, timeout=10)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Error getting capabilities: {e}")
        return None

def main():
    # Get user input for coordinates
    try:
        lat = float(input("Enter latitude: "))
        lon = float(input("Enter longitude: "))
    except ValueError:
        print("Invalid input. Please enter numeric values for latitude and longitude.")
        return
    
    print(f"Fetching soil health data for coordinates: {lat}, {lon}...")
    
    # Try with different approaches
    data = get_soil_health_data(lat, lon)
    
    if data:
        if data.get('features'):
            print("\nSoil Health Data Retrieved Successfully:")
            print(json.dumps(data, indent=2))
            
            # Save to file
            filename = f"soil_health_data_{lat}_{lon}.json"
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"Data saved to {filename}")
        else:
            print("\nNo features found in the response. The API returned:")
            print(json.dumps(data, indent=2))
            
            # Suggest getting capabilities to understand available layers
            print("\nWould you like to check available layers? This might help identify the correct layer code.")
            choice = input("Download capabilities document? (y/n): ")
            if choice.lower() == 'y':
                capabilities = get_capabilities()
                if capabilities:
                    with open("wms_capabilities.xml", "w") as f:
                        f.write(capabilities)
                    print("Capabilities saved to wms_capabilities.xml")
                    print("Look for layer names in this file to find the correct code for your region.")
    else:
        print("Failed to retrieve any data from the API.")

if __name__ == "__main__":
    main()