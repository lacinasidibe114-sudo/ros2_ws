from setuptools import find_packages, setup

package_name = 'service_practice'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Ajout des fichiers .srv pour que ROS 2 les compile
        ('share/' + package_name + '/srv', [
            'srv/CalcTwoFloats.srv',
            'srv/TurtlePose.srv'
        ]),
        # Optionnel : ajouter launch files plus tard ici
        ('share/' + package_name + '/launch', []),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='lacina',
    maintainer_email='lacina@todo.todo',
    description='ROS 2 Service Practice - Calculator, Turtle Status, Multi-Turtle Manager & Emergency Stop',
    license='Apache-2.0',
    tests_require=['pytest'],
    extras_require={
        'test': ['pytest'],
    },
    entry_points={
        'console_scripts': [
            # Exercice 1
            'calculator_server = service_practice.calculator_server:main',

            # Exercice 2
            'turtle_status_server = service_practice.turtle_status_server:main',

            # Exercice 3
            'multi_turtle_manager = service_practice.multi_turtle_manager:main',

            # Exercice 4
            'emergency_stop = service_practice.emergency_stop:main',

            # Bonus : client de test pour le calculator (facultatif)
            'calc_client = service_practice.calc_client:main',
        ],
    },
)