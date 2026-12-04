## Release & Publishing

1. **Bump the version** in `src/swaywmctl/_version.py`:

    ```python
    __version__ = "X.Y.Z"
    ```

2. **Clean previous artifacts and build the distribution packages (sdist and wheel)**:

    ```
    rm -rf dist/*
    uv build --no-build-isolation --python /usr/bin/python3
    ```

    *(Alternatively, if you have `build` installed: `python -m build`.)*

3. **Commit the release changes and create an annotated Git tag**:

    ```sh
    git add src/swaywmctl/_version.py
    git commit -m "Bump version to X.Y.Z"
    git tag -a vX.Y.Z -m "Release vX.Y.Z"
    ```

4. **Push the commit and tags to GitHub**:

    ```sh
    git push origin main --tags
    ```

    *(Tip: `git push --follow-tags` pushes only annotated tags reachable from the pushed commits.)*

5. **Validate and upload to PyPI with Twine**:

    ```sh
    twine check dist/*
    twine upload dist/*
    ```

    *(Or using `uvx`: `uvx twine check dist/*` and `uvx twine upload dist/*`.)*
