{
  description = "TV test cards and display test patterns, drawn at any resolution";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
        "i686-linux"
        "aarch64-darwin"
      ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f system nixpkgs.legacyPackages.${system});
    in
    {
      overlays.default = final: prev: {
        testcard = final.callPackage ./nix/package.nix { };
      };

      packages = forAllSystems (
        system: pkgs: {
          testcard = pkgs.callPackage ./nix/package.nix { };
          default = self.packages.${system}.testcard;
        }
      );

      apps = forAllSystems (
        system: pkgs: {
          default = {
            type = "app";
            program = pkgs.lib.getExe self.packages.${system}.testcard;
            meta.description = "Draw a test card";
          };
        }
      );

      devShells = forAllSystems (
        system: pkgs: {
          default = pkgs.mkShell {
            packages = [
              pkgs.python3
              pkgs.librsvg
              pkgs.ruff
            ];
            shellHook = ''export PYTHONPATH="$PWD/src''${PYTHONPATH:+:$PYTHONPATH}"'';
          };
        }
      );

      checks = forAllSystems (
        system: pkgs: {
          # the package build runs the unit tests
          package = self.packages.${system}.testcard;
          # every card, rendered through rsvg-convert, at two sizes
          render =
            pkgs.runCommand "testcard-render-all"
              { nativeBuildInputs = [ self.packages.${system}.testcard ]; }
              ''
                export HOME=$TMPDIR
                testcard all -s 320x180,97x61 -o $out
                testcard all -s 160x90 -f pdf -o $out
                test "$(ls $out | wc -l)" -ge 120
              '';
        }
      );

      formatter = forAllSystems (system: pkgs: pkgs.nixfmt);
    };
}
