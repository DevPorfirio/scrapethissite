"""
Hockey Teams scraper - handles pagination to extract all NHL team data.
"""
from .base import BaseScraper


class HockeyScraper(BaseScraper):
    """Scraper for Hockey Teams page with pagination support."""
    
    BASE_URL = "https://www.scrapethissite.com/pages/forms/"
    
    def scrape(self) -> dict:
        """Extract all hockey team data across all pages."""
        all_teams = []
        page_num = 1
        
        while True:
            url = f"{self.BASE_URL}?page_num={page_num}"
            self.navigate(url)
            
            # Get all team rows
            team_rows = self.page.query_selector_all(".team")
            
            if not team_rows:
                break  # No more teams, stop pagination
            
            # Highlight all rows on this page (batch operation - fast)
            self.highlight_elements(team_rows)
            
            for row in team_rows:
                team = {}
                
                # Highlight current row being processed
                self.highlight_element(row, active=True)
                
                # Team name
                name_el = row.query_selector(".name")
                if name_el:
                    team["name"] = name_el.inner_text().strip()
                
                # Year
                year_el = row.query_selector(".year")
                if year_el:
                    try:
                        team["year"] = int(year_el.inner_text().strip())
                    except ValueError:
                        team["year"] = year_el.inner_text().strip()
                
                # Wins
                wins_el = row.query_selector(".wins")
                if wins_el:
                    try:
                        team["wins"] = int(wins_el.inner_text().strip())
                    except ValueError:
                        team["wins"] = 0
                
                # Losses
                losses_el = row.query_selector(".losses")
                if losses_el:
                    try:
                        team["losses"] = int(losses_el.inner_text().strip())
                    except ValueError:
                        team["losses"] = 0
                
                # OT Losses
                ot_losses_el = row.query_selector(".ot-losses")
                if ot_losses_el:
                    ot_text = ot_losses_el.inner_text().strip()
                    try:
                        team["ot_losses"] = int(ot_text) if ot_text else 0
                    except ValueError:
                        team["ot_losses"] = 0
                
                # Win percentage
                pct_el = row.query_selector(".pct")
                if pct_el:
                    pct_text = pct_el.inner_text().strip()
                    try:
                        team["win_pct"] = float(pct_text)
                    except ValueError:
                        team["win_pct"] = 0.0
                
                # Goals For
                gf_el = row.query_selector(".gf")
                if gf_el:
                    try:
                        team["goals_for"] = int(gf_el.inner_text().strip())
                    except ValueError:
                        team["goals_for"] = 0
                
                # Goals Against
                ga_el = row.query_selector(".ga")
                if ga_el:
                    try:
                        team["goals_against"] = int(ga_el.inner_text().strip())
                    except ValueError:
                        team["goals_against"] = 0
                
                # Goal Diff
                diff_el = row.query_selector(".diff")
                if diff_el:
                    diff_text = diff_el.inner_text().strip()
                    try:
                        team["goal_diff"] = int(diff_text)
                    except ValueError:
                        team["goal_diff"] = 0
                
                if team:
                    all_teams.append(team)
            
            # Clear highlights before next page
            self.clear_highlights()
            page_num += 1
            
            # Safety limit to prevent infinite loops
            if page_num > 30:
                break
        
        # Save the data
        filepath = self.save_data(all_teams, "hockey_teams.json")
        
        return {
            "scraper": "hockey",
            "total_items": len(all_teams),
            "total_pages": page_num - 1,
            "output_file": filepath,
            "data": all_teams
        }
