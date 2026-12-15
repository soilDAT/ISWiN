import os

import numpy as np
from PIL import Image  #TO-DO: need to add to conda env (pillow)
import zipfile # don't need to add to conda env bc requires no external installations
import xarray as xr #TODO add this to conda env ALSO NEED netCDF4 (for some reason pip failed for this so i needed to use conda)
import matplotlib.pyplot as plt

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
            img = Image.open(os.path.join(photo_dir, file))
            res = img.resize((shape[0], shape[1]))
            image = np.array(res)
            max_pixel = np.max(image)
            image_rescaled = image/max_pixel
            images.append(image_rescaled)
    if count == 0:
        raise LookupError('There are no images in the photo directory specified.')
    return images

def sort_time(id_list):
    """
    This function sorts the indices according to the dates of the photos.

    Parameters
    ----------
    id_list (datafram):
        dataframe containing identification information for downloaded photos dataset. 

    Output
    -----------------------
    time_arr (ndarray):
        list of indices corresponding to chronological timestamps

    """
    dates_df = id_list['date']
    dates_sorted = dates_df.sort_values()
    print('sorted',dates_sorted)
    indices = np.array(dates_sorted.index)

    return indices


def precip_unzip(precip_file, dest_folder):
    """
    This function unzips the saved precipitation files and loads them into lists organized by month.

    Parameters
    ----------
    precip_file (str):
        zipped folder containing the precipitation data

    dest_folder (str):
        folder dir specifying location for unzipped .nc4 precipitation files
        
    Output
    -----------------------
    precip_array (list):
        list of length 12 (month) containing monthly averages of precip data
    
    dimensions (list):
        list of length 12 (month) containing dimensions [n_lat, n_long] of the precipitation data

    """
    with zipfile.ZipFile(precip_file, 'r') as zip_ref:
        zip_ref.extractall(dest_folder)

    #open and inspect the nc4 files
    precip_array = []
    dimensions = []
    for k, file in enumerate(os.listdir(dest_folder)):
            if file.endswith((".nc4")): 
                ds = xr.open_dataset(os.path.join(dest_folder,file))
                precip = ds['sat_gauge_precip']
                precip_vals = precip.values
                n_t, n_long, n_lat = precip_vals.shape
                precip_array.append(precip_vals.reshape(n_long, n_lat))
                dimensions.append([n_long, n_lat])
    return precip_array, dimensions




def data_load(latitude_range, longitude_range, Yr_list, max_pages=5, shape = PHOTO_SHAPE, data_dir = None):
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
    # id_list = get_photo_id(latitude_range, longitude_range, Yr_list, max_pages = max_pages) # obtain the photo id list
    # photo_dir = get_photos(id_list, data_dir=data_dir) #save the images to a time-stamped directory

    # #------------- Reshape the photos to specified dimensions -----------------
    # images = photo_reshape(photo_dir, shape)
    # print(id_list['date'])
    # #------------- Load the time of photos -----------------------
    # time_ind = sort_time(id_list)
    # print(time_ind)

    # # ------------- get the precip data -----------------------
    # area = [max(latitude_range), min(longitude_range), min(latitude_range), max(longitude_range)]
    # precip_file = get_precip(Yr_list, area, data_dir=data_dir)
    # dest_folder = precip_file[:-4]
    # precip_array, dimensions = precip_unzip(precip_file=precip_file, dest_folder=dest_folder)

    # ------------- get the soil moisture data -----------------------
    soil = load_arm()
    print(soil)
    #------------- package data for model -----------------------
    # TODO
    
    # return images, photo_dir, time_ind


# if __name__ == "__main__":
#     lat_range = [29.02,29.07]
#     long_range = [-100,-95]
#     Yr = [2024]
#     data_load(latitude_range=lat_range, longitude_range=long_range, Yr_list=Yr, max_pages=1)


# ## just run python src/iswin/data_loader.py from home dir in terminal to test the above
lat_range = [29.0,30]
long_range = [-100,-99]
Yr = [2024]
data_load(latitude_range=lat_range, longitude_range = long_range,Yr_list=Yr, max_pages = 1)
