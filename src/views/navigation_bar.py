from kivy.app import App
from kivy.graphics import Color, Rectangle
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image


class NavigationBar(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.size_hint_max_y = 150

        with self.canvas.before:
            Color(0.125, 0.125, 0.125, 1)
            # This is the colour #202020 which is the one I used in my
            # proposed screen designs
            self.rect = Rectangle(size=self.size, pos=self.pos)

        self.bind(size=self.update_rect, pos=self.update_rect)
        # This is pretty much the same as the search bar

        self.add_widget(
            NavigationButton(source="resources/icons/galleryIcon.png"))
        self.add_widget(
            NavigationButton(source="resources/icons/folderIcon.png"))
        self.add_widget(
            NavigationButton(source="resources/icons/settingsIcon.png"))

    def update_rect(self, instance, value):
        self.rect.pos = self.pos
        self.rect.size = self.size


class NavigationButton(ButtonBehavior, Image):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.target = self.source.split("/")[-1].split("Icon")[0]
        # This takes the source image and extracts which view it should go to

    def on_press(self):
        self.color = (0.5, 0.5, 0.5, 1)

    def on_release(self):
        self.color = (1, 1, 1, 1)
        App.get_running_app().sm.current = self.target + " view"
