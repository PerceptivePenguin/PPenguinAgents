"""PPenguin 安装配置

这个文件主要用于向后兼容，现代 Python 项目推荐使用 pyproject.toml。
"""

from setuptools import find_packages, setup

setup(
    name="ppenguin",
    version="1.0.0",
    packages=find_packages(include=["ppenguin*"]),
    python_requires=">=3.10",
)
