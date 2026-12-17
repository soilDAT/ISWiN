import os
import numpy as np
from PIL import Image  #TO-DO: need to add to conda env (pillow)
import zipfile # don't need to add to conda env bc requires no external installations
import xarray as xr #TODO add this to conda env ALSO NEED netCDF4 (for some reason pip failed for this so i needed to use conda)
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.preprocessing import StandardScaler
import torch
from torch.utils.data import TensorDataset, DataLoader


from iswin.download_photos import get_photos
from iswin.download_precip import get_precip
from iswin.get_photo_id import get_photo_id
from iswin.download_arm_data import load_arm

PHOTO_SHAPE = [224, 224]

"""NOTE: Below, I've listed the important components for this file:
1) load the datasets into torch tensors with correct input shapes
2) split the data into train, val, and test sets. 
3) normalize the data
"""

def photo_reshape(photo_dir, shape = PHOTO_SHAPE):
    """
    This function loads the iNaturalist photos and reshapes to 224x224x3.

    Parameters
    ----------
    photo_dir (str):
        directory name for where the iNaturalist photos were downloaded to. 

    Output
    -----------------------
    images (list):
        list of length num_photos with the reshaped images (saved as ndarray)

    """
    count = 0
    images = []
    for file in os.listdir(photo_dir):
        if file.endswith((".jpg", ".png", ".gif", ".jpeg")):
            count+=1
            img = Image.open(os.path.join(photo_dir, file)).convert("RGB")
            res = img.resize((shape[0], shape[1]))
            image = np.array(res)
            max_pixel = np.max(image)
            image_rescaled = image/max_pixel
            images.append(image_rescaled)
    if count == 0:
        raise LookupError('There are no images in the photo directory specified.')
    return images

def sort_photos(id_list, images, Yr_list, shape):
    """
    This function sorts iNaturalist photos according to month.

    Parameters
    ----------
    id_list (datafram):
        dataframe containing identification information for downloaded photos dataset. 

    images (list):
        list containing n iNaturalist photos obtained from the id_list
        
    Output 
    ----------------------
    photos (dict):
        dictionary with photos for each month (keys denote month. ie 1 = Jan, ..., 12 = Dec; 
        for second year, Jan starts with 13 )
    """
    id_list['date'] = pd.to_datetime(id_list['date'])
    indices = []
    sorted_photos = {}
    for yr in Yr_list:
        df_year = id_list[id_list['date'].dt.year == yr].sort_values(by ='date')
        for mth in range(1,13):
            date_label = pd.to_datetime(f'{yr}-{mth}')
            df_mth = df_year[df_year['date'].dt.month == mth].sort_values(by ='date')
            indices.append(np.array(df_mth.index))

    photos = {}
    images = np.array(images).copy()
    for k, index in enumerate(indices):
        if len(index) == 0:
            photos[f'{k+1}'] = np.zeros((3, shape[0], shape[1]))

        else:
            photo_subset = images[index]
            photos[f'{k+1}'] = photo_subset
    return photos


