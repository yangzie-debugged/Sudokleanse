from setuptools import find_packages, setup

with open("README.md", encoding="utf-8") as f:
        long_description = f.read()

    setup(
        name="sudokleanse",
        version="0.1.0",
        description="An OOP Python library that solves messy pandas datasets like a Sudoku puzzle.",
        long_description=long_description,
        long_description_content_type="text/markdown",
        author="Sudokleanse Contributors",
        author_email="enopia.fj@gmail.com",
        license="MIT",
        packages=find_packages(),
        python_requires=">=3.9",
        install_requires=[
            "pandas>=1.5.0",
            "numpy>=1.21.0",
        ],
        classifiers=[
            "Development Status :: 3 - Alpha",
            "Intended Audience :: Developers",
            "Intended Audience :: Science/Research",
            "License :: OSI Approved :: MIT License",
            "Programming Language :: Python :: 3",
            "Programming Language :: Python :: 3.9",
            "Programming Language :: Python :: 3.10",
            "Programming Language :: Python :: 3.11",
            "Programming Language :: Python :: 3.12",
            "Topic :: Scientific/Engineering :: Information Analysis",
        ],
    )