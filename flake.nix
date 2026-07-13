{
  description = "Isolated environment for thermo-matrix-audit";
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };
  outputs = { self, nixpkgs, flake-utils }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = nixpkgs.legacyPackages.${system};
       Vote = [ pkgs.cargo pkgs.rustc pkgs.gcc pkgs.gh ];
      in {
        devShells.default = pkgs.mkShell {
          buildInputs = Vote;
          shellHook = ''
            export RUST_BACKTRACE=1
            echo "Entering Elite Isolated Sandbox..."
          '';
        };
      });
}
