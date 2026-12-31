# Mosswood Assets

```sh
nix build
```

Output: `result/forest.blend`, `result/forest.glb`.

## Development

```sh
nix develop
for script in build survey export check; do
    blender -b --factory-startup --python-exit-code 1 -P "scripts/$script.py" || exit 1
done
```

[Material sources (CC0)](assets/polyhaven/sources.json)

## License

Generator: [MIT](LICENSE). Generated models: [CC BY 4.0](LICENSE-ASSETS). Poly Haven assets remain CC0. The reference image is not covered by the code license.
