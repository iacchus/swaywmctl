## swaywmctl

### requeriments

* python 3
* python 3 pip or another python installer
* swaywm
* eww
  https://github.com/elkowar/eww
* python i3ipc
  `pip install i3ipc`

### installing

```sh
pip install swaywmctl
```

### releasing

1. bump version in

  ```sh
  src/swaywmctl/_version.py
  ```

2. run

  ```sh
  ./release.sh
  ```