def data_load(latitude_range, longitude_range, Yr_list, max_pages=5, 
              shape = PHOTO_SHAPE, data_dir = None, val_months = [7], test_months = [3], 
              batch_size = 10):
    """
    This function loads the iNaturalist photos and the precipitation data 
    for the region and dates selected. It reshapes the dataset using a spline to match the 
    correct dimensions. 
    
    Parameters
    ----------
    latitude_range (list or ndarray): 
        list of two int or floats latitude bounds for observations.

    longitude_range (list or ndarray):
        list of two int or floats longitute bounds for observations. 

    Yr_list (list or ndarray):
        list of years for included observations.
    
    max_pages (int):
        Maximum number of pages to retrieve. Default is 5.
    
    shape (list or ndarray):
        Dimensions to resize the photos. Default is [224, 224].

    data_dir : string of the path to the directory the user wants to store their data at
                if no data_dir is inputed then defaults to saving in the /data/photos folder

    Output
    ------------------
    images (list):
        List of resized and normalized photos stored as ndarrays.

    photo_dir (str):
        Directory where the downloaded photos are saved.

    time_ind (ndarray):
        Indices of observations sorted by date.
    
    """
    #------------- Obtain the iNaturalist Photos -----------------
    id_list = get_photo_id(latitude_range, longitude_range, Yr_list, max_pages = max_pages) # obtain the photo id list
    photo_dir = get_photos(id_list, data_dir=data_dir) #save the images to a time-stamped directory

    # #------------- Reshape the photos to specified dimensions -----------------
    images = photo_reshape(photo_dir, shape)
    num_photo = len(images)

    #------------- Load the time of photos -----------------------
    photos = sort_photos(id_list, images, Yr_list=Yr_list, shape = shape)

    # ------------- get the precip data -----------------------
    area = [max(latitude_range), min(longitude_range), min(latitude_range), max(longitude_range)]
    precip_file = get_precip(Yr_list, area, data_dir=data_dir)
    ds = xr.open_dataset(precip_file)
    precip = ds['tp']
    precip_values = precip.values
    n_t, n_lat, n_long = precip_values.shape

    fig, ax = plt.subplots(1, 6, figsize = (9, 2))
    months = ['Jan', 'Mar', 'May', 'Jul', 'Sep', 'Nov' ]
    for n in range(6):
        im = ax[n].imshow(precip_values[n*2, :, :], vmin = np.min(precip_values), vmax = np.max(precip_values))
        ax[n].set_title(f'{months[n]}')
    plt.tight_layout()

    fig.colorbar(im, ax=ax,shrink = 0.5, label="Precip. Monthly Ave")
    plt.savefig('results/precip.png', dpi = 250, transparent = True)
    plt.show()
    # # ------------- get the soil moisture data -----------------------
    soil = load_arm()
    soil['month'] = pd.to_datetime(soil['month'])
    soil_data = np.zeros((12*len(Yr_list)))

    for k, yr in enumerate(Yr_list):
        soil_year = soil[soil['month'].dt.year == yr].sort_values(by = 'month')
        soil_data[k*12:(k+1)*12] = soil_year['soil_moisture']
    plt.figure(figsize = (7, 2))
    plt.plot(soil_data, 'o-', color = 'cadetblue', linewidth = 3)
    plt.ylabel('Soil Moisture')
    plt.xticks(np.arange(12), ['Jan', 'Feb', 'Mar','Apr', 'May','Jun', 'Jul','Aug', 'Sep','Oct', 'Nov', 'Dec' ])
    plt.tight_layout()
    plt.savefig('results/soil.png', transparent = True, dpi = 250)
    plt.show()
    # ------------- package data for kernel regression ---------------------------
    # kernel ridge requires data in the form (n_samples, n_features) and output of the form (n_samples)
    # process the input
    kernel_data = {}
    X_data = precip_values.reshape(12*len(Yr_list), -1)  # n_samples: number of months, n_features: number of coordinate points (flattened)
    all_months = np.arange(1, 12*len(Yr_list)+1) #list out the months (not by index)
    train_months = np.delete(all_months, test_months) - 1 #remove the test months and subtract by 1 to go back to indices
    kernel_data['X_data'] = X_data
    kernel_data['all_months'] = all_months
    kernel_data['train_months'] = train_months 
    kernel_data['test_months'] = test_months

    sc_X = StandardScaler()
    X_train = X_data[train_months, :]
    kernel_data['X_train'] = sc_X.fit_transform(X_train)
    X_test = X_data[test_months, :]
    kernel_data['X_test'] = sc_X.transform(X_test)

    #process the output
    sc_Y = StandardScaler()
    Y_data = soil_data
    kernel_data['Y_data'] = Y_data
    Y_train = Y_data[train_months]
    kernel_data['Y_train'] = sc_Y.fit_transform(Y_train.reshape(-1,1))
    Y_test = Y_data[test_months]
    kernel_data['Y_test'] = sc_Y.transform(Y_test.reshape(-1,1))

    kernel_data['X_scaler'] = sc_X
    kernel_data['Y_scaler'] = sc_Y

    # ------------- package data for CNN Model ---------------------------
    ## for a CNN we commonly use datasets with dimensions (batch_size, channels, height, width)
    Xdata = np.zeros((num_photo, 3, shape[0], shape[1]))
    Xkey = np.zeros(num_photo)
    Ydata = np.zeros((num_photo))

    count = 0
    for mt in all_months:
        images = photos[f'{mt}']
        if np.linalg.norm(images[0]) <=1e-6:
            print(f'No images for Month {mt}')
        else:
            num_i = len(images)
            for z in range(num_i):
                Xdata[count] = images[z].reshape(3, 224, 224)
                Xkey[count] = mt
                Ydata[count] = soil_data[mt-1]
                count+=1

    ## split the data into train and test (later expand to validation)
    cnn_data = {}
    sc = StandardScaler()
    train_ind = np.where(np.isin(Xkey, train_months+1))[0]
    cnn_data['X_train'] = torch.tensor(Xdata[train_ind, :, :,:], dtype=torch.float32)
    cnn_data['Y_train'] = torch.tensor(sc.fit_transform(Ydata[train_ind].reshape(-1,1)),  dtype=torch.float32)
    cnn_data['keys_train'] = Xkey[train_ind]

    test_ind = np.where(np.isin(Xkey, test_months))[0]
    cnn_data['X_test'] = torch.tensor(Xdata[test_ind, :, :, :],  dtype=torch.float32)
    cnn_data['Y_test'] = torch.tensor(sc.transform(Ydata[test_ind].reshape(-1,1)),  dtype=torch.float32)
    cnn_data['keys_test'] = Xkey[test_ind]

    cnn_data['n_train'] = len(train_ind)
    cnn_data['n_test'] = len(test_ind)
    cnn_data['sc'] = sc
    cnn_data['all_months'] = all_months
    cnn_data['train_months'] = train_months 
    cnn_data['test_months'] = test_months   
    cnn_data['gt'] = soil_data 
    
    return kernel_data, cnn_data

    
    return photos, precip_values, soil_data, photo_dir


# if __name__ == "__main__":
#     lat_range = [29.02,29.07]
#     long_range = [-100,-95]
#     Yr = [2024]
#     data_load(latitude_range=lat_range, longitude_range=long_range, Yr_list=Yr, max_pages=1)


## just run python src/iswin/data_loader.py from home dir in terminal to test the above
# lat_range = [36,37]
# long_range = [-98,-97]
# Yr = [2024]
# data_load(latitude_range=lat_range, longitude_range = long_range,Yr_list=Yr, max_pages = 1)
