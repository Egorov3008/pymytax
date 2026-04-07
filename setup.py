from setuptools import setup, find_packages
import os

# Чтение README файла для длинного описания
this_directory = os.path.abspath(os.path.dirname(__file__))
with open(os.path.join(this_directory, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='lknpd-nalog-api',
    version='1.0.0',
    description='Библиотека для работы с API ЛК НПД (Мой налог)',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='Your Name',
    author_email='your.email@example.com',
    url='https://github.com/yourusername/lknpd-nalog-api',
    license='MIT',
    packages=find_packages(),
    install_requires=[
        'requests>=2.25.0',
        'pytz>=2021.1',
    ],
    python_requires='>=3.6',
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.6',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Topic :: Software Development :: Libraries :: Python Modules',
    ],
    keywords='nalog npd api self-employed receipt',
    project_urls={
        'Source': 'https://github.com/yourusername/lknpd-nalog-api',
        'Bug Reports': 'https://github.com/yourusername/lknpd-nalog-api/issues',
    },
)
