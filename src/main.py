import json

from kivy.app import App
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, NoTransition

from views import GalleryView, FolderView, SettingsView, ImageView

from sync import SyncManager


class AutoImageSyncApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.sm = None
        self.dark_mode = None


    def build(self):
        with open("backend/settings.json", "r") as file:
            settings = json.load(file)
        self.dark_mode = settings["dark_mode"]
        if self.dark_mode:
            Window.clearcolor = (0.176, 0.188, 0.196, 1)
        else:
            Window.clearcolor = (1, 1, 1, 1)

        self.sm = ScreenManager(transition=NoTransition())
        # Each of the screens needs to be added below
        self.sm.add_widget(GalleryView(name="gallery view"))
        self.sm.add_widget(FolderView(name="folder view"))
        self.sm.add_widget(SettingsView(name="settings view"))
        self.sm.add_widget(ImageView(name="image view"))
        return self.sm
        # The app will start on the GalleryView screen and then from there
        # other screens can be accessed

    def on_start(self):
        sync_manager = SyncManager()
        sync_manager.start_sync()
        # To start sync


if __name__ == "__main__":
    AutoImageSyncApp().run()
