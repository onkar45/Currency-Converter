from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

origins = [
    "http://127.0.0.1:5500",  
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],  
)
# Replace with your API key from ExchangeRate-API or another service
API_KEY = "d8f0021e7c244f4cc682dc90"
API_URL = "https://v6.exchangerate-api.com/v6/{}/latest/".format(API_KEY)

class CurrencyConversionRequest(BaseModel):
    amount: float
    from_currency: str
    to_currency: str

@app.post("/convert")
async def convert_currency(request: CurrencyConversionRequest):
    amount = request.amount
    from_currency = request.from_currency
    to_currency = request.to_currency
    
    # Fetch current exchange rates from the API
    try:
        response = requests.get(f"{API_URL}{from_currency}")
        data = response.json()
        
        if response.status_code != 200 or 'conversion_rates' not in data:
            raise HTTPException(status_code=500, detail="Error fetching conversion rates")

        # Fetch the conversion rate for the target currency
        conversion_rate = data["conversion_rates"].get(to_currency)

        if conversion_rate is None:
            raise HTTPException(status_code=400, detail="Target currency not supported")

        # Convert the amount
        converted_amount = amount * conversion_rate

        return {"converted_amount": converted_amount, "rate": conversion_rate}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Run the app with:
# uvicorn app:app --reload
