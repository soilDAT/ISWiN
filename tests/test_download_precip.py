
"""Tests for get_precip function."""
from ISWiN.download_precip import get_precip

def test_smoke(tmp_path):
    """Smoke Test.

    author: lilaperkins
    reviewer: amysrude
    category: smoke test.
    calls get_precip on the default years and areas 
    passes if function runs without errors
    """
    get_precip(data_dir=str(tmp_path))