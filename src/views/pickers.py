import datetime
import json
import sqlite3

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.checkbox import CheckBox
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.textinput import TextInput


class DateTimePicker(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.5, None)
        self.height = 160
        self.layout = BoxLayout(orientation="vertical")
        self.layout.size_hint = (0.9, None)
        self.value = None
        self.date = None
        self.time = None

        self.date_input = TextInput(hint_text="Enter date (YYYY:MM:DD)",
                                    multiline=False, font_size=20,
                                    background_color=(0, 0, 0, 0),
                                    foreground_color=(1, 1, 1, 1),
                                    size_hint_y=None, height=40)
        self.date_input.bind(on_text_validate=self.add_date)
        self.layout.add_widget(self.date_input)

        self.time_input = TextInput(hint_text="Enter time (HH:MM:SS)",
                                    multiline=False, font_size=20,
                                    background_color=(0, 0, 0, 0),
                                    foreground_color=(1, 1, 1, 1),
                                    size_hint_y=None, height=40)
        self.time_input.bind(on_text_validate=self.add_time)
        self.layout.add_widget(self.time_input)

        self.add_widget(self.layout)

    def add_date(self, instance):
        current_date = [datetime.datetime.now().year,
                        datetime.datetime.now().month,
                        datetime.datetime.now().day]
        date = instance.text
        date_split = date.split(":")
        if len(date_split) != 3:
            self.reject(instance, "date")
            return
        year = date_split[0]
        month = date_split[1]
        day = date_split[2]

        if not year.isdigit() or not month.isdigit() or not day.isdigit():
            # Checking that the date uses numbers
            self.reject(instance, "date")
            return

        if len(year) != 4 or len(month) != 2 or len(day) != 2:
            # Checking that the date is the correct length
            self.reject(instance, "date")
            return

        year = int(year)
        month = int(month)
        day = int(day)

        # Checking if the date is in the future
        if year > current_date[0]:
            self.reject(instance, "date")
            return
        if year == current_date[0]:
            if month > current_date[1]:
                self.reject(instance, "date")
                return
            if month == current_date[1] and day > current_date[2]:
                self.reject(instance, "date")
                return

        # Checking the month and day aren't too high
        if month > 12 or month < 1:
            self.reject(instance, "date")
            return
        if day > 31 or day < 1:
            self.reject(instance, "date")
            return
        if day > 30 and month not in [1, 3, 5, 7, 8, 10, 12]:
            self.reject(instance, "date")
            return
        if day > 29 and month == 2:
            self.reject(instance, "date")
            return
        if day > 28 and month == 2 and year % 4 != 0:
            self.reject(instance, "date")
            return

        self.date = date
        if self.time is not None:
            self.value = self.date + " " + self.time
        else:
            self.value = self.date

    @staticmethod
    def reject(instance, date_or_time):
        instance.hint_text = "Invalid " + date_or_time + ", try again"
        instance.text = ""

    def add_time(self, instance):
        time = instance.text
        time_split = time.split(":")
        if len(time_split) != 3:
            self.reject(instance, "time")
            return
        hour = time_split[0]
        minute = time_split[1]
        second = time_split[2]

        if not hour.isdigit() or not minute.isdigit() or not second.isdigit():
            # Checking that the time uses numbers
            self.reject(instance, "time")
            return

        if len(hour) != 2 or len(minute) != 2 or len(second) != 2:
            # Checking that the time is the correct length
            self.reject(instance, "time")
            return

        # Checking the hour, minute, and seconds aren't too high
        if int(hour) > 23 or int(minute) > 59 or int(second) > 59:
            self.reject(instance, "time")
            return

        self.time = time  # Sets time to the time entered
        # Only edits self.value if there is a date entered
        if self.date is not None:
            self.value = self.date + " " + self.time


class LongitudePicker(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.5, None)
        self.height = 80
        self.text_input = TextInput(hint_text="Enter longitude",
                                    multiline=False, size_hint=(0.9, None),
                                    font_size=20, height=40,
                                    background_color=(0, 0, 0, 0),
                                    foreground_color=(1, 1, 1, 1))
        self.text_input.bind(on_text_validate=self.on_enter)
        self.add_widget(self.text_input)
        self.value = None

    def on_enter(self, instance):
        try:
            longitude = round(float(instance.text), 6)
            if longitude < -180.0 or longitude > 180.0:
                # Checks if it's in the valid range for longitude
                raise ValueError
            self.value = longitude

        except ValueError:
            # This prevents invalid data
            instance.hint_text = "Invalid longitude, try again"
            instance.text = ""


class LatitudePicker(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.5, None)
        self.height = 80
        self.text_input = TextInput(hint_text="Enter latitude",
                                    multiline=False, size_hint=(0.9, None),
                                    font_size=20, height=40,
                                    background_color=(0, 0, 0, 0),
                                    foreground_color=(1, 1, 1, 1))
        self.text_input.bind(on_text_validate=self.on_enter)
        self.add_widget(self.text_input)
        self.value = None

    def on_enter(self, instance):
        try:
            latitude = round(float(instance.text), 6)
            if latitude < -90.0 or latitude > 90.0:
                # Checks if it's in the valid range for latitude
                raise ValueError
            self.value = latitude

        except ValueError:
            # This prevents invalid data
            instance.hint_text = "Invalid latitude, try again"
            instance.text = ""


