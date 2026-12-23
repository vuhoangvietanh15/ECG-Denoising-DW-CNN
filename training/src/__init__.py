import os
import sys
import glob
import ctypes

# Preload NVIDIA CUDA & cuDNN shared libraries
try:
    _site_pkgs = os.path.dirname(os.path.dirname(ctypes.__file__))
    for _lib in sorted(glob.glob(os.path.join(_site_pkgs, "nvidia", "*", "lib", "*.so*"))):
        try:
            ctypes.CDLL(_lib, mode=ctypes.RTLD_GLOBAL)
        except Exception:
            pass
except Exception:
    pass

import tensorflow as tf

# Enable GPU memory growth before config or models are initialized
try:
    _gpus = tf.config.list_physical_devices('GPU')
    for _gpu in _gpus:
        tf.config.experimental.set_memory_growth(_gpu, True)
except Exception:
    pass

from . import config