"""
Scrapers package for ScrapeThisSite RPA.
"""
from .base import BaseScraper
from .countries import CountriesScraper
from .hockey import HockeyScraper
from .oscar import OscarScraper

__all__ = [
    "BaseScraper",
    "CountriesScraper", 
    "HockeyScraper",
    "OscarScraper"
]
