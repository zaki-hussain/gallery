import json
import os
import sqlite3

from .metadata import GetMetadata


class CreateDatabase:
    def __init__(self):
        self.con = sqlite3.connect("backend/database.db")
        self.cur = self.con.cursor()

        self.cur.execute("""
        CREATE TABLE Images(
            image_name_and_path TEXT PRIMARY KEY,
            thumbnail_path TEXT,
            date_and_time_taken DATETIME,
            longitude FLOAT,
            latitude FLOAT,
            device_taken_on TEXT,
            tags TEXT,
            deleted BOOLEAN
            );
        """)

        self.cur.execute("""
        CREATE TABLE Devices(
            device_id TEXT PRIMARY KEY,
            image_name_and_path TEXT,
            sync_status INTEGER,
            FOREIGN KEY(image_name_and_path) REFERENCES Images(
            image_name_and_path)
            );
        """)

        self.con.commit()
        self.con.close()


class UpdateDatabase:
    def __init__(self):
        with open("backend/settings.json", "r") as file:
            settings = json.load(file)
        # Gets settings from settings.json into a dictionary

        paths = list()
        for folder in settings["synced_folders"]:
            for root, dirs, files in (os.walk(os.path.abspath(
                    folder))):  # walk instead of listdir to get all files
                # in subdirectories recursively
                for file in files:
                    if (file[-3:] == "jpg" or file[-4:] == "jpeg" or file[
                                                                    -3:] ==
                            "png"):
                        # To make sure it's an image
                        paths.append(
                            root.replace("\\",
                                         "/") + "/" + file)  # The path
                        # needs to be absolute not relative

        for root, dirs, files in (os.walk(os.path.abspath(settings["received_folder"]))):
            for file in files:
                if file[-3:] == "jpg" or file[-4:] == "jpeg" or file[-3:] == "png":
                    paths.append(root.replace("\\", "/") + "/" + file)

        paths_string = ",".join("?" for _ in paths)
        query = (f"SELECT image_name_and_path from Images WHERE "
                 f"image_name_and_path IN ({paths_string})")
        # This makes the program much more efficient as it only needs one query

        self.con = sqlite3.connect("backend/database.db")
        self.cur = self.con.cursor()
        in_database = self.cur.execute(query, paths).fetchall()
        self.con.close()

        self.not_in_database = set(paths) - set(
            item[0] for item in in_database)
        # Now we have a set of all the images that aren't in the database yet

        metadata = [GetMetadata(item).values() for item in
                    self.not_in_database]

        self.con = sqlite3.connect("backend/database.db")
        self.cur = self.con.cursor()

        self.cur.executemany("""
        INSERT INTO Images VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, metadata)

        self.con.commit()
        self.con.close()
