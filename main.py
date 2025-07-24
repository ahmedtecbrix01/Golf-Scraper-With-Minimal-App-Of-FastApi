from fastapi import FastAPI
from scraper.m_scored import M_Scorecard
from pydantic import BaseModel

app = FastAPI()

# Input model
class ScrapeRequest(BaseModel):
    city: str
    country : str
    pages : int

@app.post('/api/scrape')
def scraper_api(request:ScrapeRequest):
    try:
        runer = M_Scorecard(request.city,request.country,request.pages)
        runer.login()
        return {"status": "success", "message": "Scraper completed"}
    except Exception as e:
        return {"status": "error", "message": str(e)} 


