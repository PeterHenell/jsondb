"""
Setup configuration for JsonDB package.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the contents of README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

setup(
    name="jsondb-python",
    version="1.0.0",
    author="JsonDB Contributors",
    author_email="",
    description="A simple Python database that stores dataclass data in JSON format",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/jsondb-python",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8", 
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Topic :: Database",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Typing :: Typed",
    ],
    python_requires=">=3.7",
    install_requires=[
        # No external dependencies - uses only Python standard library
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
        ],
    },
    keywords="database json dataclass python simple lightweight",
    project_urls={
        "Bug Reports": "https://github.com/your-username/jsondb-python/issues",
        "Source": "https://github.com/your-username/jsondb-python",
        "Documentation": "https://github.com/your-username/jsondb-python/blob/main/README.md",
    },
    license="MIT",
    include_package_data=True,
    zip_safe=False,
)
