import json
import os
import sqlite3

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.screenmanager import Screen
from kivy.uix.treeview import TreeView, TreeViewLabel, TreeViewNode

from .navigation_bar import NavigationBar


class FolderView(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation="vertical")

        with open("backend/settings.json", "r") as file:
            settings = json.load(file)
        self.synced_folders = settings["synced_folders"]
        self.received_folder = settings["received_folder"]
        # This gets all the folders to be shown

        self.tree_layout = TreeView(
            root_options=dict(text="Synced Folders:", font_size=20,
                              evencolor=(0.176, 0.188, 0.196, 1),
                              odd_color=(0.176, 0.188, 0.196, 1)))
        # Creates the tree layout

        for folder in self.synced_folders:
            self.add_subfolders(folder, None)
        self.add_subfolders(self.received_folder, None)
        # The base folders to start from are these

        self.layout.add_widget(self.tree_layout)
        self.layout.add_widget(NavigationBar())
        self.add_widget(self.layout)
        # Adds the tree layout and navigation bar to be shown

        self.con = None
        self.cur = None
        # So they can be used in add_photo

    def add_subfolders(self, path, parent):
        shortened_path = path[path.rfind("/") + 1:]
        # To only show the folder or file name
        new_parent = self.tree_layout.add_node(
            TreeViewLabel(text=shortened_path, font_size=20,
                          even_color=(0.176, 0.188, 0.196, 1),
                          odd_color=(0.176, 0.188, 0.196, 1)), parent)
        # This adds it to the tree layout and makes it accessible as a parent
        try:
            subfiles = os.listdir(path)
            for subfile in subfiles:
                if (subfile[-3:] == "jpg" or subfile[-4:] == "jpeg" or subfile[
                                                                       -3:]
                        == "png"):
                    # Checks if it's an image because then it should be a
                    # button
                    self.add_subphoto(path + "/" + subfile, new_parent)
                else:
                    self.add_subfolders(path + "/" + subfile, new_parent)
        except NotADirectoryError:
            # It can give a NotADirectoryError if it's a file not a directory
            pass

    def add_subphoto(self, path, parent):
        self.con = sqlite3.connect("backend/database.db")
        self.cur = self.con.cursor()
        self.cur.execute("""
        SELECT thumbnail_path FROM Images WHERE image_name_and_path = ?
        """, (path,))
        thumbnail_path = self.cur.fetchone()[0]
        self.con.close()
        # This is to get the thumbnail_path to be passed into image_view
        self.tree_layout.add_node(
            TreeViewButton(path, thumbnail_path, even_color=(
                0.176, 0.188, 0.196, 1), odd_color=(0.176, 0.188, 0.196, 1)),
            parent)


class TreeViewButton(Button, TreeViewNode):
    def __init__(self, path, thumbnail_path, **kwargs):
        super().__init__(**kwargs)
        self.path = path
        self.text = self.path[self.path.rfind("/") + 1:]
        self.thumbnail_path = thumbnail_path

        self.size_hint_y = None
        self.height = 40
        self.font_size = 20
        # To make the button the same size as the labels

    def on_release(self):
        image_view = App.get_running_app().sm.get_screen(
            "image view")
        image_view.update_image(self.path, self.thumbnail_path)
        App.get_running_app().sm.current = "image view"
        # image view is open for the image when the button is clicked
