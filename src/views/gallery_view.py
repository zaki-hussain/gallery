import json
import sqlite3

from kivy.app import App
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView

from backend import UpdateDatabase
from .navigation_bar import NavigationBar
from .search_view import SearchView


class GalleryView(Screen):
    def __init__(self, **kwargs):
        super(GalleryView, self).__init__(**kwargs)
        self.layout = BoxLayout(orientation="vertical")
        # BoxLayout because the search bar, gallery grid, and navigation bar
        # will all be stacked vertically
        UpdateDatabase()
        search_bar = SearchBar()
        search_bar.search_view.bind(on_dismiss=self.update_grid)
        self.layout.add_widget(search_bar)
        self.gallery_grid = GalleryGrid(None)
        self.layout.add_widget(self.gallery_grid)
        self.layout.add_widget(NavigationBar())
        # All three of the components of this screen are added here and are
        # classes written below apart from NavigationBar which is imported
        # from navigation_bar.py

        self.add_widget(self.layout)

    def on_pre_enter(self, *args):
        # This is to update the gallery view when it's being returned to
        # because there may have been changes
        UpdateDatabase()
        self.layout.remove_widget(self.gallery_grid)
        self.gallery_grid = GalleryGrid(None)
        self.layout.add_widget(self.gallery_grid, index=1)
        # index=1 to put it in the middle

    def update_grid(self, search_view, *args):
        self.layout.remove_widget(self.gallery_grid)
        # Removes all current thumbnails from the gallery_grid

        search_term = ("SELECT image_name_and_path, thumbnail_path FROM "
                       "Images WHERE deleted=False")
        parameters = []
        # Initialises to be appended to by each filter

        if search_view.date.value is not None:
            # Adds date to the query
            search_term += " AND date_and_time_taken LIKE ?"
            # LIKE used in case time isn't provided
            parameters.append(search_view.date.value + "%")

        if search_view.longitude.value is not None:
            # Adds longitude to the query
            search_term += " AND CAST(longitude AS TEXT) LIKE ?"
            parameters.append(str(search_view.longitude.value) + "%")

        if search_view.latitude.value is not None:
            # Adds latitude to the query
            search_term += " AND CAST(latitude AS TEXT) LIKE ?"
            parameters.append(str(search_view.latitude.value) + "%")

        if search_view.device.value is not None:
            # Adds device to the query
            search_term += " AND device_taken_on=?"
            parameters.append(search_view.device.value)

        if search_view.tags.value is not None:
            tags = json.loads(search_view.tags.value)
            # To make it iterable for the for loop
            for tag in tags:
                # Need to check each tag one by one with the database
                search_term += " AND tags LIKE ?"
                parameters.append("%" + tag + "%")
                # Adds tags to the query

        con = sqlite3.connect("backend/database.db")
        cur = con.cursor()
        cur.execute(
            search_term + " ORDER BY date_and_time_taken DESC LIMIT 100",
            parameters)
        thumbnails = cur.fetchall()
        con.close()
        # Fetches the thumbnails based on the search criteria

        self.gallery_grid = GalleryGrid(thumbnails)
        # Replaces gallery grid with thumbnails matching search
        self.layout.add_widget(self.gallery_grid, index=1)


class SearchBar(ButtonBehavior, BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.size_hint_max_y = 150
        # Makes the maximum number of pixels it can take up vertically 150

        with self.canvas.before:
            self.colorVariable = Color(0.125, 0.125, 0.125, 1)
            # This is the hex colour #202020 which is the one I used in my
            # proposed screen designs
            self.rect = Rectangle(size=self.size, pos=self.pos)
        # Colour of search bar set

        self.bind(size=self.update_rect, pos=self.update_rect)
        # To make sure the search bar stays in the correct place

        self.add_widget(
            Image(source="resources/icons/searchIcon.png", size_hint_x=0,
                  width=100))
        self.add_widget(Label(text="Search Images", font_size=50))

        self.search_view = SearchView()

        # The search view needs to be opened when this is clicked

    def update_rect(self, instance, value):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def on_press(self):
        self.colorVariable.rgba = (0.25, 0.25, 0.25, 1)

    def on_release(self):
        self.colorVariable.rgba = (0.125, 0.125, 0.125, 1)
        self.search_view.open()


class GalleryGrid(ScrollView):
    def __init__(self, thumbs, **kwargs):
        super().__init__(**kwargs)
        self.columns = 3
        self.layout = GridLayout(cols=self.columns, size_hint_y=None)
        # There's a grid layout with 3 columns, but it's also scrollable
        # because it's a ScrollView
        self.update_gap()
        # This will make the space between each thumbnail responsive to the
        # size of the window
        self.layout.bind(minimum_height=self.layout.setter("height"))
        Window.bind(on_resize=self.update_gap)
        # This makes sure everything stays correct when windows is resized
        self.add_widget(self.layout)

        if thumbs is None:
            # This happens for regular gallery view
            self.con = sqlite3.connect("backend/database.db")
            self.cur = self.con.cursor()

            self.cur.execute("""
            SELECT image_name_and_path, thumbnail_path FROM Images WHERE 
            deleted=False ORDER BY date_and_time_taken DESC LIMIT 100
            """)

            thumbnails = self.cur.fetchall()
            self.con.close()

        else:
            # This happens for search view
            thumbnails = thumbs

        for row in thumbnails:
            self.layout.add_widget(Thumbnail(row[0], row[1]))

    def update_gap(self, *args):
        # Makes spacing responsive to window size
        self.layout.spacing = Window.width / (self.columns * 5)
        self.layout.padding = Window.width / (self.columns * 5)


class Thumbnail(ButtonBehavior, Image):
    def __init__(self, path, thumbnail, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = None
        self.bind(size=self.update_size)
        self.source = thumbnail
        self.file_name_and_path = path

    def update_size(self, *args):
        self.height = self.width
        # Thumbnails will have a square shape because that's how most
        # galleries display images

    def on_release(self):
        image_view = App.get_running_app().sm.get_screen(
            "image view")
        image_view.update_image(self.file_name_and_path, self.source)
        # This is so that when the image view screen is loaded it knows
        # which image to display
        App.get_running_app().sm.current = "image view"
