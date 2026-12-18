import os

import pandas as pd
import pytest

from ISWiN.download_precip import get_precip

def test_smoke(tmp_path):
    """
    author: lilaperkins
    reviewer: amysrude
    category: smoke test.

    calls get_precip on a single known photo 
    passes if function runs without errors
    """
    get_precip(data_dir=str(tmp_path))