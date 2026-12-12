from fastapi import FastAPI, HTTPException
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

app = FastAPI()

def search_entry(country: str, name: str) -> bool:
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    driver = webdriver.Chrome(options=options)

    try:
        driver.get("https://neu.insolvenzbekanntmachungen.de/ap/suche.jsf")

        # Warten, bis das Dropdown geladen ist
        wait = WebDriverWait(driver, 10)
        country_dropdown = wait.until(
            EC.presence_of_element_located((By.ID, "frm_suche:lsom_bundesland:codelist:scl_bundesland:mysom"))
        )
        
        Select(country_dropdown).select_by_visible_text(country)

        name_input = driver.find_element(By.ID, "frm_suche:litx_firmaNachName:text")
        name_input.clear()
        name_input.send_keys(name)

        search_button = driver.find_element(By.ID, "frm_suche:cbt_suchen")
        driver.execute_script("arguments[0].click();", search_button)

        # Kurz warten, bis die JSF-Antwort (Ergebnistabelle oder "Keine Ergebnisse") geladen ist
        time.sleep(2)

        exists_entry = len(driver.find_elements(By.XPATH, "//*[text()='Register']")) > 0
        return exists_entry

    finally:
        # Browser nach der Anfrage sauber schließen
        driver.quit()


@app.get("/api/")
def list_items(country: str | None = None, name: str | None = None):
    if not country or not name:
        raise HTTPException(status_code=400, detail="Bitte 'country' und 'name' angeben.")

    try:
        result = search_entry(country, name)
        return {
            "country": country,
            "name": name,
            "exists": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fehler bei der Abfrage: {str(e)}")
