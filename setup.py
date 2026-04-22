from setuptools import setup, find_packages

setup(
    name="passkeeper",
    version="1.0.0",
    description="Secure password manager with CLI and AES-GCM encryption",
    author="PassKeeper",
    packages=find_packages(),
    install_requires=[
        "cryptography>=41.0.0",
        "click>=8.1.0",
    ],
    entry_points={
        "console_scripts": [
            "passkeeper=passkeeper.cli:cli",
        ],
    },
    python_requires=">=3.8",
)