import sys
import time
from pathlib import Path

import soundfile as sf

motor, text_path, output, reference, description, language = sys.argv[1:]
text = Path(text_path).read_text(encoding="utf-8").strip()
if not text:
    raise SystemExit("Metin dosyası boş")
start = time.perf_counter()
if motor == "voxcpm":
    from mlx_audio.tts.utils import load_model
    import numpy as np

    model = load_model("mlx-community/VoxCPM2-8bit")
    chunks = list(model.generate(text=text, instruct=description or None, ref_audio=reference or None))
    if not chunks:
        raise RuntimeError("VoxCPM2 ses üretmedi")
    audio = np.concatenate([np.asarray(chunk.audio).reshape(-1) for chunk in chunks])
    rate = model.sample_rate
elif motor == "chatterbox":
    if reference:
        from mlx_audio.tts.utils import load_model
        import numpy as np

        model = load_model("mlx-community/chatterbox-multilingual-v3")
        chunks = list(model.generate(text=text, ref_audio=reference, lang_code=language))
        if not chunks:
            raise RuntimeError("Chatterbox ses üretmedi")
        audio = np.concatenate([np.asarray(chunk.audio).reshape(-1) for chunk in chunks])
        rate = model.sample_rate
    else:
        import torch
        import perth
        if perth.PerthImplicitWatermarker is None:
            perth.PerthImplicitWatermarker = perth.DummyWatermarker
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS

        device = "mps" if torch.backends.mps.is_available() else "cpu"
        original_load = torch.load
        def patched_load(*args, **kwargs):
            kwargs.setdefault("map_location", device)
            return original_load(*args, **kwargs)
        torch.load = patched_load
        model = ChatterboxMultilingualTTS.from_pretrained(device=device)
        audio = model.generate(text, language_id=language).squeeze().cpu().numpy()
        rate = model.sr
else:
    raise SystemExit("Bilinmeyen motor")
sf.write(output, audio, rate)
print(f"{motor}: {output} | {len(audio)/rate:.2f} sn ses | {time.perf_counter()-start:.2f} sn işlem")
