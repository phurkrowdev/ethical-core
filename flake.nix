{
  description = "Ethical Core - AI Agent Sandbox";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs { inherit system; };
      in
      {
        devShells.default = pkgs.mkShell {
          name = "ethical-core-env";

          buildInputs = with pkgs; [
            # Python runtime
            python311
            python311Packages.pip
            python311Packages.virtualenv

            # Build dependencies for Python extensions
            openssl
            libffi
            stdenv.cc.cc.lib
          ];

          shellHook = ''
            export LD_LIBRARY_PATH=${pkgs.lib.makeLibraryPath [ pkgs.stdenv.cc.cc ]}

            # Auto-create/activate venv
            if [ ! -d ".venv" ]; then
              echo ">> Creating virtual environment..."
              python -m venv .venv
            fi

            source .venv/bin/activate

            echo ":: Ethical Core Environment ::"
            echo ":: Python $(python --version | cut -d' ' -f2) ::"
          '';
        };
      }
    );
}
