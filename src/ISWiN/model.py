
"""Define the CNN_iNaturalist model as a class and train the model."""

import os

import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn.functional as F
from torch import nn, optim
from torch.utils.data import DataLoader, TensorDataset

from ISWiN.data_loader import load_data


class CNN_iNatrualist(nn.Module):
    """CNN model for iNaturalist to soil moisture predictions."""

    def __init__(self, in_channels, num_classes):
        """Initialize simple Convolutional Neural Network.

        CNN model used to predict soil moisture content from iNat photos.
        Adapted from https://www.datacamp.com/tutorial/pytorch-cnn-tutorial

        Parameters
        ----------
        in_channels: int
            Number of channels in the input image (1 for greyscale, 3 for RGB) 
        num_classes: int
            Number of classes to predict (1 for soil moisture)
    
        """
        super().__init__()

        self.conv1 = nn.Conv2d(in_channels=in_channels, out_channels=8, kernel_size=3, padding=1)
        self.pool = nn.MaxPool2d(kernel_size=2, stride=2)
        self.conv2 = nn.Conv2d(in_channels=8, out_channels=16, kernel_size=3, padding=1)
        self.gap = nn.AdaptiveAvgPool2d((7, 7))
        self.fc1 = nn.Linear(16 * 7 * 7, num_classes)

    def forward(self, x):
        """Foward pass.

        Define the forward pass of the CNN.

        Parameters
        ----------
        x: tensor
           input images
    
        Returns
        -------
        output: tensor
            output of network (soil moisture prediction)
        """
        x = self.pool(F.relu(self.conv1(x)))   
        x = self.pool(F.relu(self.conv2(x)))   
        x = self.gap(x)                       
        x = x.reshape(x.shape[0], -1)         
        return self.fc1(x)                    


def train_cnn(cnn_data, num_epochs=100):
    """Trains CNN to predict soil moisture content.

    Loads tensors of inputs (images) and ouputs (soil moisture level) into a batched dataloader.
    Default batch size is 32. Dataset is shuffled.
    Model is trained to minimized the mean squared error of output and soil moisture content.

    Parameters
    ----------
    cnn_data: dict
        Dictionary of inputs (images) and outputs (soil moisture) formatted by
        the function `load_data.`
    num_epochs: int
        Integer specifying number of training epochs.
        Defaults to 100.

    Returns
    -------
    model: CNN_iNaturalist
        CNN model with trained weights.
    loss_array: array_like
        List of MSE over training epochs.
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

def predict_cnn(model, cnn_data, latitude_range, longitude_range, Yr_list):
    """Predict soil water content from trained CNN model.

    Use the trained CNN model to predict the soil water content for both 
    training and witheld test months.
    Plot the predictions. Save the figure as .png and the results as .npy in results/

    Parameters
    ----------
    model: CNN_iNaturalist
        Trained model from the `train_cnn` function
    cnn_data: dict
        Dictionary of inputs (images) and outputs (soil moisture) formatted by
        the function `load_data.`
    latitude_range: array_like
        list of two int or floats latitude bounds for observations.
    longitude_range: array_like
        list of two int or floats longitute bounds for observations. 
    Yr_list: array_like
        list of years for included observations.

    Returns
    -------
    train_pred_arr: array_like
        predicted training soil moisture levels  
    test_pred_arr: array_like
        predicted testing soil moisture levels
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

    # ----------------- Visualize the prediction and save the results  -----------------
    months = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12']
    months_extd = months * len(Yr_list)

    try: 
        os.mkdir('results/')
        np.save(f'results/lat-{latitude_range}_long-{longitude_range}_year-{Yr_list}_cnn_train.npy', train_pred_arr)
        np.save(f'results/lat-{latitude_range}_long-{longitude_range}_year-{Yr_list}_month-{test_ind}_cnn_test.npy',
                test_pred_arr)
    except FileExistsError:
        np.save(f'results/lat-{latitude_range}_long-{longitude_range}_year-{Yr_list}_cnn_train.npy', train_pred_arr)
        np.save(f'results/lat-{latitude_range}_long-{longitude_range}_year-{Yr_list}_month-{test_ind}_cnn_test.npy',
                test_pred_arr)


    plt.figure(figsize = (len(Yr_list)*4+1,4))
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
    print('The Model has finished running.')
    print('All results and figures are saved to results/')

    return train_pred_arr, test_pred_arr

if __name__ == "__main__":
    lat_range = [36,37]
    long_range = [-98,-97]
    Yr = [2024]
    kernel_data, cnn_data = load_data(latitude_range=lat_range, longitude_range=long_range, 
                                  Yr_list=Yr, max_pages = 50, test_months=[3,7])
    model, loss_array = train_cnn(cnn_data, num_epochs=2000)
    predict_cnn(model, cnn_data, latitude_range=lat_range, longitude_range=long_range, 
                                  Yr_list=Yr,)


