import os
import sqlite3

from kivy.app import App
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.screenmanager import Screen
from kivy.uix.widget import Widget

from .navigation_bar import NavigationBar
from .pickers import DateTimePicker, LongitudePicker, LatitudePicker, \
    DevicePicker, TagPicker


class ImageView(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.image = Image()
        self.thumbnail = None
        # self.image is initially empty but will be set by the method
        # update_image() which happens through gallery_view.py
        self.layout = BoxLayout(orientation="vertical")
        self.top_bar = TopBar(self.image.source, self.thumbnail)
        self.layout.add_widget(self.top_bar)
        self.layout.add_widget(self.image)
        self.layout.add_widget(NavigationBar())
        self.add_widget(self.layout)

    def update_image(self, image_name_and_path, source):
        self.image.source = image_name_and_path
        self.thumbnail = source
        self.layout.remove_widget(self.top_bar)
        # The top bar needs to be removed and added again with the new image
        self.top_bar = TopBar(self.image.source, self.thumbnail)
        self.layout.add_widget(self.top_bar, index=2)
        # index=2 to put it at the top

        # The image shown will be updated to the correct one which happens
        # before the screen is actually shown


class TopBar(BoxLayout):
    def __init__(self, image_name_and_path, thumbnail):
        super().__init__()
        self.orientation = "horizontal"
        self.size_hint_max_y = 150  # To prevent it from scaling too big
        self.image_name_and_path = image_name_and_path
        self.thumbnail = thumbnail
        self.add_widget(BackButton())
        self.add_widget(Widget())
        # To fill up the space between the back button and the rest of the
        # buttons
        self.add_widget(EditIcon(self.image_name_and_path))
        self.add_widget(DeleteIcon(self.image_name_and_path, self.thumbnail))
        # These two icons are right aligned so they're placed after the
        # filler widget


class BackButton(ButtonBehavior, Image):
    def __init__(self):
        super().__init__()
        self.source = "resources/icons/backIcon.png"
        self.size_hint_x = None
        self.pos_hint = {"left": 0}
        # This icon is left aligned

    def on_press(self):
        self.color = (0.5, 0.5, 0.5, 1)

    def on_release(self):
        self.color = (1, 1, 1, 1)
        App.get_running_app().sm.current = "gallery view"
        # Lightens on release and returns to gallery view


class EditIcon(ButtonBehavior, Image):
    def __init__(self, image_name_and_path):
        super().__init__()
        self.source = "resources/icons/editIcon.png"
        self.image_name_and_path = image_name_and_path
        self.size_hint_x = None
        self.pos_hint = {"right": 1}
        # This icon is right aligned
        self.cur = None
        self.con = None

    def on_press(self):
        self.color = (0.5, 0.5, 0.5, 1)

    def on_release(self):
        self.color = (1, 1, 1, 1)
        EditDialogue(image_name_and_path=self.image_name_and_path).open()


class DeleteIcon(ButtonBehavior, Image):
    def __init__(self, image_name_and_path, thumbnail):
        super().__init__()
        self.source = "resources/icons/deleteIcon.png"
        self.image_name_and_path = image_name_and_path
        self.thumbnail = thumbnail
        self.size_hint_x = None
        self.pos_hint = {"right": 1}
        # This icon is right aligned
        self.cur = None
        self.con = None

    def on_press(self):
        self.color = (0.5, 0.5, 0.5, 1)

    def on_release(self):
        self.color = (1, 1, 1, 1)
        os.remove(self.image_name_and_path)
        # Deletes the image from the current devices
        os.remove(self.thumbnail)
        # The thumbnail isn't needed anymore on this device

        self.con = sqlite3.connect("backend/database.db")
        self.cur = self.con.cursor()
        self.cur.execute("""
        UPDATE Images SET deleted=True WHERE image_name_and_path=?
        """, (self.image_name_and_path,))
        self.con.commit()
        self.con.close()
        # This doesn't actually delete it from the database to prevent
        # conflicts with other devices

        App.get_running_app().sm.current = "gallery view"
        # Returns back to gallery view as the image doesn't exist anymore


class EditDialogue(ModalView):
    def __init__(self, image_name_and_path, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.75, 0.75)
        # The pop-up will take up 75% of the screen
        self.image_name_and_path = image_name_and_path
        self.layout = BoxLayout(orientation="vertical")
        self.layout.add_widget(
            Label(text="Select metadata to edit:", font_size=30))

        self.layout.padding = 50
        self.layout.spacing = 25
        # This adds some gaps between the buttons to make them visually
        # distinct from each o5h34

        self.con = sqlite3.connect("backend/database.db")
        self.cur = self.con.cursor()
        self.cur.execute("""
                SELECT date_and_time_taken, longitude, latitude, 
                device_taken_on, tags FROM Images WHERE image_name_and_path=?
                """, (self.image_name_and_path,))
        self.metadata = list(self.cur.fetchone())
        self.con.close()
        # Gets the metadata for the image from the database

        self.layout.add_widget(
            Button(text="Date and Time Taken:\n" + str(self.metadata[0]),
                   halign="center",
                   on_release=lambda _: self.edit(0),
                   font_size=20))
        self.layout.add_widget(
            Button(text="Longitude:\n" + str(self.metadata[1]),
                   halign="center",
                   on_release=lambda _: self.edit(1), font_size=20))
        self.layout.add_widget(
            Button(text="Latitude:\n" + str(self.metadata[2]), halign="center",
                   on_release=lambda _: self.edit(2), font_size=20))
        self.layout.add_widget(
            Button(text="Device Taken On:\n" + str(self.metadata[3]),
                   halign="center",
                   on_release=lambda _: self.edit(3),
                   font_size=20))
        if self.metadata[4] is None:
            tags = "None"
        else:
            tags = str(self.metadata[4])[1: -1].replace("\"", "")
        self.layout.add_widget(
            Button(text="Tags:\n" + tags, halign="center",
                   on_release=lambda _: self.edit(4), font_size=20))
        # Adds buttons for each metadata which will then open a picker

        self.add_widget(self.layout)

    def edit(self, metadata):
        # These all open the relevant picker which is in a separate Python
        # file so that it can be reused for the search view
        # The picker depends on the number passed to it from above
        picker = [DateTimePicker(), LongitudePicker(), LatitudePicker(),
                  DevicePicker(), TagPicker()][metadata]
        picker.bind(
            on_dismiss=lambda instance: self.update_metadata(picker.value,
                                                             metadata))
        # When the picker menu is closed it will then update the metadata in
        # the database
        picker.open()

    def update_metadata(self, value, metadata):
        self.con = sqlite3.connect("backend/database.db")
        self.cur = self.con.cursor()
        column_to_update = \
        ["date_and_time_taken", "longitude", "latitude", "device_taken_on",
         "tags"][metadata]
        # This gets the text name of the column instead of a number so it
        # can be used in the SQL query

        command = (f"UPDATE Images SET {column_to_update}=? WHERE "
                   f"image_name_and_path=?")
        # You can't use placeholders for columns, so I'm using string
        # formatting instead
        self.cur.execute(command, (value, self.image_name_and_path,))
        self.con.commit()
        self.con.close()

        # Now the metadata in the EditDialogue needs to be updated
        self.metadata[metadata] = value
        self.remove_widget(self.layout)
        # This removes the old layout as it contains the only metadata

        self.layout = BoxLayout(orientation="vertical")
        self.layout.add_widget(
            Label(text="Select metadata to edit", font_size=30))

        self.layout.padding = 50
        self.layout.spacing = 25

        self.layout.add_widget(
            Button(text="Date and Time Taken:\n" + str(self.metadata[0]),
                   halign="center",
                   on_release=lambda _: self.edit(0),
                   font_size=20))
        self.layout.add_widget(
            Button(text="Longitude:\n" + str(self.metadata[1]),
                   halign="center",
                   on_release=lambda _: self.edit(1), font_size=20))
        self.layout.add_widget(
            Button(text="Latitude:\n" + str(self.metadata[2]), halign="center",
                   on_release=lambda _: self.edit(2), font_size=20))
        self.layout.add_widget(
            Button(text="Device Taken On:\n" + str(self.metadata[3]),
                   halign="center",
                   on_release=lambda _: self.edit(3),
                   font_size=20))
        if self.metadata[4] is None:
            tags = "None"
        else:
            tags = str(self.metadata[4])[1: -1].replace("\"", "")
        self.layout.add_widget(
            Button(text="Tags:\n" + tags, halign="center",
                   on_release=lambda _: self.edit(4), font_size=20))

        self.add_widget(self.layout)
        # This adds the new layout with the updated metadata
