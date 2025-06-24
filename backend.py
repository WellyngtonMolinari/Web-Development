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
from hair_segmentation import segment_hair, recompose_hair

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

    blouse_mask = np.zeros(pred_seg.shape, dtype=np.uint8)

    # Usar apenas a classe "Upper-clothes" (ID 4) para a blusa/casaco
    # Adicionado também a classe "Dress" (ID 7) para capturar mais peças de roupa que podem ser consideradas blusas
    blouse_mask[np.isin(pred_seg, [4, 7])] = 255

    # Aplicar dilatação para capturar mais pixels da blusa e cobrir bordas
    # Reduzido o kernel para 3x3 para evitar excesso de dilatação e interferência
    kernel = np.ones((3, 3), np.uint8) 
    blouse_mask = cv2.dilate(blouse_mask, kernel, iterations=1)

    # Aplicar detecção de bordas Canny na imagem original e combiná-la com a máscara
    # Isso ajuda a refinar as bordas da máscara, preservando os contornos reais da blusa
    gray_image = cv2.cvtColor(image_array, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray_image, 50, 150) # Ajustar os thresholds conforme necessário

    # Combinar a máscara de segmentação com as bordas detectadas
    # Aumenta a máscara onde há bordas, ajudando a capturar detalhes finos
    blouse_mask = cv2.bitwise_or(blouse_mask, edges)

    return blouse_mask

def get_dominant_color(image_array, mask):
    """Detecta a cor dominante da blusa segmentada."""
    hsv_img = cv2.cvtColor(image_array, cv2.COLOR_BGR2HSV)
    non_black_pixels = hsv_img[mask == 255]
    
    if len(non_black_pixels) == 0:
        return None
    
    avg_hsv = np.mean(non_black_pixels, axis=0)
    dominant_hsv = np.uint8([[avg_hsv]])
    dominant_bgr = cv2.cvtColor(dominant_hsv, cv2.COLOR_HSV2BGR)
    
    # Converter BGR para HEX
    b, g, r = dominant_bgr[0][0]
    hex_color = f"#{r:02x}{g:02x}{b:02x}"
    
    return hex_color

def change_blouse_color_improved(image_array, mask, new_color_hex):
    """Altera a cor da blusa com preservação de detalhes usando espaço de cor LAB."""
    # Converter HEX para BGR
    hex_color = new_color_hex.lstrip("#")
    r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    new_color_bgr = [b, g, r]
    
    # Converter imagem original para LAB
    lab_img = cv2.cvtColor(image_array, cv2.COLOR_BGR2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab_img)

    # Converter a nova cor para LAB
    new_color_lab = cv2.cvtColor(np.uint8([[new_color_bgr]]), cv2.COLOR_BGR2LAB)[0][0]
    new_a = new_color_lab[1]
    new_b = new_color_lab[2]
    
    # Criar uma nova imagem LAB para a blusa alterada
    lab_blouse_changed = np.copy(lab_img)

    # Alterar os canais \'a\' e \'b\' (cor) na área da blusa
    mask_bool = mask == 255
    lab_blouse_changed[mask_bool, 1] = new_a
    lab_blouse_changed[mask_bool, 2] = new_b

    # Converter de volta para BGR
    recolored_img = cv2.cvtColor(lab_blouse_changed, cv2.COLOR_LAB2BGR)
    
    # Combinar com a imagem original usando a máscara
    output_img = np.where(mask[:, :, np.newaxis] == 255, recolored_img, image_array)
    
    return output_img

def base64_to_image(base64_string):
    """Converte string base64 para array de imagem."""
    if "," in base64_string:
        base64_string = base64_string.split(",")[1]
    
    image_data = base64.b64decode(base64_string)
    image = Image.open(io.BytesIO(image_data))
    image_array = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    
    return image_array

def image_to_base64(image_array):
    """Converte array de imagem para string base64."""
    image_rgb = cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(image_rgb)
    
    buffer = io.BytesIO()
    pil_image.save(buffer, format=\'PNG\')
    buffer.seek(0)
    
    image_base64 = base64.b64encode(buffer.getvalue()).decode(\'utf-8\')
    return f"data:image/png;base64,{image_base64}"

@app.route(\'/process-image\', methods=[\'POST\'])
def process_image():
    try:
        data = request.json
        image_base64 = data[\'image\']
        new_color = data[\'color\']
        
        original_image_array = base64_to_image(image_base64)
        
        # 1. Segmentar o cabelo e obter a máscara do cabelo
        hair_mask = segment_hair(original_image_array)
        
        # 2. Criar uma cópia da imagem original para processamento da blusa
        #    A área do cabelo será tratada para não interferir na segmentação da blusa
        image_for_blouse_processing = original_image_array.copy()
        # Opcional: preencher a área do cabelo com uma cor neutra para evitar que o modelo de blusa o detecte
        # image_for_blouse_processing[hair_mask == 255] = [0, 0, 0] # Exemplo: preencher com preto

        # Segmentação da blusa com IA na imagem original (ou na imagem sem cabelo, se preferir)
        # Decidi manter a segmentação da blusa na imagem original para não introduzir artefatos
        # que possam confundir o modelo de segmentação da blusa.
        blouse_mask = segment_blouse_hf(original_image_array)
        
        dominant_color = get_dominant_color(original_image_array, blouse_mask)
        
        # Alterar a cor da blusa
        processed_blouse_image = change_blouse_color_improved(original_image_array, blouse_mask, new_color)
        
        # 3. Recompor o cabelo na imagem processada
        final_processed_image = recompose_hair(original_image_array, processed_blouse_image, hair_mask)
        
        result_base64 = image_to_base64(final_processed_image)
        
        return jsonify({
            \'success\': True,
            \'processed_image\': result_base64,
            \'dominant_color\': dominant_color
        })
        
    except Exception as e:
        return jsonify({
            \'success\': False,
            \'error\': str(e)
        }), 500

@app.route(\'/health\', methods=[\'GET\'])
def health():
    return jsonify({\'status\': \'ok\'})

if __name__ == '__main__':
    try:
        app.run(host='0.0.0.0', port=5000, debug=True)
    except Exception as e:
        print(f"Erro ao iniciar o servidor Flask: {e}")