class DevicePicker(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.5, 0.5)
        self.value = None

        self.con = sqlite3.connect("backend/database.db")
        self.cur = self.con.cursor()
        self.cur.execute("""
        SELECT DISTINCT device_taken_on FROM Images WHERE device_taken_on IS 
        NOT NULL AND DELETED=0
        """)
        devices = [row[0] for row in self.cur.fetchall()]
        self.con.close()
        # Gets all the possible devices from the database as options

        self.layout = BoxLayout(orientation="vertical")
        self.layout.add_widget(Label(text="Select device:", font_size=30))

        for device in devices:
            # For each of the device options it will add a checkbox and the
            # device name
            sub_layout = BoxLayout(orientation="horizontal")
            checkbox = CheckBox(group="devices", size_hint_x=None, width=40)
            checkbox.bind(active=lambda _, value, new_device=device: setattr(
                self, "value", new_device if value else None))
            # This lambda function will set self.value to the name of the
            # device if the checkbox is selected
            sub_layout.add_widget(checkbox)
            sub_layout.add_widget(Label(text=device, font_size=20))
            self.layout.add_widget(sub_layout)

        sub_layout = BoxLayout(orientation="horizontal", size_hint_y=None,
                               height=40)
        checkbox = CheckBox(group="devices", size_hint_x=None, width=40)
        checkbox.bind(active=lambda _, value: setattr(self, "value",
                                                      self.text_input.text
                                                      if value else None))
        # This checkbox is here for a new device from the TextInput
        sub_layout.add_widget(checkbox)
        self.text_input = TextInput(hint_text="Enter new device", font_size=20,
                                    multiline=False,
                                    background_color=(0, 0, 0, 0),
                                    foreground_color=(1, 1, 1, 1))
        sub_layout.add_widget(self.text_input)
        self.layout.add_widget(sub_layout)
        # Now all the options are added
        self.add_widget(self.layout)


class TagPicker(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.5, 0.5)
        self.value = None
        self.tags = list()
        # Initialises the tags and value for use in the other methods

        self.con = sqlite3.connect("backend/database.db")
        self.cur = self.con.cursor()
        self.cur.execute("""
        SELECT DISTINCT tags FROM Images WHERE tags IS NOT NULL AND DELETED=0
        """)
        rows = [row[0] for row in self.cur.fetchall()]
        tags = []
        for row in rows:
            tags.extend(json.loads(row))
        tags = list(set(tags))  # To get rid of duplicates
        self.con.close()

        self.layout = BoxLayout(orientation="vertical")
        self.layout.add_widget(Label(text="Select tags:", font_size=30))

        for tag in tags:
            # Adds each tag to the layout
            sub_layout = BoxLayout(orientation="horizontal")
            checkbox = CheckBox(size_hint_x=None, width=40)
            checkbox.bind(active=lambda _, value, new_tag=tag: self.add_tag(
                new_tag) if value else self.remove_tag(new_tag))
            # This will add or remove a tag from the tags list and json if
            # the checkbox is clicked
            sub_layout.add_widget(checkbox)
            sub_layout.add_widget(Label(text=tag, font_size=20))
            self.layout.add_widget(sub_layout)

        self.text_input = TextInput(hint_text="Enter new tag", font_size=20,
                                    multiline=False,
                                    background_color=(0, 0, 0, 0),
                                    foreground_color=(1, 1, 1, 1))
        self.text_input.bind(
            on_text_validate=lambda instance: self.add_new_tag(instance.text))
        # If the checkbox is clicked it will add it as a checkbox using the
        # method below and auto select it
        self.layout.add_widget(self.text_input)

        self.add_widget(self.layout)

    def add_tag(self, tag):
        self.tags.append(tag)
        self.value = json.dumps(list(self.tags))
        # Converts it to json so that it can be stored in the database

    def remove_tag(self, tag):
        self.tags.remove(tag)
        self.value = json.dumps(list(self.tags))
        # Converts it to json so that it can be stored in the database

    def add_new_tag(self, tag):
        self.add_tag(tag)  # Adds it to the tags

        sub_layout = BoxLayout(orientation="horizontal")
        checkbox = CheckBox(size_hint_x=None, width=40,
                            active=True)  # It will already be selected as
        # the user entered it
        checkbox.bind(active=lambda _, value, new_tag=tag: self.add_tag(
            new_tag) if value else self.remove_tag(new_tag))
        sub_layout.add_widget(checkbox)
        sub_layout.add_widget(Label(text=tag, font_size=20))
        self.layout.add_widget(sub_layout, index=1)
        # Makes it one of the tag options

        self.text_input.text = ""  # This clears the input for a new one
