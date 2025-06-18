import cv2
import numpy as np

def segment_blouse(image_path):
    img = cv2.imread(image_path)
    if img is None:
        print(f"Erro: Não foi possível carregar a imagem em {image_path}")
        return None

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    lower_black = np.array([0, 0, 0])
    upper_black = np.array([180, 255, 50]) 

    mask = cv2.inRange(hsv, lower_black, upper_black)

    kernel = np.ones((7,7),np.uint8) 
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel) 
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel) 

    segmented_blouse = cv2.bitwise_and(img, img, mask=mask)

    cv2.imwrite("blouse_mask.png", mask)
    cv2.imwrite("segmented_blouse.png", segmented_blouse)
    print("Máscara da blusa e blusa segmentada salvas como \'blouse_mask.png\' e \'segmented_blouse.png\'")
    return mask

def get_dominant_color(image_path, mask_path):
    img = cv2.imread(image_path)
    mask = cv2.imread(mask_path, 0) 

    if img is None or mask is None:
        print("Erro: Não foi possível carregar a imagem ou a máscara.")
        return None

    masked_img = cv2.bitwise_and(img, img, mask=mask)

    hsv_masked_img = cv2.cvtColor(masked_img, cv2.COLOR_BGR2HSV)

    non_black_pixels = hsv_masked_img[mask == 255]

    if len(non_black_pixels) == 0:
        print("Nenhum pixel detectado na área mascarada.")
        return None

    avg_hsv = np.mean(non_black_pixels, axis=0)
    dominant_hsv = np.uint8([[avg_hsv]])
    dominant_bgr = cv2.cvtColor(dominant_hsv, cv2.COLOR_HSV2BGR)

    print(f"Cor dominante (BGR): {dominant_bgr[0][0]}")
    return dominant_bgr[0][0]

def change_blouse_color(image_path, mask_path, new_color_bgr):
    img = cv2.imread(image_path)
    mask = cv2.imread(mask_path, 0)

    if img is None or mask is None:
        print("Erro: Não foi possível carregar a imagem ou a máscara.")
        return None

    # Converter a nova cor BGR para HSV
    new_color_hsv = cv2.cvtColor(np.uint8([[new_color_bgr]]), cv2.COLOR_BGR2HSV)[0][0]
    new_hue = new_color_hsv[0]

    # Converter a imagem original para HSV
    hsv_img = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # Criar uma cópia da imagem HSV para modificação
    hsv_blouse_changed = np.copy(hsv_img)

    # Alterar o matiz (H) apenas na área da blusa (onde a máscara é branca)
    # Manter a saturação (S) e o valor (V) originais para preservar textura e sombra
    hsv_blouse_changed[mask == 255, 0] = new_hue

    # Converter de volta para BGR
    recolored_img = cv2.cvtColor(hsv_blouse_changed, cv2.COLOR_HSV2BGR)

    # Combinar a imagem original com a blusa recolorida
    # Usar a máscara para aplicar a blusa recolorida sobre a imagem original
    output_img = np.where(mask[:,:,np.newaxis] == 255, recolored_img, img)

    output_path = f"recolored_blouse_{new_color_bgr[2]}_{new_color_bgr[1]}_{new_color_bgr[0]}.png"
    cv2.imwrite(output_path, output_img)
    print(f"Blusa recolorida salva como \'{output_path}\'")
    return output_path

if __name__ == '__main__':
    image_path = '/home/ubuntu/model_black_blouse.png'
    mask = segment_blouse(image_path)
    if mask is not None:
        dominant_color = get_dominant_color(image_path, 'blouse_mask.png')
        # Exemplo: mudar para amarelo (BGR: 0, 255, 255)
        change_blouse_color(image_path, 'blouse_mask.png', [0, 255, 255])


