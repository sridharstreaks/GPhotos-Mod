"""Exercise the offline key page in a disposable mobile-sized browser."""
from pathlib import Path
import unittest

from playwright.sync_api import sync_playwright


class SetupPage(unittest.TestCase):
    def test_key_page(self):
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={'width': 390, 'height': 840})
            page.goto(Path('signing-setup.html').resolve().as_uri())
            page.context.set_offline(True)
            page.click('#generate')
            page.wait_for_selector('#copy', timeout=30000)
            self.assertTrue(page.evaluate('document.body.scrollWidth <= innerWidth'))
            self.assertTrue(page.evaluate('atob(secret).length > 1000'))
            page.click('#erase')
            self.assertTrue(page.evaluate('!secret'))
            browser.close()
