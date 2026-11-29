import cdsapi

# INSERT SOME CODE TO GRAB YEAR, MONTH, AND AREA FROM USER INPUT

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

client = cdsapi.Client()
target = "precip_download.zip"
client.retrieve(dataset, request,target).download()