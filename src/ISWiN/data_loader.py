import os
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
import xarray as xr
from PIL import Image
from sklearn.preprocessing import StandardScaler

from ISWiN.download_arm_data import load_arm
from ISWiN.download_photos import get_photos
from ISWiN.download_precip import get_precip
from ISWiN.get_photo_id import get_photo_id

PHOTO_SHAPE = [224, 224]

def reshape_photo(photo_dir, shape=PHOTO_SHAPE):
    """Reshape photos to designated shape.

    Load iNaturalist photos, resize them to the specified shape, 
    and rescale their pixel values to between 0 and 1.

    Parameters
    ----------
    photo_dir: str
        Directory containing the downloaded photos. 
    shape: array_like
        Defaults to PHOTO_SHAPE (224x224). 
        Two-dimensional array specifying dimensions of photos.
        
    Returns
    -------
    images: array_like
        list of length num_photos with the reshaped images (individual images saved as ndarray)
    
    Raises
    ------
    LookupError
        Error raised when `photo_dir` does not contain images.
    """
    count = 0
    images = []
    if shape[0]<=0 or shape[1]<=0:
        raise ValueError('The dimensions of the photograph must be positive.')
    for file in os.listdir(photo_dir):
        if file.endswith((".jpg", ".png", ".gif", ".jpeg")):
            count += 1
            img = Image.open(os.path.join(photo_dir, file)).convert("RGB")
            res = img.resize((shape[0], shape[1]))
            image = np.array(res)
            max_pixel = np.max(image)
            image_rescaled = image / max_pixel
            images.append(image_rescaled)
    if count == 0:
        raise LookupError('There are no images in the photo directory specified.')
    return images


def sort_photos(id_list, images, Yr_list, shape= PHOTO_SHAPE):
    """Sort iNaturalist photos according to month.

    Construct a dictionary containing iNaturalist photos organized by months.

    Parameters
    ----------
    id_list: dataframe
        Dataframe containing identification information for the downloaded photos. 
    images: array_like
        List containing (num_photos) iNaturalist photos obtained from the id_list.
        output of the function `reshape_photo`
    Yr_list: list
        List of years of interest.
    shape: array_like
        Defaults to PHOTO_SHAPE (224x224). 
        Two-dimensional array specifying dimensions of photos. 

    Returns 
    -------
    photos (dict):
        dictionary with photos for each month 
        (keys denote month. ie 1 = Jan, ..., 12 = Dec; 
        for second year, Jan starts with 13 )
    """
    id_list['date'] = pd.to_datetime(id_list['date'])
    indices = []
    for yr in Yr_list:
        df_year = id_list[id_list['date'].dt.year == yr].sort_values(by ='date')
        for mth in range(1,13):
            df_mth = df_year[df_year['date'].dt.month == mth].sort_values(by ='date')
            indices.append(np.array(df_mth.index))

    photos = {}
    images = np.array(images).copy()
    for k, index in enumerate(indices):
        if len(index) == 0:
            photos[f'{k+1}'] = np.zeros((3, shape[0], shape[1]))
            warnings.warn('The dataset contains no photos for this month', UserWarning)
        else:
            photo_subset = images[index]
            photos[f'{k+1}'] = photo_subset
    return photos


