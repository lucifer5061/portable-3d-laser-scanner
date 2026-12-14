from glob import glob
import os

from setuptools import find_packages, setup

package_name = "portable_laser_scanner"

setup(
    name=package_name,
    version="1.0.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.launch.py")),
        (os.path.join("share", package_name, "urdf"), glob("urdf/*.xacro")),
        (os.path.join("share", package_name, "urdf"), glob("urdf/*.urdf")),
        (os.path.join("share", package_name, "worlds"), glob("worlds/*.sdf")),
        (os.path.join("share", package_name, "config"), glob("config/*")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Syed Ahmed Zulfiqar",
    maintainer_email="syedahmed.zulfiqar@gmail.com",
    description="ROS 2 stack for a portable 3D laser scanner with RGB fusion",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "motor_controller = portable_laser_scanner.motor_controller:main",
            "scanner_hardware = portable_laser_scanner.scanner_hardware:main",
            "scanner_to_pcd = portable_laser_scanner.scanner_to_pcd:main",
            "robot_controller = portable_laser_scanner.robot_controller:main",
            "motor_encoder_sim = portable_laser_scanner.motor_encoder_sim:main",
        ],
    },
)
