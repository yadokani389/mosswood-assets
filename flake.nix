{
  description = "Procedural Mosswood forest asset generator";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
    in
    {
      packages = forAllSystems (system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          files = builtins.fromJSON (builtins.readFile ./assets/polyhaven/files.json);
          materials = pkgs.runCommand "mosswood-materials" {} (
            "mkdir -p \"$out\"\n" + pkgs.lib.concatMapStringsSep "\n" (item:
              let
                source = pkgs.fetchurl {
                  inherit (item) url sha256;
                  name = builtins.baseNameOf item.file;
                };
                relative = pkgs.lib.removePrefix "assets/polyhaven/" item.file;
              in ''
                mkdir -p "$out/$(dirname ${pkgs.lib.escapeShellArg relative})"
                ln -s ${source} "$out/"${pkgs.lib.escapeShellArg relative}
              ''
            ) files
          );
        in
        {
          inherit materials;
          default = pkgs.stdenvNoCC.mkDerivation {
            pname = "mosswood-assets";
            version = "0.1.0";
            src = pkgs.lib.fileset.toSource {
              root = ./.;
              fileset = pkgs.lib.fileset.unions [ ./scripts ./assets/polyhaven ];
            };
            nativeBuildInputs = [ pkgs.blender ];
            MOSSWOOD_MATERIALS = materials;
            buildPhase = ''
              runHook preBuild
              export HOME="$TMPDIR/home"
              mkdir -p "$HOME"
              for script in build survey export check; do
                blender -b --factory-startup -t "$NIX_BUILD_CORES" --python-exit-code 1 -P "scripts/$script.py"
              done
              runHook postBuild
            '';
            installPhase = ''
              runHook preInstall
              mkdir -p "$out"
              cp output/forest.blend output/forest.glb assets/polyhaven/sources.json "$out/"
              runHook postInstall
            '';
          };
        });
      devShells = forAllSystems (system: {
        default = nixpkgs.legacyPackages.${system}.mkShell {
          packages = [ nixpkgs.legacyPackages.${system}.blender ];
          MOSSWOOD_MATERIALS = self.packages.${system}.materials;
        };
      });
      formatter = forAllSystems (system: nixpkgs.legacyPackages.${system}.nixfmt-rfc-style);
    };
}
