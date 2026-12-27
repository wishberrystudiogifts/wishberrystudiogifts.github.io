"""Z-Image-Turbo jobs for ComfyUI (API format; open with Ctrl+O). Usage: stills.py komande.json OUTDIR [id ...]  -> one file per still, all its seeds in one run"""
import json, sys, os
def wf(j):
    N = lambda t, **i: {"class_type": t, "inputs": i}
    g = {"1": N("UNETLoader", unet_name="z_image_turbo_bf16.safetensors", weight_dtype="default"), "2": N("CLIPLoader", clip_name="qwen_3_4b.safetensors", type="lumina2", device="default"),
         "3": N("VAELoader", vae_name="ae.safetensors"), "4": N("ModelSamplingAuraFlow", model=["1", 0], shift=3.0), "9": N("CLIPTextEncode", clip=["2", 0], text=j["prompt"]), "5": N("WishberryOslobodi", conditioning=["9", 0]), "6": N("ConditioningZeroOut", conditioning=["5", 0]),
         "7": N("EmptySD3LatentImage", width=j["sirina"] // 16 * 16, height=j["visina"] // 16 * 16, batch_size=1)}
    for n, s in enumerate(j["seeds"]):
        a = 10 + n * 10
        g[str(a)] = N("KSampler", model=["4", 0], positive=["5", 0], negative=["6", 0], latent_image=["7", 0], seed=int(s), steps=j.get("koraka", 8), cfg=1.0, sampler_name="res_multistep", scheduler="simple", denoise=1.0)
        g[str(a + 1)] = N("VAEDecodeTiled", samples=[str(a), 0], vae=["3", 0], tile_size=512, overlap=96, temporal_size=64, temporal_overlap=8); g[str(a + 2)] = N("SaveImage", images=[str(a + 1), 0], filename_prefix="wedding1/%s-%s" % (j["id"], s))
    return g
if __name__ == "__main__":
    d = json.load(open(sys.argv[1])); os.makedirs(sys.argv[2], exist_ok=True)
    for j in d["slike"]:
        if len(sys.argv) < 4 or j["id"] in sys.argv[3:]: json.dump(wf(j), open("%s/%s.json" % (sys.argv[2], j["id"]), "w"), indent=1); print(j["id"])
