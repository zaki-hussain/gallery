import json
import os
import socket

from PIL import Image as PILImage
from kivy.app import App
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.checkbox import CheckBox
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.screenmanager import Screen
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget

from views.navigation_bar import NavigationBar


class SettingsView(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation="vertical")

        self.layout.add_widget(
            SettingsButton("Synced folders", "uploadIcon", SyncedFolders()))
        self.layout.add_widget(
            SettingsButton("Received folder", "downloadIcon",
                           ReceivedFolder()))
        self.layout.add_widget(
            SettingsButton("Pair device", "deviceIcon", PairDevice()))
        self.layout.add_widget(
            SettingsButton("Toggle sync", "playPauseIcon", SyncActive()))
        self.layout.add_widget(
            SettingsButton("Dark mode", "darkModeIcon", DarkMode()))
        self.layout.add_widget(
            SettingsButton("Accent colour", "colourIcon", AccentColour()))
        # Adds all the settings buttons

        with open("backend/settings.json", "r") as file:
            self.settings = json.load(file)
            # Gets settings from .json file

        self.dark_mode = self.settings["dark_mode"]
        # Takes just dark mode setting

        if self.dark_mode is False:
            self.update_text_colour(self.layout)

        self.layout.add_widget(NavigationBar())
        self.add_widget(self.layout)

    def update_text_colour(self, widget):
        if isinstance(widget, Label):
            # Changes text colour based on dark mode setting
            if self.dark_mode:
                widget.color = (1, 1, 1, 1)
            else:
                widget.color = (0, 0, 0, 1)

        if hasattr(widget, "children"):
            # Uses recursion to find all the labels
            for child in widget.children:
                self.update_text_colour(child)


