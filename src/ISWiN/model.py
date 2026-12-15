import torch
import torch.nn as nn
import torch.nn.functional as F
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import LabelEncoder
from torch.utils.data import Dataset, DataLoader


"""
WHAT WE NEED HERE:
1) classes defining the RNN, the CNN, and the linear decoder
2) a training pipeline
3) a prediction pipeline
"""
# https://www.geeksforgeeks.org/deep-learning/implementing-recurrent-neural-networks-in-pytorch/
# https://www.datacamp.com/tutorial/pytorch-cnn-tutorial

# class cnn_inaturalist():

class CNN_iNatrualist(nn.Module):
    def __init__(self, in_channels, num_classes):

        """
        CNN model used to predict soil moisture content from iNat photos.

        Parameters
        ----------
        photo_dir (str):
            directory name for where the iNaturalist photos were downloaded to. 
    
        Output
        -----------------------
        images (list):
            list of length num_photos with the reshaped images (saved as ndarray)
    
        """
        super(CNN_iNatrualist, self).__init__()

        self.conv1 = nn.Conv2d(in_channels=in_channels, out_channels=8, kernel_size=3, padding=1)
        self.pool = nn.MaxPool2d(kernel_size=2, stride=2)
        self.conv2 = nn.Conv2d(in_channels=8, out_channels=16, kernel_size=3, padding=1)
        self.fc1 = nn.Linear(16 * 7 * 7, num_classes)

    def forward(self, x):
        """
        Define the forward pass of the neural network.

        Parameters:
            x: Input tensor.

        Returns:
            torch.Tensor
                The output tensor after passing through the network.
        """
        x = F.relu(self.conv1(x))  # Apply first convolution and ReLU activation
        x = self.pool(x)           # Apply max pooling
        x = F.relu(self.conv2(x))  # Apply second convolution and ReLU activation
        x = self.pool(x)           # Apply max pooling
        x = x.reshape(x.shape[0], -1)  # Flatten the tensor
        x = self.fc1(x)            # Apply fully connected layer
        return x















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
