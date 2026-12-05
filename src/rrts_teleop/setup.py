from setuptools import find_packages, setup

package_name = 'rrts_teleop'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name]
        ),
        (
            'share/' + package_name,
            ['package.xml']
        ),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ruqayya',
    maintainer_email='ruqayya@example.com',
    description='Arrow-key control for the RRTS robot',
    license='TODO',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'arrow_teleop = rrts_teleop.arrow_teleop:main',
        ],
    },
)