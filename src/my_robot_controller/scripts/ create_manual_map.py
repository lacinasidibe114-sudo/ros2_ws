#!/usr/bin/env python3
import yaml
import numpy as np
from PIL import Image
import os

def create_map_from_yaml(yaml_file, output_dir):
    """
    Crée une carte PGM à partir d'un fichier YAML de description
    """
    # Charger la configuration
    with open(yaml_file, 'r') as f:
        config = yaml.safe_load(f)
    
    # Paramètres du monde
    width_m = config['world']['width']
    height_m = config['world']['height']
    resolution = config['world']['resolution']
    
    # Dimensions en pixels
    width_px = int(width_m / resolution)
    height_px = int(height_m / resolution)
    
    # Créer une image noire (espace libre)
    # 0 = obstacle, 255 = libre, 128 = inconnu
    image = np.full((height_px, width_px), 255, dtype=np.uint8)
    
    # Fonction pour convertir mètres en pixels
    def m_to_px(x, y):
        # Origine au centre de l'image
        px = int((x + width_m/2) / resolution)
        py = int((height_m/2 - y) / resolution)  # Y inversé pour l'image
        return px, py
    
    # Dessiner les murs extérieurs
    wall_thickness = int(0.2 / resolution)  # 20cm en pixels
    
    # Murs extérieurs
    for i in range(wall_thickness):
        # Haut et bas
        image[i, :] = 0
        image[height_px - 1 - i, :] = 0
        # Gauche et droite
        image[:, i] = 0
        image[:, width_px - 1 - i] = 0
    
    # Dessiner les salles
    for room_name, room_data in config['rooms'].items():
        # Position et dimensions en mètres
        x_center = room_data['position']['x']
        y_center = room_data['position']['y']
        width = room_data['dimensions']['width']
        height = room_data['dimensions']['height']
        
        # Convertir en pixels
        x_center_px, y_center_px = m_to_px(x_center, y_center)
        width_px = int(width / resolution)
        height_px_room = int(height / resolution)
        
        # Dessiner le rectangle de la salle (murs)
        x_start = x_center_px - width_px//2
        x_end = x_center_px + width_px//2
        y_start = y_center_px - height_px_room//2
        y_end = y_center_px + height_px_room//2
        
        # Murs de la salle
        image[y_start:y_start+wall_thickness, x_start:x_end] = 0  # Mur haut
        image[y_end-wall_thickness:y_end, x_start:x_end] = 0  # Mur bas
        image[y_start:y_end, x_start:x_start+wall_thickness] = 0  # Mur gauche
        image[y_start:y_end, x_end-wall_thickness:x_end] = 0  # Mur droit
        
        # Intérieur de la salle (libre)
        image[y_start+wall_thickness:y_end-wall_thickness, 
              x_start+wall_thickness:x_end-wall_thickness] = 255
    
    # Dessiner les portes (ouvertures)
    for room_name, room_data in config['rooms'].items():
        if 'entrance' in room_data:
            entrance = room_data['entrance']
            door_width_px = int(entrance['width'] / resolution)
            door_x, door_y = m_to_px(entrance['x'], entrance['y'])
            
            # Effacer une partie du mur pour la porte
            if abs(entrance['x'] - room_data['position']['x']) > room_data['dimensions']['width']/2:
                # Porte sur mur vertical
                y_start = door_y - door_width_px//2
                y_end = door_y + door_width_px//2
                image[y_start:y_end, door_x-wall_thickness//2:door_x+wall_thickness//2] = 255
            else:
                # Porte sur mur horizontal
                x_start = door_x - door_width_px//2
                x_end = door_x + door_width_px//2
                image[door_y-wall_thickness//2:door_y+wall_thickness//2, x_start:x_end] = 255
    
    # Sauvegarder l'image PGM
    pgm_path = os.path.join(output_dir, 'hospital_map.pgm')
    with open(pgm_path, 'wb') as f:
        # En-tête PGM
        f.write(f"P5\n{width_px} {height_px}\n255\n".encode())
        f.write(image.tobytes())
    
    # Créer le fichier YAML de configuration de la carte
    yaml_map = {
        'image': 'hospital_map.pgm',
        'resolution': resolution,
        'origin': [-width_m/2, -height_m/2, 0.0],  # Origine au centre
        'occupied_thresh': 0.65,
        'free_thresh': 0.25,
        'negate': 0
    }
    
    yaml_path = os.path.join(output_dir, 'hospital_map.yaml')
    with open(yaml_path, 'w') as f:
        yaml.dump(yaml_map, f, default_flow_style=False)
    
    print(f"Carte générée: {pgm_path}")
    print(f"Configuration: {yaml_path}")
    
    # Afficher un aperçu ASCII simple
    print("\nAperçu de la carte (réduit):")
    scale = 10
    small = image[::scale, ::scale]
    for row in small[:20]:  # Afficher les 20 premières lignes
        line = ''.join(['█' if p == 0 else ' ' if p == 255 else '.' for p in row[:40]])
        print(line)
    
    return pgm_path, yaml_path

if __name__ == "__main__":
    import sys
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.join(script_dir, '..')
    
    yaml_file = os.path.join(project_root, 'maps', 'hospital_rooms.yaml')
    output_dir = os.path.join(project_root, 'maps')
    
    os.makedirs(output_dir, exist_ok=True)
    
    create_map_from_yaml(yaml_file, output_dir)