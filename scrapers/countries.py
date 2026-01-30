"""
Countries scraper - extracts data from the simple countries page.
"""
from .base import BaseScraper


class CountriesScraper(BaseScraper):
    """Scraper for the Countries of the World page (simple HTML)."""
    
    BASE_URL = "https://www.scrapethissite.com/pages/simple/"
    
    def scrape(self) -> dict:
        """Extract all country information from the page."""
        self.navigate(self.BASE_URL)
        
        countries = []
        
        # Get all country elements
        country_elements = self.page.query_selector_all(".country")
        
        # Highlight all elements first (batch operation - fast)
        self.highlight_elements(country_elements)
        
        for element in country_elements:
            country = {}
            
            # Highlight current element being processed
            self.highlight_element(element, active=True)
            
            # Extract country name
            name_el = element.query_selector(".country-name")
            if name_el:
                country["name"] = name_el.inner_text().strip()
            
            # Extract capital
            capital_el = element.query_selector(".country-capital")
            if capital_el:
                country["capital"] = capital_el.inner_text().strip()
            
            # Extract population
            population_el = element.query_selector(".country-population")
            if population_el:
                pop_text = population_el.inner_text().strip()
                try:
                    country["population"] = int(pop_text.replace(",", ""))
                except ValueError:
                    country["population"] = pop_text
            
            # Extract area
            area_el = element.query_selector(".country-area")
            if area_el:
                area_text = area_el.inner_text().strip()
                try:
                    country["area_km2"] = float(area_text.replace(",", ""))
                except ValueError:
                    country["area_km2"] = area_text
            
            if country:
                countries.append(country)
        
        # Save the data
        filepath = self.save_data(countries, "countries.json")
        
        return {
            "scraper": "countries",
            "total_items": len(countries),
            "output_file": filepath,
            "data": countries
        }
