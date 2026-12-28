import requests
import re
import html
from datetime import datetime, timezone

from config import Config
from structures import Game

REQUEST_TIMEOUT = 20
CURRENCY_SYMBOLS = {"EUR": "€", "USD": "$", "GBP": "£"}

sections_api = "https://sections.gog.com/v1/pages/2f?countryCode={country_code}&locale={locale}&currencyCode={currency_code}"
giveaway_api = "https://sections.gog.com/v1/pages/2f/sections/{sectionId}?countryCode={country_code}&locale={locale}&currencyCode={currency_code}"

class GoodOldGames:
    """Class to get free games from Good old Games."""
    def __init__(self, country_code: str = "DE", locale: str = "en-US", currency_code: str = "EUR"):
        self.country_code = country_code
        self.locale = locale
        self.currency_code = currency_code
        self.session = requests.Session()

    def _get(self, url: str, params: dict | None = None) -> requests.Response:
        response = self.session.get(url, params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response

    def get_free_games(self) -> list[Game]:
        section_ids = self.get_section_ids()

        games = []
        for section_id in section_ids:
            raw_data = self.get_game(section_id)
            raw_game = raw_data["product"]

            games.append(
                Game(
                    name = raw_game["title"],
                    description = self.get_description(raw_game["id"]),
                    link = f"https://www.gog.com/{self._link_language()}/game/{raw_game['slug']}",
                    image = raw_game["coverHorizontal"],
                    expiration = self.get_expiration(raw_data["endDate"]),
                    normal_price = self.get_price(raw_game),
                    shop = "gog",
                )
            )
        return games

    def get_section_ids(self) -> list[str]:
        request_url = sections_api.format(
            country_code=self.country_code,
            locale=self.locale,
            currency_code=self.currency_code
        )

        response = self._get(request_url).json()
        sections = response["sections"]

        section_ids = []
        for section in sections:
            if section["sectionType"] == "GIVEAWAY_SECTION":
                section_ids.append(section["sectionId"])

        return section_ids

    def get_game(self, section_id: str) -> dict:
        request_url = giveaway_api.format(
            sectionId=section_id,
            country_code=self.country_code,
            locale=self.locale,
            currency_code=self.currency_code
        )
        response = self._get(request_url).json()

        return response["properties"]

    def get_description(self, game_id: str) -> str:
        response = self._get(
            f"https://api.gog.com/products/{game_id}",
            params={"expand": "description", "locale": self.locale},
        )

        description = response.json()["description"]["lead"]

        # Replace HTML tags with spaces and decode entities such as &amp;
        description = re.sub(r"<[^>]+>", " ", description)
        description = html.unescape(description)

        # Collapse newlines and repeated whitespace
        return re.sub(r"\s+", " ", description).strip()

    def _link_language(self) -> str:
        """Returns the language part of the locale, e.g. 'de' from 'de-DE'."""
        return self.locale.split("-")[0].lower() or "en"

    def get_price(self, raw_game) -> str:
        price = ((raw_game.get("price") or {}).get("baseMoney") or {}).get("amount")
        if price is None:
            return ""
        symbol = CURRENCY_SYMBOLS.get(self.currency_code, f" {self.currency_code}")
        return str(price).replace(",", ".") + symbol

    @staticmethod
    def get_expiration(raw_date: str) -> str:
        dt = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
        dt = dt.astimezone(timezone.utc)
        return dt.replace(microsecond=0).isoformat()

def scan() -> list[Game]:
    """Returns a list of Game objects."""
    location = Config.get_location()
    gog_object = GoodOldGames(
        country_code=location.country_code,
        locale=location.locale,
        currency_code=location.currency_code,
    )
    return gog_object.get_free_games()


if __name__ == "__main__":
    print(scan())
