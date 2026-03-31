from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView

from .pickers import DateTimePicker, LongitudePicker, LatitudePicker, \
    DevicePicker, TagPicker


class SearchView(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.75, 0.75)
        # So it takes up only 75% of the screen
        self.layout = BoxLayout(orientation="vertical")
        # Each filter will be vertically stacked and then image and label
        # will be horizontally laid out

        self.date = Filter("Date")
        self.layout.add_widget(self.date)
        self.longitude = Filter("Longitude")
        self.layout.add_widget(self.longitude)
        self.latitude = Filter("Latitude")
        self.layout.add_widget(self.latitude)
        self.device = Filter("Device")
        self.layout.add_widget(self.device)
        self.tags = Filter("Tags")
        self.layout.add_widget(self.tags)
        # Adds each filter one by one with Filter class

        self.add_widget(self.layout)


class Filter(ButtonBehavior, BoxLayout):
    def __init__(self, filter_name, **kwargs):
        super().__init__(**kwargs)
        self.filter_name = filter_name
        self.value = None
        self.orientation = "horizontal"
        self.add_widget(Image(
            source="resources/icons/" + self.filter_name.lower() + "Icon.png"))
        # Adds icon representing the type of filter
        self.add_widget(Label(text=filter_name, font_size=30))

    def on_release(self):
        picker = None  # To make IDE happy it's referenced before assignment
        if self.filter_name == "Date":
            picker = DateTimePicker()
        elif self.filter_name == "Longitude":
            picker = LongitudePicker()
        elif self.filter_name == "Latitude":
            picker = LatitudePicker()
        elif self.filter_name == "Device":
            picker = DevicePicker()
        elif self.filter_name == "Tags":
            picker = TagPicker()
        # Set all the pickers to the classes from pickers.py
        picker.open()
        picker.bind(
            on_dismiss=lambda instance: setattr(self, "value", instance.value))
        # Changes self.value based on the picker
