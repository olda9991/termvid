from setuptools import setup, find_packages

setup(
    name="termvid",
    version="2.1.0",
    description="Watch videos in your terminal. Theme your stuff. Set wallpapers. TUI, Google login, comments, uploads, GIFs.",
    author="olda9991",
    packages=find_packages(),
    py_modules=["termvid"],
    entry_points={"console_scripts": ["termvid=termvid.cli:main"]},
    python_requires=">=3.8",
    install_requires=[
        "textual>=0.50",
        "rich>=13",
        "google-auth>=2",
        "google-auth-oauthlib>=1",
        "google-api-python-client>=2",
        "requests>=2",
    ],
)
