import webbrowser
from datetime import datetime

from kivy.app import App
from kivy.core.clipboard import Clipboard
from kivy.uix.camera import Camera
from kivy.uix.screenmanager import Screen

from file_sharer import FileSharer


class CameraScreen(Screen):
    def toggle_webcam(self):
        camera: Camera = self.ids.camera

        camera.play = not camera.play
        if not camera.play:
            camera.texture = None

    def capture_webcam_img(self):
        camera: Camera = self.ids.camera

        self.captured_img_path = (
            f"files/{datetime.now().astimezone().strftime('%d%m%y-%H%M')}.png"
        )
        camera.export_to_png(self.captured_img_path)

        self.manager.current = "image_screen"


class ImageScreen(Screen):
    def on_enter(self, *args):
        self.captured_img_path = (
            App.get_running_app().root.ids.camera_screen.captured_img_path
        )
        self.ids.img.source = self.captured_img_path

        return super().on_enter(*args)

    def go_back(self):
        self.manager.current = "camera_screen"
        self.ids.img.source = ""
        self.ids.shareable_link.text = ""

    def create_shareable_link(self):
        link = FileSharer(self.captured_img_path).upload()
        self.ids.shareable_link.text = link

    def copy_shareable_link(self):
        Clipboard.copy(self.ids.shareable_link.text)

    def open_shareable_link(self):
        webbrowser.open(self.ids.shareable_link.text)
