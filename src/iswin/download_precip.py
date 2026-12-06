import cdsapi

# INSERT SOME CODE TO GRAB YEAR, MONTH, AND AREA FROM USER INPUT

# TODO: needs to be turned into a function, with year inputs and latitude/longitude inputs.
# TODO: figure out how to store api key. I made an account for ISWiN, that can be a temporary solution...

#note: api key needed, in $HOME/.cdsapi file...
# perhaps we set up an environment variable with the api key in it?

def get_precip():
    dataset = "satellite-precipitation"
    request = {
        "variable": "all",
        "time_aggregation": "monthly_mean",
        "year": ["2016", "2017"],
        "month": [
            "01", "02", "03",
            "04", "05", "06",
            "07", "08", "09",
            "10", "11", "12"
        ],
        "version": ["v3_3"],
        "area": [90, -180, -90, 180]
    }

    client = cdsapi.Client(url="https://cds.climate.copernicus.eu/api",key="84d590ca-6c13-47f4-9154-72d62e968ef6")
    target = "precip_download.zip"
    client.retrieve(dataset, request,target).download()
    