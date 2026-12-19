
"""Train kernel regression model to predict soil moisture from precipitation."""

import os

import matplotlib.pyplot as plt
import numpy as np
from sklearn.kernel_ridge import KernelRidge
from sklearn.model_selection import GridSearchCV

from ISWiN.data_loader import load_data


def kernel_regression(kernel_data, latitude_range, longitude_range, Yr_list):
    """
    Predicts the soil moisture content for the traina and test dataset via kernel ridge regression.
    
    Parameters
    ----------
    kernel_data: dict
        dictionary output from the load_data function containing the scaled train and test datasets. 
    latitude_range: array_like
            list of two int or floats latitude bounds for observations.
    longitude_range: array_like
        list of two int or floats longitute bounds for observations. 
    Yr_list: array_like
        list of years for included observations.
    
    Returns
    -------
    train_pred_scaled: array_like
        predicted training soil moisture levels  
    test_pred_scaled: array_like
        predicted testing soil moisture levels
    save_dir: str
        path to saved figure
    """
    # --------------------- Use the training data to train the KRR ---------------------
    param_grid = {
        "alpha": [1e-9, 1e-8, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3],
        "kernel": ["rbf", "poly"],
        "gamma": [1e-3, 0.01, 0.05, 0.1, 0.2],
        "degree": [2, 3, 4],
        "coef0": [0, 1]
    }

    krr = KernelRidge()
    grid = GridSearchCV(
            estimator=krr,
            param_grid=param_grid,
            cv=3,
            verbose=0,
        )

    grid.fit(kernel_data['X_train'], kernel_data['Y_train'])
    
    # --------------------- Predict the training the test datasets ---------------------

    train_pred = grid.predict(kernel_data['X_train'])
    test_pred = grid.predict(kernel_data['X_test'])

    # --------------------- Plotting the Data and Save the Results ---------------------
    months = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12']
    months_extd = months * int(len(kernel_data['Y_data'])/12)
    train_pred_scaled = kernel_data['Y_scaler'].inverse_transform(train_pred)
    test_pred_scaled = kernel_data['Y_scaler'].inverse_transform(test_pred)
    try: 
        os.mkdir('results/')
        np.save(f'results/lat-{latitude_range}_long-{longitude_range}_year-{Yr_list}_kernel_train.npy', train_pred_scaled)
        np.save(f'results/lat-{latitude_range}_long-{longitude_range}_year-{Yr_list}_month-{kernel_data['test_months']}_kernel_test.npy',
                test_pred_scaled)
    except FileExistsError:
        np.save(f'results/lat-{latitude_range}_long-{longitude_range}_year-{Yr_list}_kernel_train.npy', train_pred_scaled)
        np.save(f'results/lat-{latitude_range}_long-{longitude_range}_year-{Yr_list}_month-{kernel_data['test_months']}_kernel_test.npy',
                test_pred_scaled)

    plt.figure(figsize = (len(Yr_list)*4,4))
    plt.plot(kernel_data['all_months']-1, kernel_data['Y_data'], 'o--', color = 'grey', alpha = 0.75, zorder = 1, label = 'Train GT')
    plt.scatter(kernel_data['train_months'], train_pred_scaled,  color = 'purple', zorder = 2, label = 'Train Predictions')
    plt.scatter(kernel_data['test_months'], test_pred_scaled, color = 'green', marker = 's', zorder = 3, label = 'Test Predictions')
    plt.legend()
    plt.xticks(np.arange(len(kernel_data['Y_data'])), months_extd)
    plt.xlabel(f'Month {Yr_list}')
    plt.ylabel('Soil Water Content (monthly ave)')
    plt.title('Predicting Soil Water Content from Precipitation levels ')
    save_dir = f'results/lat-{latitude_range}_long-{longitude_range}_year-{Yr_list}_kernel.png'
    plt.savefig(save_dir, dpi = 300, transparent = True)
    plt.show()

    print('Model Finished Running.')
    print('Results saved to results/.')
    return train_pred_scaled, test_pred_scaled, save_dir


if __name__ == "__main__":
    lat_range = [36,37]
    long_range = [-98,-97]
    Yr = [2023, 2024]
    kernel_data, cnn_data = load_data(latitude_range=lat_range, longitude_range=long_range, Yr_list=Yr, 
                                      data_photo = False, max_pages = 1, test_months=[3, 7, 21])
    kernel_regression(kernel_data = kernel_data, latitude_range=lat_range, longitude_range=long_range, Yr_list = Yr)