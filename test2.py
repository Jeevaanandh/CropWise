import requests
import xml.etree.ElementTree as ET

url = "https://soilhealth.dac.gov.in/jW8X3zM5Y7pQvLr4K2Tn6HqPbD0tZmN9R6JfO1wCiG8xV5eTk2CdMoF9YsQr0Z7LmN1YxU4pTb2K5LvHqX7F3aCmGzR4Pw0D8UtYnJ9oZ2SvNlQ7Tz1PjR5LcX0Qf8HkV9OrG4V7YxU3pJk6TnMm5CdX8B9tRi1Lw2Qn7F4ZzJk8WvP1GrZ6Sx0JoH5C3oV7fNi2/shc/wms/wms"
params = {
    "service": "WMS",
    "request": "GetCapabilities",
    "version": "1.1.1"
}

resp = requests.get(url, params=params)
root = ET.fromstring(resp.content)

# Print all available layers
for layer in root.findall(".//Layer"):
    name = layer.find("Name")
    title = layer.find("Title")
    if name is not None and title is not None:
        print(f"{name.text} → {title.text}")
