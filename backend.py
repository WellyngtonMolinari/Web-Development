from flask import Flask, request, jsonify
from flask_cors import CORS
import cv2
import numpy as np
import base64
import io
from PIL import Image
import os
import torch
import pydensecrf.densecrf as dcrf
from pydensecrf.utils import unary_from_softmax
from transformers import SegformerImageProcessor, AutoModelForSemanticSegmentation

app = Flask(__name__)
CORS(app)

# Carregar o processador e o modelo da Hugging Face na inicialização
processor = SegformerImageProcessor.from_pretrained("mattmdjaga/segformer_b2_clothes")
model = AutoModelForSemanticSegmentation.from_pretrained("mattmdjaga/segformer_b2_clothes")

# Função de CRF refinada

def refine_mask_with_crf(image_array, logits, iterations=10, sxy_bilateral=60, compat_bilateral=10):
    H, W = image_array.shape[:2]
    num_classes = logits.shape[1]

    # Softmax nos logits
    softmax_probs = torch.nn.functional.softmax(logits, dim=1)[0].cpu().numpy()

    # Inicializar CRF
    d = dcrf.DenseCRF2D(W, H, num_classes)
    unary = unary_from_softmax(softmax_probs)
    d.setUnaryEnergy(unary)

    # Paridade bilateral para contornos
    d.addPairwiseBilateral(sxy=sxy_bilateral, srgb=13, rgbim=image_array, compat=compat_bilateral)
    d.addPairwiseGaussian(sxy=3, compat=3)

    # Inferência
    Q = d.inference(iterations)
    refined_pred = np.argmax(Q, axis=0).reshape((H, W))
    return refined_pred

# Função de segmentação refinada

def segment_blouse_hf_refined(image_array):
    # Segmentação inicial com CRF
    pil = Image.fromarray(cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB))
    inputs = processor(images=pil, return_tensors="pt")
    with torch.no_grad():
        outputs = model(**inputs)
    logits = outputs.logits.cpu()
    up_logits = torch.nn.functional.interpolate(logits, size=pil.size[::-1], mode="bilinear", align_corners=False)
    pred = refine_mask_with_crf(image_array, up_logits)

    # Máscara de blusa (classe 4)
    mask = np.zeros(pred.shape, dtype=np.uint8)
    mask[pred == 4] = 255

    # Remover ruídos pequenos
    num_lbl, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    min_area = 500
    for i in range(1, num_lbl):
        if stats[i, cv2.CC_STAT_AREA] < min_area:
            mask[labels == i] = 0

    # Morfologia: fechamento e abertura
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)

    # Máscara de cor complementar
    hsv = cv2.cvtColor(image_array, cv2.COLOR_BGR2HSV)
    hsv_vals = hsv[mask == 255]
    if hsv_vals.size > 0:
        avg_h, avg_s, avg_v = np.mean(hsv_vals, axis=0).astype(int)
        lower = np.clip([avg_h - 10, avg_s - 40, avg_v - 40], 0, 255)
        upper = np.clip([avg_h + 10, avg_s + 40, avg_v + 40], 0, 255)
        color_mask = cv2.inRange(hsv, lower, upper)
        mask = cv2.bitwise_or(mask, color_mask)

    # GrabCut para contornos finos
    gc_mask = np.where(mask == 255, cv2.GC_PR_FGD, cv2.GC_BGD).astype('uint8')
    bgdM = np.zeros((1, 65), np.float64)
    fgdM = np.zeros((1, 65), np.float64)
    cv2.grabCut(image_array, gc_mask, None, bgdM, fgdM, 5, cv2.GC_INIT_WITH_MASK)
    final_mask = np.where((gc_mask == cv2.GC_FGD) | (gc_mask == cv2.GC_PR_FGD), 255, 0).astype('uint8')

    return final_mask

# Detecta cor dominante

def get_dominant_color(image_array, mask):
    hsv = cv2.cvtColor(image_array, cv2.COLOR_BGR2HSV)
    vals = hsv[mask == 255]
    if vals.size == 0:
        return None
    avg = np.mean(vals, axis=0)
    bgr = cv2.cvtColor(np.uint8([[avg]]), cv2.COLOR_HSV2BGR)[0][0]
    r, g, b = int(bgr[2]), int(bgr[1]), int(bgr[0])
    return f"#{r:02x}{g:02x}{b:02x}"

# Troca de cor na LAB

def change_blouse_color_improved(image_array, mask, new_hex):
    h = new_hex.lstrip('#')
    r, g, b = tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
    lab = cv2.cvtColor(image_array, cv2.COLOR_BGR2LAB)
    l, a, bch = cv2.split(lab)
    new_ab = cv2.cvtColor(np.uint8([[[b, g, r]]]), cv2.COLOR_BGR2LAB)[0][0]
    out_lab = lab.copy()
    idx = mask == 255
    out_lab[idx, 1] = new_ab[1]; out_lab[idx, 2] = new_ab[2]
    recolor = cv2.cvtColor(out_lab, cv2.COLOR_LAB2BGR)
    return np.where(mask[:, :, None] == 255, recolor, image_array)

# Conversões base64

def base64_to_image(b64):
    data = b64.split(',')[1] if ',' in b64 else b64
    img = Image.open(io.BytesIO(base64.b64decode(data)))
    return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

def image_to_base64(img_arr):
    rgb = cv2.cvtColor(img_arr, cv2.COLOR_BGR2RGB)
    buf = io.BytesIO()
    Image.fromarray(rgb).save(buf, format='PNG')
    return f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"

@app.route('/process-image', methods=['POST'])
def process_image():
    try:
        data = request.json
        img = base64_to_image(data['image'])
        new_col = data['color']
        mask = segment_blouse_hf_refined(img)
        dom = get_dominant_color(img, mask)
        out = change_blouse_color_improved(img, mask, new_col)
        return jsonify(success=True, processed_image=image_to_base64(out), dominant_color=dom)
    except Exception as e:
        return jsonify(success=False, error=str(e)), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    try:
        app.run(host='0.0.0.0', port=5000, debug=True)
    except Exception as e:
        print(f"Erro ao iniciar o servidor Flask: {e}")