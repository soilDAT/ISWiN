
"""
Download monthly averaged total precipitation data.

Module contains the get_precip function which downloads 
monthly averaged ERA5-Land total precipitation data for 
the specified years and geographic area.

"""

import os

import cdsapi
import numpy as np

YEARS_DEFAULT = [2016, 2017]
AREA_DEFAULT = [50, -125, 40, -115] # seattle area

def get_precip(years=YEARS_DEFAULT, area=AREA_DEFAULT, data_dir=None):   
    """ 
    Download monthly averaged ERA5-Land total precipitation data for the specified years and geographic area.

    Parameters
    ----------
    years : array_like 
        List of years. can be unordered but must be continuous
    area : array_like 
        List with north west south east coordinates (max lat, min lon, min lat, max lon)
    data_dir : str
        string of the path to the directory the user wants to store their data at
        if no data_dir is inputed then defaults to saving in the /data/photos folder

    Returns
    -------
    dir_str : str
    String containing the folder path
    """
    if any(np.diff(sorted(years)) != 1):
        raise ValueError("The list of years to be consecutive. (e.g. [2017, 2015, 2016] ok, but [2017, 2015] not)")
    
    dataset = "reanalysis-era5-land-monthly-means"
    request = {
    "product_type": ["monthly_averaged_reanalysis"],
    "variable": ["total_precipitation"],
    "year": years,
    "month": [
        "01", "02", "03",
        "04", "05", "06",
        "07", "08", "09",
        "10", "11", "12"
    ],
    "time": ["00:00"],
    "data_format": "netcdf",
    "download_format": "unarchived",
    "area": area
    }

    # set the directory, or set it to ./data/precip if no directory given
    if data_dir:
        precip_dir = data_dir + "precip/"
        try: 
            os.mkdir(precip_dir)
        except FileExistsError:
            print('folder already exists.')
    else:
        if os.path.exists("./data/precip"):
            precip_dir = "./data/precip/"
        else:
            if os.path.exists("./data"):
                os.mkdir("./data/precip")
                precip_dir = "./data/precip/"
            else:
                os.mkdir("./data")
                os.mkdir("./data/precip")
                precip_dir = "./data/precip/"

    precip_filename = "precip_" + str(min(years)) + "-" + str(max(years)) + "_(" + " ".join(map(str, area)).replace(" ","_" ) + ").nc" 

    target = precip_dir + precip_filename

    if os.path.isfile(target):
        return target

    client = cdsapi.Client(url="https://cds.climate.copernicus.eu/api",key="84d590ca-6c13-47f4-9154-72d62e968ef6")

    client.retrieve(dataset, request, target)

    return target
    