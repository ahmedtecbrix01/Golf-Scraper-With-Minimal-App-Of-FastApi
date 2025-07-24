from selenium import webdriver
from selenium.webdriver.chrome.options import Options

def Chrome_Driver():
    chrome_Options = Options()
    chrome_Options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_Options.add_argument("--no-sandbox")
    chrome_Options.add_argument("--disable-dev-shm-usage")
    chrome_Options.add_argument("--start-maximized")  
    # chrome_Options.add_argument("--headless")  
    return webdriver.Chrome(options=chrome_Options)