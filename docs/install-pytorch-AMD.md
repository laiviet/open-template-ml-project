# Setting up a uv Python environment with PyTorch (ROCm 7.2) + Qwen3.5-0.8B

Documents every step used to build the environment at `~/venv`, install PyTorch for
ROCm 7.2, and run a test inference with `Qwen/Qwen3.5-0.8B`.

## System used for this run

- OS: Ubuntu 22.04.5 LTS, kernel 6.8.0-136-generic
- GPU: AMD Radeon AI PRO R9700 (`gfx1201`)
- ROCm: 7.2.1, already installed at `/opt/rocm-7.2.1` (`rocminfo` confirmed the GPU agent)
- `uv`: 0.12.3 (`~/.local/bin/uv`)

> These steps assume ROCm itself (kernel driver + userspace, `rocminfo` working) is already
> installed on the host. This guide only covers the Python/uv side (PyTorch + model runtime).
> Verify with:
> ```bash
> rocminfo | grep -A2 'Marketing Name'
> ```

## 1. Create the venv with uv

```bash
uv venv ~/venv --python 3.12
```

This downloaded and pinned CPython 3.12.13 and created the virtual environment at `~/venv`.

## 2. Install PyTorch for ROCm 7.2

```bash
uv pip install --python ~/venv/bin/python \
  torch torchvision torchaudio \
  --index-url https://download.pytorch.org/whl/rocm7.2
```

Installed:

- `torch==2.13.0+rocm7.2`
- `torchvision==0.28.0+rocm7.2`
- `torchaudio==2.11.0+rocm7.2`
- `triton-rocm==3.7.1` (pulled in automatically)

The `torch` wheel alone is ~5.8 GiB, so this step takes a while on first run.

### Verify GPU detection

```bash
~/venv/bin/python -c "
import torch
print('torch version:', torch.__version__)
print('cuda available:', torch.cuda.is_available())
print('device name:', torch.cuda.get_device_name(0))
print('hip version:', torch.version.hip)
"
```

Expected output on this machine:

```
torch version: 2.13.0+rocm7.2
cuda available: True
device name: AMD Radeon AI PRO R9700
hip version: 7.2.53211
```

(PyTorch's ROCm build exposes the GPU through the `torch.cuda` API — this is normal, not a bug.)

## 3. Install transformers + runtime deps for Qwen3.5

Qwen3.5 requires the `main` branch of `transformers` (not yet in a tagged release):

```bash
uv pip install --python ~/venv/bin/python \
  "transformers @ git+https://github.com/huggingface/transformers.git@main" \
  accelerate pillow sentencepiece protobuf hf_xet
```

Installed `transformers==5.15.0.dev0` (built from git commit `fd12552`), `accelerate==1.14.0`,
plus `tokenizers`, `safetensors`, `huggingface-hub`, `hf-xet` (fast HF downloads), etc.

## 4. Test run: Qwen/Qwen3.5-0.8B

Qwen3.5 is a multimodal model, so it's loaded via `AutoModelForMultimodalLM` /
`AutoProcessor` rather than the plain causal-LM classes.

`test_qwen.py`:

```python
import torch
from transformers import AutoProcessor, AutoModelForMultimodalLM

model_id = "Qwen/Qwen3.5-0.8B"

processor = AutoProcessor.from_pretrained(model_id)
model = AutoModelForMultimodalLM.from_pretrained(
    model_id,
    dtype=torch.bfloat16,
    device_map="auto",
)

messages = [{"role": "user", "content": [{"type": "text", "text": "In one sentence, what is ROCm?"}]}]

inputs = processor.apply_chat_template(
    messages,
    add_generation_prompt=True,
    tokenize=True,
    return_dict=True,
    return_tensors="pt",
).to(model.device)

outputs = model.generate(**inputs, max_new_tokens=128)
print(processor.decode(outputs[0][inputs["input_ids"].shape[-1]:], skip_special_tokens=True))
```

Run it:

```bash
~/venv/bin/python test_qwen.py
```

First run downloads the model weights from Hugging Face (no token needed for this public
model, though setting `HF_TOKEN` gives higher rate limits). Confirmed working output on this
machine — model loaded onto the AMD GPU via `device_map="auto"` and generated text:

```
ROCm is a CUDA-compatible open-source computing platform developed by NVIDIA that enables
developers to run CUDA applications on their own hardware.
```

(The content is factually wrong — ROCm is AMD's platform, not NVIDIA's — which is expected
from a 0.8B model. The point of this test is validating that PyTorch ROCm + transformers +
the GPU work together end-to-end, not the model's factual accuracy.)

## Reusing the environment

```bash
source ~/venv/bin/activate
python test_qwen.py
```

or without activating:

```bash
~/venv/bin/python test_qwen.py
```

## Full package list (`uv pip list --python ~/venv/bin/python`)

```
accelerate        1.14.0
huggingface-hub   1.27.0
numpy             2.4.4
pillow            12.2.0
safetensors       0.8.0
sentencepiece     0.2.2
tokenizers        0.22.2
torch             2.13.0+rocm7.2
torchaudio        2.11.0+rocm7.2
torchvision       0.28.0+rocm7.2
transformers      5.15.0.dev0
triton-rocm       3.7.1
```
