import os

# Con l'accelerazione hardware attiva, il backend Media Foundation di OpenCV si blocca
# all'apertura della webcam. OpenCV legge la variabile quando viene importato: Kivy lo
# importa solo alla creazione del widget Camera, quindi nessun import qui sopra deve caricare cv2.
os.environ.setdefault("OPENCV_VIDEOIO_MSMF_ENABLE_HW_TRANSFORMS", "0")

from dotenv import load_dotenv
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager

load_dotenv()
# Registra CameraScreen e ImageScreen nella Factory di Kivy, così main.kv li trova per nome
import screens  # noqa: F401


class RootWidget(ScreenManager):
    pass


class MainApp(App):
    def build(self):
        return RootWidget()


if __name__ == "__main__":
    MainApp().run()
