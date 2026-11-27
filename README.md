<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&height=210&color=0:070A10,55:0B2A33,100:0FB5A0&text=ROS%202%20Workspace&fontColor=E8F3F1&fontSize=46&fontAlignY=36&desc=Topics%20%C2%B7%20Services%20%C2%B7%20Actions%20%C2%B7%20Gestion%20de%20flotte&descAlignY=57&descSize=17&animation=fadeIn" alt="ROS 2 Workspace : Topics · Services · Actions · Gestion de flotte" width="100%" />

<p>
  <img src="https://img.shields.io/badge/ROS%202-Humble-22314E?style=flat-square&logo=ros&logoColor=white" alt="ROS 2 Humble" />
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/Gazebo-Classic%2011-F58113?style=flat-square" alt="Gazebo Classic 11" />
  <img src="https://img.shields.io/badge/Nav2-navigation-0B7285?style=flat-square" alt="Nav2 navigation" />
</p>

<p><b><a href="https://lacinasidibe114-sudo.github.io/lacina-portfolio/">Portfolio</a> · <a href="https://github.com/lacinasidibe114-sudo">Tous mes projets</a></b></p>

</div>

## En bref

Mon workspace d'**apprentissage approfondi de ROS 2**, organisé en packages thématiques. Il couvre toutes les briques de communication (topics, services, actions, paramètres, interfaces personnalisées) et les applique à deux cas concrets : une **gestion de flotte multi-robots** et une **simulation hospitalière** qui a servi de base à [HospiBot](https://github.com/lacinasidibe114-sudo/hospibot).

## Packages

| Package | Concept ROS 2 | Contenu |
|---|---|---|
| `fleet_manager` + `fleet_interfaces` | Messages, services, espaces de noms, paramètres YAML | Supervision d'une flotte (robots *scout*, *transporter*, *cleaner*), tableau de bord, arrêt d'urgence global, 8 profils de configuration |
| `robot_actions` + `custom_interfaces` | Actions | Serveur de recharge de batterie avec **4 stratégies** de gestion des objectifs : standard, préemption, file d'attente, rejet |
| `service_practice` | Services | Calculatrice, validation et pilotage de tortues turtlesim, arrêt d'urgence |
| `simple_params` | Paramètres et launch | Capteur de température paramétrable |
| `my_first_package` | Topics | Publishers/subscribers, ping-pong, trajectoire carrée turtlesim |
| `my_robot_controller` | Simulation, SLAM, Nav2 | Monde hospitalier Gazebo, cartographie `slam_toolbox`, navigation AMCL + Nav2 |
| `robotics_sim_project` | URDF | Bras simple affiché dans RViz et Gazebo |

## Zoom : gestion de flotte

```mermaid
flowchart LR
    subgraph Flotte
        A["robot_alpha<br/>robot_simulator"]
        B["robot_beta<br/>robot_simulator"]
        C["robot_gamma<br/>robot_simulator"]
    end
    A & B & C -->|"RobotStatus<br/>pose, batterie, tâche, santé"| MON["fleet_monitor"]
    MON --> DASH["fleet_dashboard"]
    MON -->|"GetFleetStatus · AssignTask"| OPS(("Opérateur"))
    ESTOP["emergency_stop"] -->|FleetCommand| A & B & C
```

Le message `RobotStatus` agrège tout l'état utile d'un robot (pose, vitesse, batterie, tâche en cours et progression, température CPU, avertissements et erreurs, distance parcourue), ce qui permet au moniteur de lever des alertes de batterie faible à l'échelle de la flotte.

## Zoom : stratégies d'action

| Serveur | Comportement à l'arrivée d'un nouvel objectif |
|---|---|
| `battery_charger` | Serveur de base : objectif, retour périodique, résultat et annulation |
| `battery_charger_preempt` | Abandonne l'objectif en cours au profit du nouveau |
| `battery_charger_queue` | Met le nouvel objectif en file d'attente |
| `battery_charger_reject` | Refuse le nouvel objectif tant que l'actuel n'est pas terminé |

Chaque serveur publie un retour (pourcentage, temps restant, vitesse de charge). Les variantes préemption, file d'attente et rejet s'appuient sur un `MultiThreadedExecutor` pour rester réactives pendant l'exécution d'un objectif.

## Démarrage rapide

```bash
git clone https://github.com/lacinasidibe114-sudo/ros2_ws.git ~/ros2_ws
cd ~/ros2_ws
rosdep install --from-paths src -y --ignore-src
colcon build && source install/setup.bash

ros2 launch fleet_manager multi_robot_fleet.launch.py          # flotte de 3 robots
ros2 run robot_actions battery_charger_queue                    # serveur d'action (file d'attente)
ros2 run robot_actions battery_client                           # client
ros2 launch my_robot_controller hospital_simulation.launch.py   # monde hospitalier + SLAM
```

---

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&section=footer&height=110&color=0:0FB5A0,45:0B2A33,100:070A10" width="100%" alt="" />

<sub><b>Lacina Sidibé</b> · Élève-ingénieur Robotique &amp; IA · <a href="https://lacinasidibe114-sudo.github.io/lacina-portfolio/">Portfolio</a> · en recherche de PFE 2027</sub>

</div>