class SettingsButton(ButtonBehavior, BoxLayout):
    def __init__(self, text, icon, target, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.add_widget(Image(source="resources/icons/" + icon + ".png"))
        # Adds the icon
        self.add_widget(Label(text=text, font_size=30))
        # Adds the text
        self.target = target
        # When clicked it will open the relevant modal view

    def on_release(self):
        self.target.open()


class SyncedFolders(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.75, 0.75)

        with open("backend/settings.json", "r") as file:
            self.settings = json.load(file)
            # Gets settings from .json file

        self.synced_folders = self.settings["synced_folders"]
        # Gets synced folders from settings

        self.layout = BoxLayout(orientation="vertical")

        self.layout.add_widget(
            Label(text="Synced folders:", font_size=30, size_hint_y=None,
                  height=60))

        self.text_input = TextInput(hint_text="Add folder", font_size=20,
                                    height=40, multiline=False,
                                    size_hint=(0.9, None),
                                    background_color=(0, 0, 0, 0),
                                    foreground_color=(1, 1, 1, 1))
        self.text_input.bind(on_text_validate=self.on_enter)
        self.layout.add_widget(self.text_input)
        # For adding new folders

        self.layout.add_widget(Widget())
        # For consistent spacing at bottom

        for folder in self.synced_folders:
            self.add_folder(folder)
            # Adds each existing folder that was already in settings.json

        self.add_widget(self.layout)

    def on_enter(self, instance):
        self.synced_folders.append(instance.text)  # Adds new folder to list
        self.add_folder(instance.text)
        instance.text = ""
        # Adds the new folder on the modal view and clears the text input
        # when enter is pressed

    def add_folder(self, text):
        sub_layout = BoxLayout(orientation="horizontal", size_hint_y=None,
                               height=40)

        # To contain remove button and folder name
        sub_layout.add_widget(Widget(size_hint_x=0.1))  # For padding on left
        remove_button = Button(text="X", font_size=20,
                               on_release=self.remove_folder,
                               size_hint=(None, None), width=30, height=30)
        sub_layout.add_widget(remove_button)

        sub_layout.add_widget(Label(text=text, font_size=20))
        self.layout.add_widget(sub_layout, index=2)
        # Adds it as index=2 so that it's above the text input and the
        # spacer widget

    def remove_folder(self, instance):
        parent = instance.parent
        folder = parent.children[0].text  # To know which folder to remove
        self.synced_folders.remove(folder)  # Removes folder
        self.layout.remove_widget(parent)  # Removes folder from modal view

    def on_dismiss(self):
        self.settings["synced_folders"] = self.synced_folders
        with open("backend/settings.json", "w") as file:
            json.dump(self.settings, file)
            # Writes the new synced folders to settings.json


class ReceivedFolder(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.75, None)

        with open("backend/settings.json", "r") as file:
            self.settings = json.load(file)
            # Gets settings from .json file

        self.received_folder = self.settings["received_folder"]

        self.layout = BoxLayout(orientation="vertical")

        self.layout.add_widget(Label(text="Received folder", font_size=30))

        self.text_input = TextInput(hint_text=self.received_folder,
                                    font_size=20,
                                    height=40, multiline=False,
                                    size_hint=(0.9, None),
                                    background_color=(0, 0, 0, 0),
                                    foreground_color=(1, 1, 1, 1))
        self.text_input.bind(on_text_validate=self.on_enter)
        # Takes in location for received folder and will update it when
        # enter is pressed

        self.layout.add_widget(self.text_input)
        self.add_widget(self.layout)

    def on_enter(self, instance):
        self.received_folder = instance.text
        # When enter is pressed self.received_folder is updated

    def on_dismiss(self):
        self.settings["received_folder"] = self.received_folder
        with open("backend/settings.json", "w") as file:
            json.dump(self.settings, file)
            # Writes the new received folder location to settings.json


class PairDevice(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.75, None)
        self.layout = BoxLayout(orientation="vertical")

        with open("backend/settings.json", "r") as file:
            self.settings = json.load(file)
            # Gets settings from .json file

        self.host_ip = self.settings["host_ip"]

        local_ip = socket.gethostbyname(socket.gethostname())
        # Gets IP address of own device

        self.layout.add_widget(
            Label(text="Local IP: " + local_ip, font_size=30))

        self.text_input = TextInput(
            hint_text="Enter IP address of other device",
            font_size=20,
            height=40, multiline=False,
            size_hint=(0.9, None),
            background_color=(0, 0, 0, 0),
            foreground_color=(1, 1, 1, 1))
        self.text_input.bind(on_text_validate=self.on_enter)
        # Takes in IP address of other device

        self.layout.add_widget(self.text_input)
        self.add_widget(self.layout)

    def on_enter(self, instance):
        self.host_ip = instance.text
        # When enter is pressed self.host_ip is updated

    def on_dismiss(self):
        self.settings["host_ip"] = self.host_ip
        with open("backend/settings.json", "w") as file:
            json.dump(self.settings, file)
            # Writes the new IP address of other device to settings.json


class SyncActive(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.75, None)
        self.layout = BoxLayout(orientation="vertical")

        with open("backend/settings.json", "r") as file:
            self.settings = json.load(file)
            # Gets settings from .json file to know current sync status

        self.sync_active = self.settings["sync_active"]

        self.sync_on_option = BoxLayout(orientation="horizontal")
        self.checkbox_on = CheckBox(group="sync_active_options",
                                    size_hint_x=None, width=40,
                                    active=self.sync_active)
        # Checkbox for turning on sync
        self.checkbox_on.bind(
            active=lambda _, value: setattr(self, "sync_active", value))
        # Turns sync on if checkbox selected
        self.sync_on_option.add_widget(self.checkbox_on)

        self.sync_on_option.add_widget(Label(text="Sync on", font_size=30))

        self.sync_off_option = BoxLayout(orientation="horizontal")
        self.checkbox_off = CheckBox(group="sync_active_options",
                                     size_hint_x=None, width=40,
                                     active=not self.sync_active)
        # Checkbox for turning off sync
        self.checkbox_off.bind(
            active=lambda _, value: setattr(self, "sync_active", not value))
        # Turns sync off if checkbox selected
        self.sync_off_option.add_widget(self.checkbox_off)

        self.sync_off_option.add_widget(Label(text="Sync off", font_size=30))

        self.layout.add_widget(self.sync_on_option)
        self.layout.add_widget(self.sync_off_option)
        # Adds sync on and off options
        self.add_widget(self.layout)

    def on_dismiss(self):
        self.settings["sync_active"] = self.sync_active
        with open("backend/settings.json", "w") as file:
            json.dump(self.settings, file)
            # Writes the new sync status to settings.json


class DarkMode(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.75, None)
        self.layout = BoxLayout(orientation="vertical")

        with open("backend/settings.json", "r") as file:
            self.settings = json.load(file)
            # Gets settings from .json file

        self.dark_mode = self.settings["dark_mode"]
        # Takes just dark mode setting

        self.dark_mode_option = BoxLayout(orientation="horizontal")
        self.checkbox_dark = CheckBox(group="dark_mode_options",
                                      size_hint_x=None, width=40,
                                      active=self.dark_mode)
        # Adds a checkbox for dark mode
        self.checkbox_dark.bind(
            active=lambda _, value: setattr(self, "dark_mode", value))
        self.dark_mode_option.add_widget(self.checkbox_dark)
        self.dark_mode_option.add_widget(Label(text="Dark mode", font_size=30))

        self.light_mode_option = BoxLayout(orientation="horizontal")
        self.checkbox_light = CheckBox(group="dark_mode_options",
                                       size_hint_x=None, width=40,
                                       active=not self.dark_mode)
        # Adds a checkbox for light mode
        self.checkbox_light.bind(
            active=lambda _, value: setattr(self, "dark_mode", not value))
        self.light_mode_option.add_widget(self.checkbox_light)
        self.light_mode_option.add_widget(
            Label(text="Light mode", font_size=30))

        self.layout.add_widget(self.dark_mode_option)
        self.layout.add_widget(self.light_mode_option)
        # Adds the dark and light mode options

        self.add_widget(self.layout)

    def on_dismiss(self):
        self.settings["dark_mode"] = self.dark_mode
        with open("backend/settings.json", "w") as file:
            json.dump(self.settings, file)
            # Writes the new dark mode setting to settings.json

        app = App.get_running_app()
        if self.dark_mode:
            app.root_window.clearcolor = (0.176, 0.188, 0.196, 1)
        else:
            app.root_window.clearcolor = (1, 1, 1, 1)
        # Changes the background colour to white

        self.update_text_colour(app.root_window)

    def update_text_colour(self, widget):
        if isinstance(widget, Label):
            # Changes text colour based on dark mode setting
            if self.dark_mode:
                widget.color = (1, 1, 1, 1)
            else:
                widget.color = (0, 0, 0, 1)

        if hasattr(widget, "children"):
            # Uses recursion to find all the labels
            for child in widget.children:
                self.update_text_colour(child)


class AccentColour(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.75, None)

        with open("backend/settings.json", "r") as file:
            self.settings = json.load(file)
            # Gets settings from .json file

        self.accent_colour = self.settings["accent_colour"]
        # Takes just accent_colour setting

        self.layout = BoxLayout(orientation="vertical")
        # To put label saying accent colour as well as text input

        self.text_input = TextInput(hint_text=self.accent_colour, font_size=20,
                                    height=40, multiline=False,
                                    size_hint=(0.9, None),
                                    background_color=(0, 0, 0, 0),
                                    foreground_color=(1, 1, 1, 1))
        self.text_input.bind(on_text_validate=self.on_enter)
        # Will take in new accent_colour

        self.layout.add_widget(
            Label(text="Accent colour (restart to change)", font_size=30))
        self.layout.add_widget(self.text_input)
        self.add_widget(self.layout)

    def on_enter(self, instance):
        colour = instance.text.upper()
        # For consistency with colours
        try:
            if colour[0] == "#":
                colour = colour[1:]
                # Removes the # as some users may put it

        except IndexError:
            instance.hint_text = "Invalid colour, try again"
            instance.text = ""

        if len(colour) != 6:
            # First check is if it's 6 characters long
            instance.hint_text = "Invalid colour, try again"
            instance.text = ""
            return

        for i in range(0, 6):
            if colour[i] not in "0123456789ABCDEF":
                # Second check is to see if it uses digits and A-F
                instance.hint_text = "Invalid colour, try again"
                instance.text = ""
                return

        self.accent_colour = colour
        # If it passes these tests the new accent_colour will be changed

    def on_dismiss(self):
        self.settings["accent_colour"] = self.accent_colour

        rgb_colour = []
        rgb_colour.append(int(self.accent_colour[0:2], 16))
        rgb_colour.append(int(self.accent_colour[2:4], 16))
        rgb_colour.append(int(self.accent_colour[4:], 16))
        # Converts hex to decimal separated RGB

        for icon in os.listdir("resources/icons"):
            # Gets each icon
            image = PILImage.open("resources/icons/" + icon)
            image = image.convert("RGBA")
            data = image.getdata()
            new_image = []

            for item in data:
                new_image.append(
                    (rgb_colour[0], rgb_colour[1], rgb_colour[2], item[3]))
                # Converts each pixel to new colour

            image.putdata(new_image)
            image.save("resources/icons/" + icon)
            # Saves new icon

        with open("backend/settings.json", "w") as file:
            json.dump(self.settings, file)
            # Writes the new accent colour setting to settings.json
