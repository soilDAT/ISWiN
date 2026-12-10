import numpy as np
import torch 
import matplotlib.pyplot as plt
import iswin
from iswin.download_photos import *
from iswin.download_precip import *
from PIL import Image #TO-DO: need to add to conda env (pillow)
from iswin.get_photo_id import *

"""NOTE: Below, I've listed the important components for this file:
1) load the datasets into torch tensors with correct input shapes
2) split the data into train, val, and test sets. 
3) normalize the data
"""



def data_reshape(latitude_range, longitude_range, Yr_list, max_pages=5):
    """
    This function loads the iNaturalist photos and the precipitation data 
    for the region and dates selected. It reshapes the dataset using a spline to match the 
    correct dimensions. 
    
    Parameters
    ------------------
    latitude_range (list or ndarray): 
        list of two int or floats latitude bounds for observations.

    longitude_range (list or ndarray):
        list of two int or floats longitute bounds for observations. 

    Yr_list (list or ndarray):
        list of years for included observations

    Output
    ------------------
    
    """
    #------------- Obtain the iNaturalist Photos -----------------
    # obtain the photo id list
    id_list = get_photo_id(latitude_range, longitude_range, Yr_list, max_pages = max_pages)
    #save the images to a time-stamped directory
    photo_dir = get_photos(id_list)
    try:
        os.mkdir(os.path.join(photo_dir, 'scaled'))
        save_dir = os.path.join(photo_dir, 'scaled')
    except:
        print('save dir already exists')
        save_dir = os.path.join(photo_dir, 'scaled')
    count = 0
    images = []
    for file in os.listdir(photo_dir):
        if file.endswith(".jpg") or file.endswith(".png") or file.endswith(".gif") or file.endswith(".jpeg"):
            count+=1
            img = Image.open(os.path.join(photo_dir, file))
            res = img.resize((224,224))
            image = np.array(res)
            max_pixel = np.max(image)
            image_rescaled = image/max_pixel
            images.append(image_rescaled)


    return images, photo_dir, save_dir


lat_range = [29,30]
long_range = [-100,-99]
Yr = [2024]
data_reshape(latitude_range=lat_range, longitude_range=long_range, Yr_list=Yr, max_pages=2)


# ## just run python src/iswin/data_loader.py from home dir in terminal to test the above
# data_reshape([0,1], [0,1], [2025])