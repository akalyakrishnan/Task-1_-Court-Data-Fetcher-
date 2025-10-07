from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
import time, os, traceback

def fetch_case_details_selenium(state, district, case_type, case_number, year, captcha_input):
    """
    Uses EdgeDriver to submit ECourts form and scrape case details.
    Returns (parsed_data_dict, error_message)
    """
    driver = None
    try:
        # ✅ Setup Edge in headless mode
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--no-sandbox")
        options.add_argument("--ignore-certificate-errors")

        # ✅ Validate EdgeDriver path
        driver_path = "edgedriver_win64/msedgedriver.exe"
        if not os.path.exists(driver_path):
            return None, "EdgeDriver not found at expected path."

        service = Service(driver_path)
        driver = webdriver.Edge(service=service, options=options)
        driver.set_page_load_timeout(60)

        # ✅ Load ECourts portal
        url = "https://services.ecourts.gov.in/ecourtindia_v6/"
        print("🔗 Loading ECourts URL:", url)
        try:
            driver.get(url)
            print("✅ Page title after load:", driver.title)
        except Exception as e:
            driver.quit()
            return None, f"Failed to load ECourts portal: {str(e)}"

        wait = WebDriverWait(driver, 20)

        # 🔄 Scroll to bottom to trigger form rendering
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)

        # 📸 Capture screenshot before form fill
        os.makedirs("static", exist_ok=True)
        driver.save_screenshot("static/captcha_debug.png")
        print("📸 Screenshot saved: static/captcha_debug.png")

        # ⚠️ Skipping ECourts CAPTCHA wait — using custom verification
        print("🔍 Skipping ECourts CAPTCHA — using custom verification.")

        # ✅ Fill form fields
        try:
            Select(driver.find_element(By.ID, "state")).select_by_visible_text(state)
            time.sleep(1)
            Select(driver.find_element(By.ID, "district")).select_by_visible_text(district)
            time.sleep(1)
            Select(driver.find_element(By.ID, "caseType")).select_by_visible_text(case_type)
            driver.find_element(By.ID, "caseNumber").send_keys(case_number)
            driver.find_element(By.ID, "caseYear").send_keys(year)
            driver.find_element(By.ID, "captchaInput").send_keys(captcha_input)
        except Exception as e:
            driver.quit()
            return None, f"Form filling failed: {str(e)}"

        # ✅ Submit form
        try:
            driver.find_element(By.ID, "submitButton").click()
        except Exception as e:
            driver.quit()
            return None, f"Form submission failed: {str(e)}"

        # ✅ Wait for results
        try:
            wait.until(EC.presence_of_element_located((By.ID, "partyNames")))
        except Exception as e:
            driver.save_screenshot("static/error_screenshot.png")
            driver.quit()
            return None, f"Timed out waiting for case results: {str(e)}"

        # ✅ Capture final screenshot
        driver.save_screenshot("static/screenshot.png")

        # ✅ Check for failure messages
        page_text = driver.page_source.lower()
        if "invalid captcha" in page_text:
            driver.quit()
            return None, "Invalid CAPTCHA entered."
        elif "no case found" in page_text:
            driver.quit()
            return None, "No case found for the given details."

        # ✅ Scrape data
        try:
            parties = driver.find_element(By.ID, "partyNames").text
            filing_date = driver.find_element(By.ID, "filingDate").text
            next_hearing = driver.find_element(By.ID, "nextHearingDate").text
            case_status = driver.find_element(By.ID, "caseStatus").text
        except Exception as e:
            driver.quit()
            return None, f"Failed to extract case details: {str(e)}"

        driver.quit()
        return {
            "parties": parties,
            "filing_date": filing_date,
            "next_hearing": next_hearing,
            "case_status": case_status
        }, None

    except Exception as e:
        print("❌ Scraper error:", e)
        print(traceback.format_exc())
        if driver:
            try:
                driver.quit()
            except:
                pass
        return None, f"Something went wrong during scraping: {str(e)}"
