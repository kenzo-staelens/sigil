project = 'Sigil'
author = 'Kenzo Staelens'
extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.viewcode',
    'sphinx.ext.intersphinx',
    'myst_parser',
]
intersphinx_mapping = {'python': ('https://docs.python.org/3', None)}
exclude_patterns = ['_build']
autodoc_member_order = 'bysource'
html_theme = 'sphinx_rtd_theme'
html_context = {
    'display_github': True,
    'github_user': 'kenzo-staelens',
    'github_repo': 'sigil',
    'github_version': 'main',
    'conf_py_path': '/docs/',
}
