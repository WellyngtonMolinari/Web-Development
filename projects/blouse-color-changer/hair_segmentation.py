import cv2
import numpy as np
from PIL import Image
import torch
from transformers import SegformerImageProcessor, AutoModelForSemanticSegmentation

# Carregar o processador e o modelo da Hugging Face uma vez
processor = SegformerImageProcessor.from_pretrained("mattmdjaga/segformer_b2_clothes")
model = AutoModelForSemanticSegmentation.from_pretrained("mattmdjaga/segformer_b2_clothes")

def segment_hair(image_array):
    """Segmenta o cabelo na imagem usando o modelo Hugging Face SegFormer."""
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

    hair_mask = np.zeros(pred_seg.shape, dtype=np.uint8)
    # Usar a classe "Hair" (ID 2) para o cabelo
    hair_mask[pred_seg == 2] = 255

    return hair_mask

def remove_hair(image_array, hair_mask):
    """Remove o cabelo da imagem, preenchendo a área com uma cor de fundo (preto)."""
    # Criar uma cópia da imagem para não modificar a original
    image_without_hair = image_array.copy()
    # Preencher a área do cabelo com preto (ou outra cor de fundo)
    image_without_hair[hair_mask == 255] = [0, 0, 0] # Preto
    return image_without_hair

def recompose_hair(original_image, processed_image, hair_mask):
    """Recompõe o cabelo da imagem original na imagem processada."""
    # Usar a máscara do cabelo para copiar os pixels do cabelo da imagem original para a imagem processada
    # Isso garante que o cabelo não seja afetado pela alteração de cor da blusa
    output_image = processed_image.copy()
    output_image[hair_mask == 255] = original_image[hair_mask == 255]
    return output_image