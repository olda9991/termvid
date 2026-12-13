from setuptools import setup, find_packages

setup(
    name="termvid",
    version="1.0.0",
    description="Watch videos in your terminal. Theme your stuff. Set wallpapers.",
    author="olda9991",
    packages=find_packages(),
    py_modules=["termvid"],
    entry_points={"console_scripts": ["termvid=termvid.cli:main"]},
    python_requires=">=3.8",
)
