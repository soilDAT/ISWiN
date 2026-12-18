import os

import cdsapi

# INSERT SOME CODE TO GRAB YEAR, MONTH, AND AREA FROM USER INPUT

# TODO: needs to be turned into a function, with year inputs and latitude/longitude inputs.
# TODO: figure out how to store api key. I made an account for ISWiN, that can be a temporary solution...

#note: api key needed, in $HOME/.cdsapi file...
# perhaps we set up an environment variable with the api key in it?

YEARS_DEFAULT = [2016, 2017]
AREA_DEFAULT = [50, -125, 40, -115] # seattle area

def get_precip(years=YEARS_DEFAULT, area=AREA_DEFAULT, data_dir=None):   
    """ 
    Download monthly averaged ERA5-Land total precipitation data for the specified years and geographic area.

    Parameters
    ----------
    years : list of years 
            can be unordered but must be continuous
    area : list with north west south east coordinates (max lat, min lon, min lat, max lon)
    data_dir : string of the path to the directory the user wants to store their data at
                if no data_dir is inputed then defaults to saving in the /data/photos folder

    Returns
    -------
    dir_str : string containing the folder path
    """
    # TODO value error if years is not continuous 
    # [2017, 2016, 2015] ok but [2015, 2017] not ok
    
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


    # REQUIRE YEARS TO BE CONITNUOUS RANGE! (put at top)

    precip_filename = "precip_" + str(min(years)) + "-" + str(max(years)) + "_(" + " ".join(map(str, area)).replace(" ","_" ) + ").nc" 

    target = precip_dir + precip_filename

    if os.path.isfile(target):
        return target

    client = cdsapi.Client(url="https://cds.climate.copernicus.eu/api",key="84d590ca-6c13-47f4-9154-72d62e968ef6")

    client.retrieve(dataset, request, target)

    return target
    