"""Wan 2.2 I2V 14B (first frame = last frame -> seamless loop) for ComfyUI, API format. Usage: make_workflows.py OUTDIR"""
import json, sys, os
POS = ("Locked-off static camera on a tripod, the framing never changes. An outdoor dinner table on a Tuscan terrace at dusk. "
       "The three candle flames flicker and sway gently in a light evening breeze, their warm glow softly pulsing on the white roses, the glasses and the linen. "
       "The rose petals, jasmine sprigs and the grass behind the table tremble very slightly. The sky, the villa, the hills, the table and the linen stay still. "
       "Calm, natural, realistic film footage. No people.")
NEG = ("camera movement, zoom, pan, shaking, people, hands, text, letters, smoke, fire spreading, candles melting, objects moving, morphing, flickering exposure, "
       "color shift, overexposed, blurry details, low quality, jpeg artifacts, deformed, extra candles")
def wf(w, h, n, seed, name):
    u, l = "wan2.2_i2v_%s_noise_14B_fp8_scaled.safetensors", "wan2.2_i2v_lightx2v_4steps_lora_v1_%s_noise.safetensors"
    N = lambda t, **i: {"class_type": t, "inputs": i}
    return {
      "1": N("UNETLoader", unet_name=u % "high", weight_dtype="default"), "2": N("UNETLoader", unet_name=u % "low", weight_dtype="default"),
      "3": N("LoraLoaderModelOnly", model=["1",0], lora_name=l % "high", strength_model=1.0),
      "4": N("LoraLoaderModelOnly", model=["2",0], lora_name=l % "low", strength_model=1.0),
      "5": N("ModelSamplingSD3", model=["3",0], shift=5.0), "6": N("ModelSamplingSD3", model=["4",0], shift=5.0),
      "7": N("CLIPLoader", clip_name="umt5_xxl_fp8_e4m3fn_scaled.safetensors", type="wan", device="default"),
      "8": N("CLIPTextEncode", clip=["7",0], text=POS), "9": N("CLIPTextEncode", clip=["7",0], text=NEG),
      "10": N("VAELoader", vae_name="wan_2.1_vae.safetensors"),
      "11": N("LoadImage", image="wedding1-scena-960x1664.png"),
      "12": N("ImageScale", image=["11",0], upscale_method="lanczos", width=w, height=h, crop="center"),
      "13": N("WanFirstLastFrameToVideo", positive=["8",0], negative=["9",0], vae=["10",0], width=w, height=h, length=n, batch_size=1,
              start_image=["12",0], end_image=["12",0]),
      "14": N("KSamplerAdvanced", model=["5",0], add_noise="enable", noise_seed=seed, steps=4, cfg=1.0, sampler_name="euler", scheduler="simple",
              positive=["13",0], negative=["13",1], latent_image=["13",2], start_at_step=0, end_at_step=2, return_with_leftover_noise="enable"),
      "15": N("KSamplerAdvanced", model=["6",0], add_noise="disable", noise_seed=seed, steps=4, cfg=1.0, sampler_name="euler", scheduler="simple",
              positive=["13",0], negative=["13",1], latent_image=["14",0], start_at_step=2, end_at_step=10000, return_with_leftover_noise="disable"),
      "16": N("VAEDecodeTiled", samples=["15",0], vae=["10",0], tile_size=256, overlap=64, temporal_size=64, temporal_overlap=8),
      "17": N("CreateVideo", images=["16",0], fps=16.0), "18": N("SaveVideo", video=["17",0], filename_prefix="wedding1/"+name, format="mp4", codec="h264"),
    }
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name, a in {"svece-1-proba-snage": (480,832,33), "svece-2-proba": (480,832,81), "svece-3-konacno": (720,1248,81)}.items():
        json.dump(wf(*a, 271226, name), open(f"{out}/{name}.json","w"), indent=1)
