
"""Get photo IDs for a subset of the open iNaturalist dataset according to latitude, longitude, and time period of interest.

Module contains the get_photo_id function which takes in the spatial and 
temporal range to subset over, and returns a pandas array containing 
observation id number, photo id number, and photo file extension
"""

import numpy as np
import pandas as pd
from pyinaturalist import *


def get_photo_id(latitude_range,longitude_range,Yr_list, max_pages = 100):
    """Get identification information for iNaturalist photos.

    Get IDs for a subset of the open iNaturalist dataset according to
    latitude, longitude, and time period of interest.
    Takes in the spatial and temporal range to subset over, and returns a
    pandas array containing observation id number, photo id number, and photo file extension.

    Parameters
    ----------
    latitude_range : array_like
        List of two int or floats.
        Latitude bounds for observations.
    longitude_range : array_like
        List of two int or floats
        Longitude bounds for observations.
    Yr_list : array_like
        List of int or floats
        List of years for included observations
    max_pages : int
        Maximum number of pages to retrieve. Default is 100

    Returns
    -------
    id_list : np.array
        Data array containing the following metadata (columns):
            - obs_id : observation ID
            - photo_id : photo ID
            - extension : photo file extension (e.g. .jpg)
    """
    if len(latitude_range) != 2:
        raise ValueError("Latitude bounds must be two increasing values")
    else:
        pass
    if latitude_range[1] <= latitude_range[0]:
        raise ValueError("Latitude bounds must be two increasing values")

    if len(longitude_range) != 2:
        raise ValueError("Longitude bounds must be two increasing values")
    else:
        pass
    if longitude_range[1] <= longitude_range[0]:
        raise ValueError("Longitude bounds must be two increasing values")
    
    if max_pages < 1:
        raise ValueError("Number of pages must be greater than 0")

    # # these are example placeholder values for each input
    # latitude_range = [30,31]
    # longitude_range = [-100, -99]
    # Yr_list = [2011,2012]

    # make sure latitude is two increasing values

    # make sure longitude is two increasing values

    # make sure Yr_list is non zero

    #make sure max_pages is greater than zero


    # query a response of just observation IDs to get a count of observations in our lat,lon,time range.
    response = get_observations(
        nelat= latitude_range[1],
        nelng= longitude_range[1],
        swlat= latitude_range[0],
        swlng= longitude_range[0],
        year=Yr_list,
        photo_license=['CC0','CC-BY-NC'],
        iconic_taxa = 'Plantae',
        only_id = 1,
        per_page = 50) 

    result_num = response["total_results"]
    num_page = int(np.ceil(result_num / 50)) # get total number of pages

    print('fetched observations. total number: ' + str(result_num))

    # make an array that collects all the IDs.
    id_list = pd.DataFrame(columns = ['obs_id','photo_id','extension', 'date', 'location'])

    print('putting photo IDs into list...')

    # query full response of observations.
    for i in range(min(num_page, max_pages)):
        if i == (max_pages-1):
            print('Reached maximum number of pages. Results will truncate here.')
        response = get_observations(
        nelat= latitude_range[1],
        nelng= longitude_range[1],
        swlat= latitude_range[0],
        swlng= longitude_range[0],
        year=Yr_list,
        photo_license=['CC0','CC-BY-NC'],
        iconic_taxa = 'Plantae',
        per_page = 50,
        page = i+1) 

        myobs = Observation.from_json_list(response) # convert into pyinaturalist "observation" object
        
        n_obs = int(result_num - 50*(i))
        n_obs = min(n_obs, 50)

        for j in range(n_obs):
            id_list.loc[50*i + j] = [myobs[j].id, myobs[j].photos[0].id, myobs[j].photos[0].url.rsplit('.',1)[-1], myobs[j].observed_on, myobs[j].place_guess]
            # assigns next row of id_list to obs_id, photo_id, photo file extension, date, and location
        print('page ' + str(i+1) + ' done.')


    id_list['date'] = pd.to_datetime(id_list['date'], utc=True) # fixing the dates to be in one time zone (needed for sort function in data_loader)

    return(id_list)
