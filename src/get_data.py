"""This module goes and downloads the CMAP travel survey data"""

import os
import requests
from pathlib import Path
import logging
from zipfile import ZipFile
import shutil

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    datefmt="%H:%M:%S",
)

# DIRECTORY WHERE PROJECT LOCATED
project_dir_path = Path(__file__).parent.parent

# if input_data exists, delete it
shutil.rmtree(f"{project_dir_path}/input_data", ignore_errors=True)

# make input_data and output directories
os.makedirs(os.path.join(project_dir_path, "input_data"), exist_ok=True)
os.makedirs(os.path.join(project_dir_path, "output_data"), exist_ok=True)

# download the zip from the cmap url
cmap_zip_url = "https://stargishub01.blob.core.windows.net/cmap-arcgis-hub01-blob/Open_Data/TravelSurveys_PublicData_CMAP.zip"
logging.info(f"Downloading CMAP travel survey data from {cmap_zip_url}")
response = requests.get(cmap_zip_url)
with open(f"{project_dir_path}/input_data/cmap.zip", "wb") as f:
    f.write(response.content)

""" The zip provided by cmap has the following files within it:
    householdTravelSurvey_CATS_1990.zip
    LatinoTravelTracker_2012.zip
    MyDailyTravel_2018_2019.zip
    MyDailyTravel_2024_2025Phase1.zip
    travelTracker_2007_2008.zip
    _readme_travelSurveyData.pdf

    For each, make a directory and unzip the contents of that file into that directory. 
"""


# blind extract all
logging.info("Unzipping file")
with ZipFile(f"{project_dir_path}/input_data/cmap.zip", "r") as zip_ref:
    zip_ref.extractall(f"{project_dir_path}/input_data")

# remove the original zip now as well as pdf
os.remove(f"{project_dir_path}/input_data/cmap.zip")
os.remove(f"{project_dir_path}/input_data/_readme_travelSurveyData.pdf")

# now unzip each into directories matching short names
zipfile_long_to_short_names = {
    "householdTravelSurvey_CATS_1990.zip": "cats_1990",
    "LatinoTravelTracker_2012.zip": "latino_tt_2012",
    "MyDailyTravel_2018_2019.zip": "mdt_2018",
    "MyDailyTravel_2024_2025Phase1.zip": "mdt_2025",
    "travelTracker_2007_2008.zip": "tt_2007",
}

logging.info("Unzipping contained files")
for file_name, short_name in zipfile_long_to_short_names.items():
    with ZipFile(f"{project_dir_path}/input_data/{file_name}", "r") as zip_ref:
        zip_ref.extractall(f"{project_dir_path}/input_data/{short_name}")

# remove the any remaining zip files in input_data
for file in os.listdir(f"{project_dir_path}/input_data"):
    if file.endswith(".zip"):
        os.remove(f"{project_dir_path}/input_data/{file}")
logging.info("Files unzipped succesfully")

""" Layout of individual folders:
    cats_1990:

    lation_tt_2012:

    mdt_2018:

    mdt_2025:
        - MyDailyTravelData.zip:
            - cmap_hts_dataset_guide.html
            - cmap_hts_weighting_zones.zip:
                contains .shp files
            - day.csv
            - hh.csv
            - location.csv
            - person.csv
            - tour.csv
            - trip_linked.csv
            - trip_unlinked.csv
            - vehicle.csv

    tt_2007:

"""

# now need to unzip eadh of the data zip files
# TODO: do the others besides 2018 and 2025

# 2025 unzip
mdt_2025_dir_path = os.path.join(project_dir_path, "input_data", "mdt_2025")
mdt_2025_zip_file_path = os.path.join(mdt_2025_dir_path, "MyDailyTravelData.zip")

logging.info("Unzipping 2025 data")
with ZipFile(mdt_2025_zip_file_path, "r") as zip_ref:
    zip_ref.extractall(mdt_2025_dir_path)
"""
# remove old zip file
os.remove(mdt_2025_zip_file_path)
# also remove any files that do not end with csv (excluding shapefile)
for file in os.listdir(mdt_2025_dir_path):
    if (
        not file.endswith(".csv")
        and not file.endswith(".xslx")
        and not file.endswith(".zip")
    ):
        os.remove(os.path.join(mdt_2025_dir_path, file))
"""

# 2018 unzip
mdt_2018_dir_path = os.path.join(project_dir_path, "input_data", "mdt_2018")
mdt_2018_zip_file_path = os.path.join(mdt_2018_dir_path, "MyDailyTravelData.zip")

logging.info("Unzipping 2018 data")
with ZipFile(mdt_2018_zip_file_path, "r") as zip_ref:
    zip_ref.extractall(mdt_2018_dir_path)

"""
# same thing remove old zip and any non csv files (except excel files)
os.remove(mdt_2018_zip_file_path)
for file in os.listdir(mdt_2018_dir_path):
    if (
        not file.endswith(".csv")
        and not file.endswith(".zip")
        and not file.endswith(".xlsx")
    ):
        os.remove(os.path.join(mdt_2018_dir_path, file))
"""

logging.info("Extracted 2018 and 2025 data")
