from glob import glob

from setuptools import find_packages, setup


package_name = "exercise4_perception"

setup(
    name=package_name,
    version="1.0.0",
    packages=find_packages(),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", glob("launch/*.launch.py")),
        ("share/" + package_name + "/config", glob("config/*")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="KulunuOS",
    maintainer_email="kulunuds@gmail.com",
    description="OpenCV detection and tracking exercise with ROS 2 and RViz.",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "scan_object_visualizer = exercise4_perception.scan_rviz_node:main",
        ],
    },
)
