"""Download ARM soil data."""

import json
import os

import pandas as pd


def load_arm(filename="ARM_SGP_soilmoisture.csv", data_dir=None):
    """
    Load ARM soil moisture data and average by month.

    Parameters
    ----------
    filename : string
        File name for soil moisture data. 
        Defaults to ARM_SGP_soilmoisture.csv

    data_dir : string
        Optional. Specify directory to where the soil data is saved. 
        Defaults to `soil_data/`

    Returns
    -------
    arm_simple_df : data frame
        dataframe containing the soil moisture data.
    """
    # load data from soil_data directory within project, unless other directory is specified
    if data_dir is None:
        data_dir = "soil_data"

    arm_path = os.path.join(data_dir, filename)

    if not os.path.isfile(arm_path):
        raise FileNotFoundError("ARM data not found. Download it at https://drive.google.com/drive/folders/1RWNin6ktv8cZabuYMAHSZWfc1GIAei7E?usp=sharing")

    arm_df = pd.read_csv(arm_path)

    # change time to utc
    arm_df["utc_time"] = pd.to_datetime(arm_df["base_time"] + arm_df["time_offset"], unit="s", utc=True)
    print(arm_df["utc_time"])

    # only use the shallowest depth for soil moisture because photos only see the surface
    arm_df["sm_shallow"] = [json.loads(data)[0] for data in arm_df["soil_specific_water_content_east"]]
    arm_df = arm_df[(arm_df["sm_shallow"] != -9999)] # -9999 is the filler for sm in arm dataset so we don't want to include it

    
    # getting montly averages
    arm_df["month"] = arm_df["utc_time"].dt.strftime("%Y-%m")
    sm_by_month = arm_df.groupby("month")["sm_shallow"]
    monthly_mean = sm_by_month.mean()
    monthly_count = sm_by_month.count()

    arm_simple_df = pd.DataFrame({
        "month": monthly_mean.index,
        "soil_moisture": monthly_mean.to_numpy(),   
        "n_obs": monthly_count.to_numpy(),          
        "lat": arm_df["lat"].iloc[0],            
        "lon": arm_df["lon"].iloc[0],
    })

    return arm_simple_df