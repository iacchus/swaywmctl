#!/usr/bin/env zsh

# BUMP VERSION BEFORE RUNNING THIS
#
# **Bump the version** in `src/swaywmctl/_version.py`:
#
#     ```python
#     __version__ = "X.Y.Z"
#     ```

export VERSION=$(python3 -c "from src.swaywmctl._version import __version__; print(__version__, end='')")  

if git show-ref --tags --quiet --verify "refs/tags/$VERSION"; then
  echo "Tag '$VERSION' exists locally. Bump it first."
  exit 1
fi

echo "Bumping to version '$VERSION'"

rm -rf dist/*
uv build --no-build-isolation --python /usr/bin/python3

git add src/swaywmctl/_version.py
git add .
git commit -m "Bump version to $VERSION"
git tag -a $VERSION -m "Release $VERSION"

git push origin main --tags

twine check dist/*
twine upload dist/*

