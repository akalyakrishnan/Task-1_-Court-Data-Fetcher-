from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
import os

driver_path = "edgedriver_win64/msedgedriver.exe"
options = Options()
options.add_argument("--headless")  # Optional: run without opening browser
service = Service(driver_path)

try:
    driver = webdriver.Edge(service=service, options=options)
    driver.get("https://www.bing.com")
    print("✅ EdgeDriver is working. Page title:", driver.title)
    driver.quit()
except Exception as e:
    print("❌ EdgeDriver failed:", e)
