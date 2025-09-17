import requests
def getPrices(state="Karnataka",crops=["Rice,Wheat"]):
  resp = requests.get(
      f"https://api.data.gov.in//resource/9ef84268-d588-465a-a308-a864a43d0070",
      params={
          "api-key": "579b464db66ec23bdd0000010b8ba74f38ac47ef5113188fd65e3696",
          "format": "json",
          "filters[state.keyword]" : state,
          "filters[commodity]" : crops,
          "limit": 3,
      }
  )
  data = resp.json()
  arr=[]
  

  arr= [[i['commodity'], i['min_price'], i['max_price']] for i in data.get("records", []) ]

  return arr

print(getPrices())