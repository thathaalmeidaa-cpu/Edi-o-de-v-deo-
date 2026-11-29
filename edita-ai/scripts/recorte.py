"""Recorte de fundo com BiRefNet-lite (MIT). uso: recorte.py entrada.jpg saida_mascara.png"""
import sys, numpy as np, onnxruntime as ort
from PIL import Image
from huggingface_hub import hf_hub_download
p = hf_hub_download("onnx-community/BiRefNet_lite-ONNX", "onnx/model.onnx")
s = ort.InferenceSession(p, providers=["CPUExecutionProvider"])
im = Image.open(sys.argv[1]).convert("RGB"); W, H = im.size
x = np.asarray(im.resize((1024, 1024), Image.BILINEAR)).astype(np.float32) / 255
x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
x = x.transpose(2, 0, 1)[None].astype(np.float32)
out = s.run(None, {s.get_inputs()[0].name: x})[-1][0, 0]
m = 1 / (1 + np.exp(-out))
Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).save(sys.argv[2])
