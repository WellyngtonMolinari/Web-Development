import unittest
import cv2
import numpy as np
from transformers import SegformerImageProcessor, AutoModelForSemanticSegmentation
import torch
import sys
import os

# Adicionar o diretório do projeto ao path para importar as funções
sys.path.append('/home/ubuntu/blouse-color-changer')

# Importar as funções do backend
from backend import segment_blouse_hf, get_dominant_color, change_blouse_color_improved, base64_to_image, image_to_base64

class TestBlouseColorChanger(unittest.TestCase):
    
    def setUp(self):
        """Configurar dados de teste"""
        self.test_image_white = '/home/ubuntu/model_white_blouse.png'
        self.test_image_black = '/home/ubuntu/model_black_blouse.png'
        
        # Verificar se as imagens de teste existem
        self.assertTrue(os.path.exists(self.test_image_white), "Imagem de teste branca não encontrada")
        self.assertTrue(os.path.exists(self.test_image_black), "Imagem de teste preta não encontrada")
    
    def test_segment_blouse_hf_white(self):
        """Testar segmentação da blusa branca usando modelo Hugging Face"""
        image = cv2.imread(self.test_image_white)
        self.assertIsNotNone(image, "Falha ao carregar imagem de teste branca")
        
        mask = segment_blouse_hf(image)
        
        # Verificar se a máscara foi gerada
        self.assertIsNotNone(mask, "Máscara não foi gerada")
        self.assertEqual(mask.dtype, np.uint8, "Tipo de dados da máscara incorreto")
        
        # Verificar se a máscara tem pixels brancos (área da blusa detectada)
        white_pixels = np.sum(mask == 255)
        self.assertGreater(white_pixels, 1000, "Muito poucos pixels da blusa detectados")
        
        print(f"Teste segmentação blusa branca: {white_pixels} pixels detectados")
    
    def test_segment_blouse_hf_black(self):
        """Testar segmentação da blusa preta usando modelo Hugging Face"""
        image = cv2.imread(self.test_image_black)
        self.assertIsNotNone(image, "Falha ao carregar imagem de teste preta")
        
        mask = segment_blouse_hf(image)
        
        # Verificar se a máscara foi gerada
        self.assertIsNotNone(mask, "Máscara não foi gerada")
        self.assertEqual(mask.dtype, np.uint8, "Tipo de dados da máscara incorreto")
        
        # Verificar se a máscara tem pixels brancos (área da blusa detectada)
        white_pixels = np.sum(mask == 255)
        self.assertGreater(white_pixels, 1000, "Muito poucos pixels da blusa detectados")
        
        print(f"Teste segmentação blusa preta: {white_pixels} pixels detectados")
    
    def test_get_dominant_color(self):
        """Testar detecção de cor dominante"""
        image = cv2.imread(self.test_image_white)
        mask = segment_blouse_hf(image)
        
        dominant_color = get_dominant_color(image, mask)
        
        # Verificar se a cor foi detectada
        self.assertIsNotNone(dominant_color, "Cor dominante não foi detectada")
        self.assertTrue(dominant_color.startswith('#'), "Formato de cor hex inválido")
        self.assertEqual(len(dominant_color), 7, "Comprimento de cor hex inválido")
        
        print(f"Cor dominante detectada: {dominant_color}")
    
    def test_change_blouse_color_white_to_blue(self):
        """Testar alteração de cor de blusa branca para azul"""
        image = cv2.imread(self.test_image_white)
        mask = segment_blouse_hf(image)
        
        # Alterar para azul
        new_color = "#0000FF"
        recolored_image = change_blouse_color_improved(image, mask, new_color)
        
        # Verificar se a imagem foi processada
        self.assertIsNotNone(recolored_image, "Imagem recolorida não foi gerada")
        self.assertEqual(recolored_image.shape, image.shape, "Dimensões da imagem alteradas")
        
        # Salvar resultado para inspeção visual
        output_path = '/home/ubuntu/test_white_to_blue.png'
        cv2.imwrite(output_path, recolored_image)
        self.assertTrue(os.path.exists(output_path), "Arquivo de saída não foi criado")
        
        print(f"Teste alteração branco->azul: imagem salva em {output_path}")
    
    def test_change_blouse_color_black_to_yellow(self):
        """Testar alteração de cor de blusa preta para amarelo"""
        image = cv2.imread(self.test_image_black)
        mask = segment_blouse_hf(image)
        
        # Alterar para amarelo
        new_color = "#FFFF00"
        recolored_image = change_blouse_color_improved(image, mask, new_color)
        
        # Verificar se a imagem foi processada
        self.assertIsNotNone(recolored_image, "Imagem recolorida não foi gerada")
        self.assertEqual(recolored_image.shape, image.shape, "Dimensões da imagem alteradas")
        
        # Salvar resultado para inspeção visual
        output_path = '/home/ubuntu/test_black_to_yellow.png'
        cv2.imwrite(output_path, recolored_image)
        self.assertTrue(os.path.exists(output_path), "Arquivo de saída não foi criado")
        
        print(f"Teste alteração preto->amarelo: imagem salva em {output_path}")
    
    def test_base64_conversion(self):
        """Testar conversão de imagem para base64 e vice-versa"""
        image = cv2.imread(self.test_image_white)
        
        # Converter para base64
        base64_str = image_to_base64(image)
        self.assertIsNotNone(base64_str, "Conversão para base64 falhou")
        self.assertTrue(base64_str.startswith('data:image/png;base64,'), "Formato base64 inválido")
        
        # Converter de volta para imagem
        converted_image = base64_to_image(base64_str)
        self.assertIsNotNone(converted_image, "Conversão de base64 falhou")
        self.assertEqual(converted_image.shape, image.shape, "Dimensões alteradas na conversão")
        
        print("Teste conversão base64: OK")

if __name__ == '__main__':
    # Executar os testes
    unittest.main(verbosity=2)

