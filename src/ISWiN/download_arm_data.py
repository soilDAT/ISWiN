# TODO 
# file to make functions for downloading and arranging ARM soil moisture data

import act-atmos

# TODO figure out login/key for arm data

# i think we can just use act.discovery.download_arm_data(username, token, ...)
# need to decide which facility to take data from... (sgpstampE11.b1, sgpstampE12.b1, ... )


# check units (convert to percent if needed)


# def download_arm(..., data_dir=None):
#   download files from web to data_dir
# 
# def load_arm(data_dir)
#   load file data into dataframe 