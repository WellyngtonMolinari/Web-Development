import unittest
import cv2
import numpy as np
import sys
import os

# Adicionar o diretório do projeto ao path
sys.path.append('/home/ubuntu/blouse-color-changer')

from backend import segment_blouse, get_dominant_color, change_blouse_color, base64_to_image, image_to_base64

class TestBlouseColorChanger(unittest.TestCase):
    
    def setUp(self):
        """Configurar dados de teste"""
        # Criar uma imagem de teste com uma região preta mais definida
        self.test_image = np.ones((100, 100, 3), dtype=np.uint8) * 128  # Fundo cinza
        # Adicionar uma região preta (simulando uma blusa)
        self.test_image[30:70, 30:70] = [10, 10, 10]  # Região quase preta
        
    def test_segment_blouse(self):
        """Testar a segmentação da blusa"""
        mask = segment_blouse(self.test_image)
        
        # Verificar se a máscara foi criada
        self.assertIsNotNone(mask)
        self.assertEqual(mask.shape, (100, 100))
        
        # Verificar se há pixels brancos na máscara (região segmentada)
        self.assertTrue(np.any(mask == 255))
        
    def test_get_dominant_color(self):
        """Testar a detecção de cor dominante"""
        mask = segment_blouse(self.test_image)
        dominant_color = get_dominant_color(self.test_image, mask)
        
        # Verificar se uma cor foi detectada
        self.assertIsNotNone(dominant_color)
        self.assertTrue(dominant_color.startswith('#'))
        self.assertEqual(len(dominant_color), 7)  # Formato #RRGGBB
        
    def test_change_blouse_color(self):
        """Testar a alteração de cor da blusa"""
        mask = segment_blouse(self.test_image)
        new_color = "#ff0000"  # Vermelho
        
        result_image = change_blouse_color(self.test_image, mask, new_color)
        
        # Verificar se a imagem resultado foi criada
        self.assertIsNotNone(result_image)
        self.assertEqual(result_image.shape, self.test_image.shape)
        
        # Verificar se há pixels vermelhos na região da blusa
        # Converter para HSV para verificar se a matiz foi alterada
        hsv_result = cv2.cvtColor(result_image, cv2.COLOR_BGR2HSV)
        hsv_original = cv2.cvtColor(self.test_image, cv2.COLOR_BGR2HSV)
        
        # Verificar se houve mudança na matiz onde a máscara é aplicada
        if np.any(mask == 255):
            # Deve haver diferença na matiz onde a máscara foi aplicada
            hue_diff = np.abs(hsv_result[mask == 255, 0].astype(int) - hsv_original[mask == 255, 0].astype(int))
            self.assertTrue(np.any(hue_diff > 0))
        
    def test_base64_conversion(self):
        """Testar conversão para base64 e volta"""
        # Converter imagem para base64
        base64_string = image_to_base64(self.test_image)
        
        # Verificar se a string base64 foi criada
        self.assertIsNotNone(base64_string)
        self.assertTrue(base64_string.startswith('data:image/png;base64,'))
        
        # Converter de volta para imagem
        recovered_image = base64_to_image(base64_string)
        
        # Verificar se a imagem foi recuperada corretamente
        self.assertIsNotNone(recovered_image)
        self.assertEqual(recovered_image.shape, self.test_image.shape)
        
    def test_integration_workflow(self):
        """Testar o fluxo completo de processamento"""
        # 1. Segmentar a blusa
        mask = segment_blouse(self.test_image)
        self.assertIsNotNone(mask)
        
        # 2. Detectar cor dominante
        dominant_color = get_dominant_color(self.test_image, mask)
        self.assertIsNotNone(dominant_color)
        
        # 3. Alterar cor
        new_color = "#00ff00"  # Verde
        result_image = change_blouse_color(self.test_image, mask, new_color)
        self.assertIsNotNone(result_image)
        
        # 4. Converter para base64
        base64_result = image_to_base64(result_image)
        self.assertIsNotNone(base64_result)
        
        print(f"Teste de integração concluído com sucesso!")
        print(f"Cor dominante detectada: {dominant_color}")

if __name__ == '__main__':
    # Executar os testes
    unittest.main(verbosity=2)