def load_data(latitude_range, longitude_range, Yr_list, max_pages=5, 
              shape = PHOTO_SHAPE, data_photo = False, data_dir = None, test_months = None):
    """Load the datasets and format for model training.

    Load the iNaturalist photos, precipitation data, and soil moisture for
    specified region (`latitude_range` and `longitude_range`) and 
    specified years (`Yr_list`).
    Reformats data for model training. 
    
    Parameters
    ----------
    latitude_range: array_like
        List of two ints or floats specifying latitude bounds for observations.
        South of equator denoted with negative values.
    longitude_range: array_like
        List of two int or floats specifying longitute bounds for observations. 
        West of prime meridian denoted with negative values
    Yr_list: array_like
        list of years for included observations.
    max_pages: int
        Maximum number of pages to retrieve from iNaturalist. 
        Default is 5.  
    shape: array_like
        Dimensions to resize the photos. 
        Default is [224, 224].
    data_photo: bool
        Generate and save photos of precipitation and soil moisture if True.
        Defaults to False.
    data_dir: str
        Optional. Path to the directory the user wants to store their data at.
        If no data_dir is inputed then defaults to saving in the /data/photos folder.
    test_months: array_like
        Optional. Array specifying months to withold in test set.
        If None, defaults to [7] (March).

    Returns
    -------
    kernel_data: dict
        Dictionary containing datasets formatted for kernel regression, scalers, 
        and monthly splits for train and test datasets.
        Xdata - monthly averaged preciptation scaled via StandardScaler
        Ydata - monthly averaged soil moisture scaled via Standard Scaler

    cnn_data: dict
        Dictionary containing datasets formatted for CNN model, scalers, 
        and monthly splits for train and test datasets.
        Xdata - scaled and reshaped iNaturalist photos with corresponding monthly keys
        Ydata - monthly averaged soil moisture scaled via Standard Scaler

    precip.png: fig
        Figure of monthly precipitation saved to results/precip.png 
    
    soil.png: fig
        Figure of averaged monthly soil water content saved to results/soil.png
    
    """
    if test_months is None:
        test_months = [7]
    
    #------------- Obtain the iNaturalist Photos -----------------
    id_list = get_photo_id(latitude_range, longitude_range, Yr_list, max_pages = max_pages) # obtain the photo id list
    photo_dir = get_photos(id_list, data_dir=data_dir) #save the images to a time-stamped directory

    # #------------- Reshape the photos to specified dimensions -----------------
    images = reshape_photo(photo_dir, shape)
    num_photo = len(images)

    #------------- Load the time of photos -----------------------
    photos = sort_photos(id_list, images, Yr_list=Yr_list, shape = shape)

    # ------------- get the precip data -----------------------
    area = [max(latitude_range), min(longitude_range), min(latitude_range), max(longitude_range)]
    precip_file = get_precip(Yr_list, area, data_dir=data_dir)
    ds = xr.open_dataset(precip_file)
    precip = ds['tp']
    precip_values = precip.values

    # Plot the precipitation data and save to results/
    if data_photo is True:
        fig, ax = plt.subplots(1, 6, figsize = (9, 2))
        months = ['Jan', 'Mar', 'May', 'Jul', 'Sep', 'Nov' ]
        for n in range(6):
            im = ax[n].imshow(precip_values[n*2, :, :], vmin = np.min(precip_values), vmax = np.max(precip_values))
            ax[n].set_title(f'{months[n]}')
        plt.tight_layout()
        fig.colorbar(im, ax=ax,shrink = 0.5, label="Precip. Monthly Ave")
        try: 
            os.mkdir('results/')
        except FileExistsError:
            print('results folder already exists.')
        plt.savefig('results/precip.png', dpi = 250, transparent = True)
        plt.show()

    # ------------- get the soil moisture data -----------------------
    soil = load_arm()
    soil['month'] = pd.to_datetime(soil['month'])
    soil_data = np.zeros(12*len(Yr_list))

    for k, yr in enumerate(Yr_list):
        soil_year = soil[soil['month'].dt.year == yr].sort_values(by = 'month')
        soil_data[k*12:(k+1)*12] = soil_year['soil_moisture']
    # plot the soil data and save to results/
    if data_photo is True:
        plt.figure(figsize = (7, 2))
        plt.plot(soil_data, 'o-', color = 'cadetblue', linewidth = 3)
        plt.ylabel('Soil Moisture')
        plt.xticks(np.arange(12 * len(Yr_list)), ['Jan', 'Feb', 'Mar', 'Apr', 'May','Jun', 'Jul','Aug', 'Sep','Oct', 'Nov', 'Dec' ] * len(Yr_list))
        plt.tight_layout()
        plt.savefig('results/soil.png', transparent = True, dpi = 250)
        plt.show()
    # ------------- package data for kernel regression ---------------------------
    # kernel ridge requires data in the form (n_samples, n_features) and output of the form (n_samples)
    
    # process the input
    kernel_data = {}
    X_data = precip_values.reshape(12*len(Yr_list), -1)  # n_samples: number of months, n_features: number of coordinate points (flattened)
    all_months = np.arange(12*len(Yr_list)) #list out the months (not by index)
    test_aligned = np.array(test_months)-1
    train_months = np.delete(all_months, test_aligned)  #remove the test months 
    kernel_data['X_data'] = X_data
    kernel_data['all_months'] = all_months
    kernel_data['train_months'] = train_months 
    kernel_data['test_months'] = np.array(test_months)-1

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
    Ydata = np.zeros(num_photo)

    count = 0
    for mt in all_months:
        images = photos[f'{mt+1}']
        if np.linalg.norm(images) <=1e-6:
            print(f'No images for Month {mt+1}')
        else:
            num_i = len(images)
            for z in range(num_i):
                Xdata[count] = images[z].reshape(3, 224, 224)
                Xkey[count] = mt
                Ydata[count] = soil_data[mt]
                count+=1

    ## split the data into train and test (later expand to validation)
    cnn_data = {}
    sc = StandardScaler()
    train_ind = np.where(np.isin(Xkey, train_months))[0]

    cnn_data['X_train'] = torch.tensor(Xdata[train_ind, :, :,:], dtype=torch.float32)
    cnn_data['Y_train'] = torch.tensor(sc.fit_transform(Ydata[train_ind].reshape(-1,1)),  dtype=torch.float32)
    cnn_data['keys_train'] = Xkey[train_ind]
    test_ind = np.where(np.isin(Xkey, test_aligned))[0]
    cnn_data['X_test'] = torch.tensor(Xdata[test_ind, :, :, :],  dtype=torch.float32)
    cnn_data['Y_test'] = torch.tensor(sc.transform(Ydata[test_ind].reshape(-1,1)),  dtype=torch.float32)
    cnn_data['keys_test'] = Xkey[test_ind]

    cnn_data['n_train'] = len(train_ind)
    cnn_data['n_test'] = len(test_ind)
    cnn_data['sc'] = sc
    cnn_data['all_months'] = all_months
    cnn_data['train_months'] = train_months 
    cnn_data['test_months'] = test_aligned   
    cnn_data['gt'] = soil_data 
    
    return kernel_data, cnn_data
