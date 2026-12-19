{
  description = "Nixonomicon — a living, esoteric Hyprland desktop for NixOS";
  inputs = {
    # Match the NixSeason development base used to test Hyprland 0.57.2.
    nixpkgs.url = "github:NixOS/nixpkgs/ff8c1669a92f2e940794464130164ea73ed8c9a6";
    home-manager = {
      url = "github:nix-community/home-manager/3be7d9ff828ecc71ea5f1228ccaa235e59c510a0";
      inputs.nixpkgs.follows = "nixpkgs";
    };
    nixos-hardware = {
      url = "github:NixOS/nixos-hardware/30df15cf202a5afb53eb10139ae6b8dc7ab2c920";
      inputs.nixpkgs.follows = "nixpkgs";
    };
    zen-browser = {
      url = "github:0xc000022070/zen-browser-flake/e249e8772f90aaa8b0d7ee44e34ac06ff7c16c95";
      inputs.nixpkgs.follows = "nixpkgs";
      inputs.home-manager.follows = "home-manager";
    };
    spicetify-nix = {
      url = "github:Gerg-L/spicetify-nix/ae2bd073ff77af37f751f4e291d4af0efc7d6939";
      inputs.nixpkgs.follows = "nixpkgs";
    };
    hyprimateSrc = { url = "github:JustinBacher/hyprimate/fd07b6e2d9e66a2d4aff7caec4fee1e2984114c9"; flake = false; };
    conjurationSrc = { url = "github:JustinBacher/hyprimate/fd07b6e2d9e66a2d4aff7caec4fee1e2984114c9"; flake = false; };
  };
  outputs = { self, nixpkgs, home-manager, nixos-hardware, zen-browser, spicetify-nix, hyprimateSrc, conjurationSrc, ... }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
      installer = pkgs.writeShellScriptBin "nixonomicon-install" ''
        export PATH=${nixpkgs.lib.makeBinPath [ pkgs.coreutils pkgs.gnugrep pkgs.python3 pkgs.nix pkgs.nixos-rebuild pkgs.systemd pkgs.util-linux ]}:$PATH
        exec ${pkgs.bash}/bin/bash ${self}/install.sh "$@"
      '';
    in {
      nixosModules.default = { config, lib, ... }: {
        imports = [ home-manager.nixosModules.home-manager ./default.nix ];
        config = lib.mkIf config.nixonomicon.enable {
          _module.args.nixonomiconHyprimateSrc = hyprimateSrc;
          _module.args.nixonomiconConjurationSrc = conjurationSrc;
          home-manager.users.${config.nixonomicon.user}.imports = [ zen-browser.homeModules.beta ./zen.nix spicetify-nix.homeManagerModules.spicetify ./spicetify.nix ];
        };
      };
      nixosModules.framework13Pro = { ... }: {
        imports = [ nixos-hardware.nixosModules.framework-intel-core-ultra-series3 ./profiles/framework13-pro.nix ];
      };
      nixosModules.kvm = import ./profiles/kvm.nix;
      nixosModules.bootTheme = { lib, ... }: {
        imports = [ ./boot ];
        nixonomicon.bootTheme = lib.mkDefault "on";
      };
      apps.${system}.default = { type = "app"; program = "${installer}/bin/nixonomicon-install"; };
      packages.${system}.default = installer;
      # Only the private installed checkout contains the host's local files.
      nixosConfigurations = if builtins.pathExists ./local/host.nix then {
        desktop = nixpkgs.lib.nixosSystem {
          inherit system;
          modules = [ self.nixosModules.default (./. + "/local/configuration.nix") (./. + "/local/host.nix") ]
            ++ nixpkgs.lib.optional (builtins.pathExists ./local/framework-13-pro) self.nixosModules.framework13Pro
            ++ nixpkgs.lib.optional (builtins.pathExists ./local/kvm) self.nixosModules.kvm
            ++ nixpkgs.lib.optional (builtins.pathExists ./local/boot-theme) self.nixosModules.bootTheme;
        };
      } else {};
    };
}
