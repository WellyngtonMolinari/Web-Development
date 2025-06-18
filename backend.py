from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import cv2
import numpy as np
import base64
import io
from PIL import Image
import os
from transformers import SegformerImageProcessor, AutoModelForSemanticSegmentation
import torch

app = Flask(__name__)
CORS(app)

# Carregar o processador e o modelo da Hugging Face uma vez na inicialização
processor = SegformerImageProcessor.from_pretrained("mattmdjaga/segformer_b2_clothes")
model = AutoModelForSemanticSegmentation.from_pretrained("mattmdjaga/segformer_b2_clothes")

def segment_blouse_hf(image_array):
    """Segmenta a blusa na imagem usando o modelo Hugging Face SegFormer."""
    # Converter array numpy para PIL Image
    image_pil = Image.fromarray(cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB))

    inputs = processor(images=image_pil, return_tensors="pt")

    with torch.no_grad():
        outputs = model(**inputs)
    
    logits = outputs.logits.cpu()

    upsampled_logits = torch.nn.functional.interpolate(
        logits,
        size=image_pil.size[::-1],
        mode="bilinear",
        align_corners=False,
    )

    pred_seg = upsampled_logits.argmax(dim=1)[0]

    # Baseado no debug, usar classe 6 (dress) e classe 4 (upper-clothes alternativo)
    # Também incluir classe 11 que pode ser parte da roupa
    blouse_mask = np.zeros(pred_seg.shape, dtype=np.uint8)
    
    # Combinar múltiplas classes que podem representar roupas superiores
    # Classe 4: pode ser upper-clothes em algumas variações do modelo
    # Classe 6: dress (que inclui blusas)
    # Classe 11: pode ser parte da roupa (scarf/upper garment)
    blouse_mask[(pred_seg == 4) | (pred_seg == 6) | (pred_seg == 11)] = 255

    return blouse_mask

def get_dominant_color(image_array, mask):
    """Detecta a cor dominante da blusa segmentada"""
    hsv_img = cv2.cvtColor(image_array, cv2.COLOR_BGR2HSV)
    non_black_pixels = hsv_img[mask == 255]
    
    if len(non_black_pixels) == 0:
        return None
    
    avg_hsv = np.mean(non_black_pixels, axis=0)
    dominant_hsv = np.uint8([[avg_hsv]])
    dominant_bgr = cv2.cvtColor(dominant_hsv, cv2.COLOR_HSV2BGR)
    
    # Converter BGR para hex
    b, g, r = dominant_bgr[0][0]
    hex_color = f"#{r:02x}{g:02x}{b:02x}"
    
    return hex_color

def change_blouse_color_improved(image_array, mask, new_color_hex):
    """Altera a cor da blusa com preservação de detalhes"""
    # Converter hex para BGR
    hex_color = new_color_hex.lstrip("#")
    r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    new_color_bgr = [b, g, r]
    
    # Converter para HSV
    new_color_hsv = cv2.cvtColor(np.uint8([[new_color_bgr]]), cv2.COLOR_BGR2HSV)[0][0]
    new_hue = new_color_hsv[0]
    
    # Converter imagem para HSV
    hsv_img = cv2.cvtColor(image_array, cv2.COLOR_BGR2HSV)
    hsv_blouse_changed = np.copy(hsv_img)
    
    # Alterar matiz na área da blusa
    mask_bool = mask == 255
    hsv_blouse_changed[mask_bool, 0] = new_hue
    
    # Ajustar saturação e valor para a nova cor, mas com um blend para preservar detalhes
    # Isso é um ajuste fino e pode precisar de mais experimentação
    # Para cores escuras originais, precisamos aumentar S e V para a nova cor ser visível
    # Vamos tentar um blend simples: 70% da nova cor S/V e 30% do original
    hsv_blouse_changed[mask_bool, 1] = np.uint8(hsv_blouse_changed[mask_bool, 1] * 0.3 + new_color_hsv[1] * 0.7)
    hsv_blouse_changed[mask_bool, 2] = np.uint8(hsv_blouse_changed[mask_bool, 2] * 0.3 + new_color_hsv[2] * 0.7)

    # Converter de volta para BGR
    recolored_img = cv2.cvtColor(hsv_blouse_changed, cv2.COLOR_HSV2BGR)
    
    # Combinar com a imagem original usando a máscara
    output_img = np.where(mask[:,:,np.newaxis] == 255, recolored_img, image_array)
    
    return output_img

def base64_to_image(base64_string):
    """Converte string base64 para array de imagem"""
    if "," in base64_string:
        base64_string = base64_string.split(",")[1]
    
    image_data = base64.b64decode(base64_string)
    image = Image.open(io.BytesIO(image_data))
    image_array = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    
    return image_array

def image_to_base64(image_array):
    """Converte array de imagem para string base64"""
    image_rgb = cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(image_rgb)
    
    buffer = io.BytesIO()
    pil_image.save(buffer, format='PNG')
    buffer.seek(0)
    
    image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    return f"data:image/png;base64,{image_base64}"

@app.route('/process-image', methods=['POST'])
def process_image():
    try:
        data = request.json
        image_base64 = data['image']
        new_color = data['color']
        
        image_array = base64_to_image(image_base64)
        
        # Usar o modelo Hugging Face para segmentação
        mask = segment_blouse_hf(image_array)
        
        dominant_color = get_dominant_color(image_array, mask)
        
        processed_image = change_blouse_color_improved(image_array, mask, new_color)
        
        result_base64 = image_to_base64(processed_image)
        
        return jsonify({
            'success': True,
            'processed_image': result_base64,
            'dominant_color': dominant_color
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

