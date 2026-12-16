import torch
from torch import optim
import torch.nn as nn
import torch.nn.functional as F
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import LabelEncoder
from torch.utils.data import TensorDataset, DataLoader

from iswin.data_loader import data_load

"""
WHAT WE NEED HERE:
1) classes defining the RNN, the CNN, and the linear decoder
2) a training pipeline
3) a prediction pipeline
"""
# https://www.geeksforgeeks.org/deep-learning/implementing-recurrent-neural-networks-in-pytorch/
# https://www.datacamp.com/tutorial/pytorch-cnn-tutorial


lat_range = [36,37]
long_range = [-98,-97]
Yr = [2024]


class CNN_iNatrualist(nn.Module):
    def __init__(self, in_channels, num_classes):

        """
        CNN model used to predict soil moisture content from iNat photos.

        Parameters
        ----------
        in_channels (int):
            Number of channels in the input image (1 for greyscale, 3 for RGB) 
    
        num_classes (int):
            Number of classes to predict 
    
        """
        super(CNN_iNatrualist, self).__init__()

        self.conv1 = nn.Conv2d(in_channels=in_channels, out_channels=8, kernel_size=3, padding=1)
        self.pool = nn.MaxPool2d(kernel_size=2, stride=2)
        self.conv2 = nn.Conv2d(in_channels=8, out_channels=16, kernel_size=3, padding=1)
        self.gap = nn.AdaptiveAvgPool2d((7, 7))
        self.fc1 = nn.Linear(16 * 7 * 7, num_classes)

    def forward(self, x):
        """
        Define the forward pass of the CNN

        Parameters
        ----------
        x (tensor):
           input (images)
    
        Ouput
        ----------
        out (tensor):
            output of network
        """
        x = self.pool(F.relu(self.conv1(x)))   
        x = self.pool(F.relu(self.conv2(x)))   
        x = self.gap(x)                       
        x = x.reshape(x.shape[0], -1)         
        return self.fc1(x)                    


def cnn_training(cnn_data, num_epochs=10):
    """
    INSERT DOCSTRING LATER
    """

    # ----------------- specify model parameters -----------------
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = CNN_iNatrualist(in_channels=3, num_classes=1).to(device)
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters())

    # ----------------- Load the dataset -----------------
    train_data = TensorDataset(cnn_data['X_train'], cnn_data['Y_train'])
    loader = DataLoader(train_data, batch_size = 32, shuffle = True)

    # ----------------- Train the Model -----------------
    loss_array = []
    for epoch in range(num_epochs):
        print(f"Epoch [{epoch + 1}/{num_epochs}]")
        for batch_X, batch_Y in loader:
            data = batch_X.to(device)
            targets = batch_Y.to(device)
            out = model(data)
            loss = criterion(out, targets)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        loss_array.append(loss)
    return model, loss_array

def cnn_prediction(model, cnn_data, latitude_range = lat_range, longitude_range = long_range, Yr_list = Yr):
    """
    INSERT DOCSTRING LATER
    """

    # ----------------- Load the datasets -----------------
    train_data = TensorDataset(cnn_data['X_train'], cnn_data['Y_train'])
    train_loader = DataLoader(train_data, batch_size = 16, shuffle = False)

    test_data = TensorDataset(cnn_data['X_test'], cnn_data['Y_test'])
    test_loader = DataLoader(test_data, batch_size = 16, shuffle = False)
    
    # ----------------- Evaluate the model  -----------------
    model.eval()
    #training data
    train_pred = []
    train_gt = []
    with torch.no_grad():
        for batch_X, batch_Y in train_loader:
            train_output = model(batch_X)
            train_pred.append(train_output.detach().cpu().numpy())
            train_gt.append(batch_Y.detach().cpu().numpy())

    train_pred = cnn_data['sc'].inverse_transform(np.concatenate(train_pred, axis=0))
    train_gt = cnn_data['sc'].inverse_transform(np.concatenate(train_gt, axis = 0))

    #test data
    test_pred = []
    test_gt = []
    with torch.no_grad():
        for batch_X, batch_Y in test_loader:
            test_output = model(batch_X)
            test_pred.append(test_output.detach().cpu().numpy())
            test_gt.append(batch_Y.detach().cpu().numpy())

    test_pred = cnn_data['sc'].inverse_transform(np.concatenate(test_pred, axis=0))
    test_gt = cnn_data['sc'].inverse_transform(np.concatenate(test_gt, axis = 0))


    # ----------------- Compute the average for each month  -----------------
    train_ind = np.unique(cnn_data['keys_train'])
    train_pred_arr = []
    train_gt_arr = []

    test_ind = np.unique(cnn_data['keys_test'])
    test_pred_arr = []
    test_gt_arr = []

    for ind in train_ind:
        train_key = np.where(cnn_data['keys_train'] == ind)[0]
        train_pred_arr.append(np.average(train_pred[train_key]))
        train_gt_arr.append(np.average(train_gt[train_key]))
    for ind in test_ind:
        test_key = np.where(cnn_data['keys_test'] == ind)[0]
        test_pred_arr.append(np.average(test_pred[test_key]))
        test_gt_arr.append(np.average(test_gt[test_key]))

    # ----------------- Visualize the prediction  -----------------
    months = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12']
    months_extd = months * int(len(Yr_list))


    fig = plt.figure(figsize = (len(Yr_list)*4+1,4))
    plt.plot(cnn_data['all_months'], cnn_data['gt'], 'o--', color = 'grey', alpha = 0.75, zorder = 1, label = 'Train GT')
    plt.scatter(train_ind, train_pred_arr,  color = 'purple', zorder = 2, label = 'Train Predictions')
    plt.scatter(test_ind, test_pred_arr, color = 'green', marker = 's', zorder = 3, label = 'Test Predictions')
    plt.legend()
    plt.xticks(np.arange(1, len(cnn_data['gt'])+1), months_extd)
    plt.xlabel(f'Month {Yr_list}')
    plt.ylabel('Soil Water Content (monthly ave)')
    plt.title('Predicting Soil Water Content from iNaturalist ')
    save_dir = f'results/lat-{latitude_range}_long-{longitude_range}_year-{Yr_list}_cnn.png'
    plt.tight_layout()
    plt.savefig(save_dir, dpi = 300, transparent = True)
    plt.show()



lat_range = [36,37]
long_range = [-98,-97]
Yr = [2024]
kernel_data, cnn_data = data_load(latitude_range=lat_range, longitude_range=long_range, 
                                  Yr_list=Yr, max_pages = 50, test_months=[3,7])
model, loss_array = cnn_training(cnn_data, num_epochs=1000)
cnn_prediction(model, cnn_data)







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
