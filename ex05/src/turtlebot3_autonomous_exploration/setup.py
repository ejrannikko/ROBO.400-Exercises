from setuptools import find_packages, setup

package_name = 'turtlebot3_autonomous_exploration'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='er',
    maintainer_email='rannikko.ej@gmail.com',
    description='Simple Python package for autonomous exploration/SLAM with TurtleBot3',
    license='Apache 2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'waypoint_explorer = turtlebot3_autonomous_exploration.waypoint_explorer:main'
        ],
    },
)
