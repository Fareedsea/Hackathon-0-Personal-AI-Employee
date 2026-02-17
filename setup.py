from setuptools import setup, find_packages

setup(
    name="ai-employee",
    version="0.1.0",
    description="Bronze tier Personal AI Employee system - Vault watcher and plan generator",
    author="Claude Code",
    packages=find_packages(),
    python_requires=">=3.13",
    install_requires=[
        "watchdog>=4.0.0",
        "google-api-python-client>=2.100.0",
        "google-auth-oauthlib>=1.0.0",
        "google-auth-httplib2>=0.2.0",
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0.0",
    ],
    entry_points={
        "console_scripts": [
            "ai-employee=src.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Office/Business",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.13",
    ],
)
