import torch
import torch.nn as nn
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import LabelEncoder
from torch.utils.data import Dataset, DataLoader


# https://www.geeksforgeeks.org/deep-learning/implementing-recurrent-neural-networks-in-pytorch/

"""
ASSUMING FORMAT OF INPUT DATA IS AS FOLLOWS:

train_df = pd.DataFrame({
"month" : YYYY-MM
"photo_paths" : list (photos taken in YYYY-MM within +- 1 deg lat lon of E13 ARM data site)
"n_photos" : int (number of photos)
"precip" : float (avg precip in YYYY-MM)
"soil_moisture" : float in [0, 1] (soil moisture as a percentage avd in YYYY-MM)
})
"""

# ------------- PRECIP RNN -------------

def train_precip_rnn(train_df, training_period):
    """
    Train the precipitation RNN with labels from ARM soil moisture data.

    Parameters
    ----------
    train_df : pandas DataFrame
        "month" : YYYY-MM
        "photo_paths" : list (photos taken in YYYY-MM within +- 1 deg lat lon of E13 ARM data site)
        "n_photos" : int (number of photos)
        "precip" : float (avg precip in YYYY-MM)
        "soil_moisture" : float in [0, 1] (soil moisture as a percentage avd in YYYY-MM)
    training_period : list of strings
        [start month "YYYY-MM", end moth "YYYY-MM"

    Returns
    -------

    """
    # data



    return


# ------------- PHOTOS CNN -------------




# ------------- MERGE -------------
