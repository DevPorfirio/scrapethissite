"""
Oscar Films scraper - handles AJAX/JavaScript dynamic content.
"""
from .base import BaseScraper


class OscarScraper(BaseScraper):
    """Scraper for Oscar Winning Films page with AJAX content."""
    
    BASE_URL = "https://www.scrapethissite.com/pages/ajax-javascript/"
    YEARS = ["2015", "2014", "2013", "2012", "2011", "2010"]
    
    def scrape(self) -> dict:
        """Extract all Oscar winning films by clicking each year tab."""
        self.navigate(self.BASE_URL)
        
        all_films = {}
        
        for year in self.YEARS:
            # Click on the year link
            year_link = self.page.query_selector(f"a.year-link[id='{year}']")
            
            if not year_link:
                # Try alternative selector
                year_link = self.page.query_selector(f"a.year-link:has-text('{year}')")
            
            if year_link:
                # Highlight year tab before clicking
                self.highlight_element(year_link, active=True)
                year_link.click()
                
                # Wait for AJAX content to load
                try:
                    self.page.wait_for_selector(".film", timeout=5000)
                except Exception:
                    continue
                
                films = []
                film_elements = self.page.query_selector_all(".film")
                
                # Highlight all films for this year (batch - fast)
                self.highlight_elements(film_elements)
                
                for film_el in film_elements:
                    film = {}
                    
                    # Highlight current film row
                    self.highlight_element(film_el, active=True)
                    
                    # Film title
                    title_el = film_el.query_selector(".film-title")
                    if title_el:
                        film["title"] = title_el.inner_text().strip()
                    
                    # Nominations
                    nominations_el = film_el.query_selector(".film-nominations")
                    if nominations_el:
                        try:
                            film["nominations"] = int(nominations_el.inner_text().strip())
                        except ValueError:
                            film["nominations"] = 0
                    
                    # Awards
                    awards_el = film_el.query_selector(".film-awards")
                    if awards_el:
                        try:
                            film["awards"] = int(awards_el.inner_text().strip())
                        except ValueError:
                            film["awards"] = 0
                    
                    # Best Picture winner
                    best_picture_el = film_el.query_selector(".film-best-picture")
                    if best_picture_el:
                        bp_text = best_picture_el.inner_text().strip().lower()
                        film["best_picture"] = bp_text == "true" or bp_text == "yes"
                    
                    if film:
                        films.append(film)
                
                all_films[year] = films
                
                # Clear highlights before next year
                self.clear_highlights()
        
        # Save the data
        filepath = self.save_data(all_films, "oscar_films.json")
        
        total_films = sum(len(films) for films in all_films.values())
        
        return {
            "scraper": "oscar",
            "total_items": total_films,
            "years_scraped": len(all_films),
            "output_file": filepath,
            "data": all_films
        }
