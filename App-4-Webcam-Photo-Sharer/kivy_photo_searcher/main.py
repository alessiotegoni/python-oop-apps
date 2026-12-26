import random
from pathlib import Path
from urllib.parse import urlparse

import requests
import wikipedia
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import Screen, ScreenManager

Builder.load_file("frontend.kv")

# Wikimedia limita le richieste per User-Agent: ne serve uno proprio, con nome app e contatto
USER_AGENT = "KivyPhotoSearcher/0.1 (https://github.com/alessiotegoni)"
wikipedia.set_user_agent(USER_AGENT)

DISPLAYABLE_IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png")


class FirstScreen(Screen):
    def _get_image_link(self):
        query: str = self.ids.search_input.text.strip()
        if not query:
            return None

        try:
            return find_first_displayable_image(
                wikipedia.page(query, auto_suggest=False).images
            )
        except wikipedia.exceptions.PageError as e:
            print(e)
            return None
        except wikipedia.exceptions.DisambiguationError as e:
            _, *other_results = str(e).split(query + " ")
            if not other_results:
                print(e)
                return None

            self.ids.search_input.text = f"{query} {random.choice(other_results)}"
            print("Random chosen result", self.ids.search_input.text)
            return self.search_image()

    def _download_image(self):
        if (image_link := self._get_image_link()) is None:
            return None

        response = requests.get(image_link, headers={"User-Agent": USER_AGENT})
        response.raise_for_status()

        file_extension = Path(urlparse(image_link).path).suffix.lower()
        file_path = (
            Path(__file__).parent.parent / "images" / f"searched_image{file_extension}"
        )
        file_path.write_bytes(response.content)

        return file_path

    def display_image(self):
        if (file_path := self._download_image()) is None:
            return

        # Il file viene sovrascritto a ogni ricerca: reload() scarta la versione in cache di Kivy
        self.ids.found_img.source = str(file_path)
        self.ids.found_img.reload()


class RootWidget(ScreenManager):
    pass


class MainApp(App):
    def build(self):
        return RootWidget()


def find_first_displayable_image(image_urls) -> str | None:
    """Restituisce il primo URL in un formato che Image di Kivy sa mostrare, o None se non ce ne sono.

    Le pagine Wikipedia includono spesso loghi e icone in SVG, che Kivy non visualizza.
    L'estensione si legge dal path perché gli URL di Wikimedia hanno una query string in coda.
    """
    return next(
        (
            url
            for url in image_urls
            if urlparse(url).path.lower().endswith(DISPLAYABLE_IMAGE_EXTENSIONS)
        ),
        None,
    )


if __name__ == "__main__":
    MainApp().run()
