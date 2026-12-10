from setuptools import find_packages, setup
from glob import glob
import os

package_name = 'own_object_tracking'

setup(
    name=package_name,
    version='0.0.0',

    packages=find_packages(),

    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name]
        ),
        (
            'share/' + package_name,
            ['package.xml']
        ),
        (
            os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')
        ),
        (
            os.path.join('share', package_name, 'config'),
            glob('config/*.rviz')
        ),
    ],

    install_requires=[
        'setuptools',
        'numpy',
    ],

    zip_safe=True,

    maintainer='your_name',
    maintainer_email='your_email@example.com',

    description='Colored object detection and 3D tracking using ROS 2',

    license='TODO',

    tests_require=['pytest'],

    entry_points={
        'console_scripts': [
            'object_tracking_node = own_object_tracking.object_tracking_node:main',
        ],
    },
)
