import os
from typing import Final

from filestack import Client

FILESTACK_API_KEY: Final = os.environ.get("FILESTACK_API_KEY")


class FileSharer:
    def __init__(self, path: str, api_key=FILESTACK_API_KEY) -> None:
        self.path = path
        self._api_key = api_key
        self._client = Client(api_key)

    def __post_init__(self):
        if self._api_key is None:
            raise OSError("FILESTACK_API_KEY non set")

    def upload(self) -> str:
        return self._client.upload(filepath=self.path).url
