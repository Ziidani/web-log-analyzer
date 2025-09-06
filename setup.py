from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = fh.read().splitlines()

setup(
    name="web-log-analyzer",
    version="1.0.0",
    author="Zidani",
    author_email="danieln1703@gmail.com",
    description="Advanced Web Server Log Analyzer",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/zidas/web-log-analyzer",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: System Administrators",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Internet :: Log Analysis",
        "Topic :: System :: Logging",
        "Topic :: Utilities",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "weblog-analyzer=main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "config": ["*.json"],
    },
    extras_require={
        "dev": [
            "black>=22.10.0",
            "flake8>=5.0.0",
            "pytest>=7.2.0",
            "pytest-asyncio>=0.20.0",
        ],
        "full": [
            "plotly>=5.10.0",
            "jupyter>=1.0.0",
            "notebook>=6.5.0",
        ],
    },
)