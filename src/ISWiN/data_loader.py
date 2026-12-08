import numpy as np
import torch 
import matplotlib.pyplot as plt
import ISWiN
from ISWiN.download_photos import *
from ISWiN.download_precip import *
from PIL import Image #TO-DO: need to add to conda env (pillow)

"""NOTE: Below, I've listed the important components for this file:
1) load the datasets into torch tensors with correct input shapes
2) split the data into train, val, and test sets. 
3) normalize the data
"""


def data_reshape(latitude_range, longitude_range, Yr_list):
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
    # photo_dir, num_photos = get_photos()
    ## insert code to load the data from the corresponding dir 

    ######## TEST WITH THREE DOWNLOADED IMAGES ##########
    # I just want to test the code below with a random downloaded set of plants 

    photo_dir = 'src/iswin/test_data/'
    count = 0
    images = []
    for file in os.listdir(photo_dir):
        if file.endswith(".jpg") or file.endswith(".png") or file.endswith(".gif"):
            count+=1
            img = Image.open(os.path.join(photo_dir, file))
            res = img.resize((224,224))
            image = np.array(res)
            max_pixel = np.max(image)
            image_rescaled = image/max_pixel
            print('Image size:', image_rescaled.shape)
            plt.imshow(image_rescaled)
            plt.show()
            images.append(image_rescaled)

## just run python src/iswin/data_loader.py from home dir in terminal to test the above
data_reshape([0,1], [0,1], [2025])