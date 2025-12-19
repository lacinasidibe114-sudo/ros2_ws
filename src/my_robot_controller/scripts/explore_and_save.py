#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import time
import yaml
import json

class RoomExplorer(Node):
    def __init__(self, rooms_yaml):
        super().__init__('room_explorer')
        
        # Charger la configuration des salles
        with open(rooms_yaml, 'r') as f:
            self.rooms_config = yaml.safe_load(f)
        
        # Publisher pour commander le robot
        self.cmd_vel_pub = self.create_publisher(Twist, '/diff_cont/cmd_vel_unstamped', 10)
        
        # Données enregistrées
        self.visited_rooms = {}
        self.room_waypoints = {}
        
    def move_to_room(self, room_name):
        """Déplace le robot vers une salle spécifique"""
        if room_name not in self.rooms_config['rooms']:
            self.get_logger().error(f"Salle {room_name} non trouvée")
            return False
        
        room = self.rooms_config['rooms'][room_name]
        entrance = room['entrance']
        
        self.get_logger().info(f"Aller vers {room['name']}...")
        
        # Enregistrer le waypoint
        self.room_waypoints[room_name] = {
            'position': [entrance['x'], entrance['y']],
            'type': 'entrance'
        }
        
        return True
    
    def explore_room(self, room_name):
        """Explore l'intérieur d'une salle"""
        self.get_logger().info(f"Exploration de {room_name}...")
        
        # Mouvement d'exploration simple
        self.move_forward(1.0, 2.0)  # Avance de 2m
        self.turn(90, 1.0)  # Tourne de 90 degrés
        self.move_forward(1.0, 2.0)
        
        # Marquer comme visité
        self.visited_rooms[room_name] = {
            'timestamp': time.time(),
            'status': 'explored'
        }
    
    def move_forward(self, speed, distance):
        """Avance en ligne droite"""
        msg = Twist()
        msg.linear.x = speed
        
        # Calcul du temps nécessaire
        time_needed = distance / speed
        
        start_time = time.time()
        while time.time() - start_time < time_needed:
            self.cmd_vel_pub.publish(msg)
            time.sleep(0.1)
        
        # Arrêter
        msg.linear.x = 0.0
        self.cmd_vel_pub.publish(msg)
    
    def turn(self, angle_degrees, angular_speed):
        """Tourne sur place"""
        msg = Twist()
        msg.angular.z = angular_speed if angle_degrees > 0 else -angular_speed
        
        # Convertir angle en radians et calculer le temps
        angle_rad = abs(angle_degrees) * 3.14159 / 180
        time_needed = angle_rad / angular_speed
        
        start_time = time.time()
        while time.time() - start_time < time_needed:
            self.cmd_vel_pub.publish(msg)
            time.sleep(0.1)
        
        # Arrêter
        msg.angular.z = 0.0
        self.cmd_vel_pub.publish(msg)
    
    def save_exploration_data(self, filename):
        """Sauvegarde les données d'exploration"""
        data = {
            'visited_rooms': self.visited_rooms,
            'room_waypoints': self.room_waypoints,
            'rooms_config': self.rooms_config
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        self.get_logger().info(f"Données sauvegardées dans {filename}")

def main():
    rclpy.init()
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.join(script_dir, '..')
    rooms_yaml = os.path.join(project_root, 'maps', 'hospital_rooms.yaml')
    
    explorer = RoomExplorer(rooms_yaml)
    
    try:
        # Explorer chaque salle
        rooms_to_explore = ['surgery_1', 'surgery_2', 'lab_1', 'lab_2']
        
        for room in rooms_to_explore:
            if explorer.move_to_room(room):
                explorer.explore_room(room)
                time.sleep(1)  # Pause entre les salles
        
        # Sauvegarder les données
        output_file = os.path.join(project_root, 'maps', 'exploration_data.json')
        explorer.save_exploration_data(output_file)
        
    except KeyboardInterrupt:
        pass
    finally:
        explorer.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    import os
    main()