# Izvrsava se pre nego sto se PyTorch ucita. Vazi samo za ComfyUI, ne menja Windows. Bez ovoga ~10 GB graficke memorije stoji zauzeto a prazno (27. dec).
import os
if "WAN_PRIGUSENJE" not in os.environ:
    os.environ["PYTORCH_NO_HIP_MEMORY_CACHING"] = "1"; os.environ["PYTORCH_NO_CUDA_MEMORY_CACHING"] = "1"
