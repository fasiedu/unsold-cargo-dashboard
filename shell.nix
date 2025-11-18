# Report issues on slack #chapter-nix
let
  nixpkgs = builtins.fetchTarball {
    # Descriptive name to make the store path easier to identify
    name = "nixos-24.05-20240904";
    # Commit hash for nixos-24.05 as of 2024-09-04 (find this on https://status.nixos.org)
    url = "https://github.com/NixOS/nixpkgs/archive/6e99f2a27d600612004fbd2c3282d614bfee6421.tar.gz";
    # Hash obtained using `nix-prefetch-url --unpack <url>`
    sha256 = "1qwbrn2cb1x9clkhqmdnx5r8v11168p3nx14h3r9wcml0bgblpvr";
  };

  pkgs = import nixpkgs { };

  python = pkgs.python312;

in pkgs.mkShell {
  buildInputs = [
    python
    pkgs.poetry
    
    pkgs.pre-commit
  ];
  shellHook = ''
    KPLER_PROJECT_DIR="${builtins.toPath ./.}"

    # Expose C++ libraries
    export LD_LIBRARY_PATH="${pkgs.stdenv.cc.cc.lib}/lib/"
    
    export LD_LIBRARY_PATH="$LD_LIBRARY_PATH:${pkgs.zlib.out}/lib/"

    poetry env use "${python}/bin/python"
    poetry install || printf "Poetry install failed - If it's your first run, please follow configuration steps.\nElse, please fix the issue or contact development team."
    poetry shell

    pre-commit install -t pre-push -t pre-commit -t commit-msg --overwrite > /dev/null

    cat $KPLER_PROJECT_DIR/motd
  '';
}
