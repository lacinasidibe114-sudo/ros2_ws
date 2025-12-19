#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from nav_msgs.srv import GetMap
import yaml
import numpy as np
from cv_bridge import CvBridge
import cv2
import os
from datetime import datetime

class MapSaver(Node):
    def __init__(self):
        super().__init__('map_saver')
        self.bridge = CvBridge()
        
        # Créer un répertoire pour les cartes
        self.map_dir = os.path.expanduser('~/ros2_ws/maps')
        os.makedirs(self.map_dir, exist_ok=True)
        
        self.get_logger().info("Map Saver démarré. Utilisez 'ros2 run my_robot_controller save_map' pour sauvegarder la carte.")
    
    def save_map(self, map_name=None):
        if map_name is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            map_name = f'map_{timestamp}'
        
        # Appeler le service pour obtenir la carte
        client = self.create_client(GetMap, '/slam_toolbox/get_map')
        
        if not client.wait_for_service(timeout_sec=5.0):
            self.get_logger().error('Service get_map non disponible')
            return
        
        request = GetMap.Request()
        future = client.call_async(request)
        
        # Attendre la réponse
        rclpy.spin_until_future_complete(self, future)
        
        if future.result() is not None:
            map_msg = future.result().map
            self.get_logger().info(f'Carte reçue: {map_msg.info.width}x{map_msg.info.height}')
            
            # Convertir en image
            map_data = np.array(map_msg.data, dtype=np.int8).reshape(
                (map_msg.info.height, map_msg.info.width)
            )
            
            # Convertir pour OpenCV (inverser les valeurs)
            map_image = np.zeros_like(map_data, dtype=np.uint8)
            map_image[map_data == 0] = 255    # Libre
            map_image[map_data == 100] = 0    # Occupé
            map_image[map_data == -1] = 205   # Inconnu
            
            # Sauvegarder l'image
            map_path = os.path.join(self.map_dir, f'{map_name}.png')
            cv2.imwrite(map_path, map_image)
            self.get_logger().info(f'Carte sauvegardée: {map_path}')
            
            # Créer le fichier YAML
            yaml_data = {
                'image': f'{map_name}.png',
                'resolution': map_msg.info.resolution,
                'origin': [
                    map_msg.info.origin.position.x,
                    map_msg.info.origin.position.y,
                    map_msg.info.origin.position.z
                ],
                'negate': 0,
                'occupied_thresh': 0.65,
                'free_thresh': 0.196
            }
            
            yaml_path = os.path.join(self.map_dir, f'{map_name}.yaml')
            with open(yaml_path, 'w') as f:
                yaml.dump(yaml_data, f, default_flow_style=False)
            
            self.get_logger().info(f'Fichier YAML sauvegardé: {yaml_path}')
            
        else:
            self.get_logger().error('Échec de l\'appel au service')

def main(args=None):
    rclpy.init(args=args)
    map_saver = MapSaver()
    
    # Demander le nom de la carte
    import sys
    map_name = sys.argv[1] if len(sys.argv) > 1 else None
    
    map_saver.save_map(map_name)
    map_saver.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()