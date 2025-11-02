"""
XTerminator - AI-Powered Content Generation & SEO Automation
"""

from setuptools import setup, find_packages

with open("requirements.txt") as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="xhumans",
    version="1.0.0",
    description="AI-Powered SERP Analysis & Content Generation System",
    long_description=open("docs/01_README_START_HERE.md").read() if __import__("os").path.exists("docs/01_README_START_HERE.md") else "",
    long_description_content_type="text/markdown",
    author="XHumans Team",
    author_email="dev@xhumans.ai",
    url="https://github.com/xhumans/xhumans",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.10",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-asyncio>=0.21.0",
            "pytest-cov>=4.1.0",
            "pytest-mock>=3.12.0",
            "black>=23.0.0",
            "pylint>=2.17.0",
            "mypy>=1.5.0",
            "flake8>=6.0.0",
        ],
        "docs": [
            "sphinx>=7.0.0",
            "sphinx-rtd-theme>=1.3.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "xhumans=src.main:main",
            "xhumans-worker=src.scripts.run_worker:main",
            "xhumans-init=src.scripts.init_db:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Internet :: WWW/HTTP :: Indexing/Search",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    keywords="seo content-generation ai serp automation wordpress",
    project_urls={
        "Documentation": "https://docs.xhumans.ai",
        "Source": "https://github.com/xhumans/xhumans",
        "Tracker": "https://github.com/xhumans/xhumans/issues",
    },
)
