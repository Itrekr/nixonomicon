{ config, pkgs, ... }:
{
  programs.zsh = {
    enable = true;
    enableCompletion = true;
    autosuggestion.enable = true;
    syntaxHighlighting.enable = true;
    history = {
      size = 20000;
      save = 20000;
      ignoreDups = true;
      ignoreSpace = true;
      share = true;
      path = "${config.xdg.stateHome}/zsh/history";
    };
    shellAliases = {
      ls = "eza --group-directories-first";
      ll = "eza -lah --icons=auto --group-directories-first";
      lt = "eza --tree --level=2 --icons=auto";
    };
    initContent = ''
      mkdir -p "$(dirname "$HISTFILE")"
      bindkey -e
      # Mark short Nix operations that might finish between telemetry polls.
      autoload -Uz add-zsh-hook
      _nixonomicon_update_begin() {
        case "$1" in
          *nix*|*home-manager*) nixonomicon-update-event begin "$$" "$1" 2>/dev/null || true ;;
        esac
      }
      _nixonomicon_update_end() {
        if [[ -f "''${XDG_RUNTIME_DIR:-$HOME/.cache}/nixonomicon-update-activity/$$.json" ]]; then
          nixonomicon-update-event end "$$" 2>/dev/null || true
        fi
        return 0
      }
      add-zsh-hook preexec _nixonomicon_update_begin
      add-zsh-hook precmd _nixonomicon_update_end
      ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#81858b'
      zstyle ':completion:*' menu select
      zstyle ':completion:*' list-colors "''${(s.:.)LS_COLORS}"
    '';
  };
  programs.starship = {
    enable = true;
    enableZshIntegration = true;
    settings = {
      # Keep the working directory and Git state on the command line.
      # Secondary context uses Zsh's right prompt, not a second line.
      add_newline = false;
      format = "$directory$git_branch$git_commit$git_status$git_state$character";
      right_format = "$python$nix_shell$nodejs$rust$golang$status$cmd_duration";
      directory = {
        style = "#d3d5d7";
        repo_root_style = "bold #f5f6f7";
        before_repo_root_style = "#8c9197";
        truncation_length = 4;
        truncation_symbol = "…/";
        truncate_to_repo = false;
        fish_style_pwd_dir_length = 1;
        read_only = " RO";
        read_only_style = "#f08080";
        format = "[$path]($style)[$read_only]($read_only_style) ";
        repo_root_format = "[$before_root_path]($before_repo_root_style)[$repo_root]($repo_root_style)[$path]($style)[$read_only]($read_only_style) ";
      };
      git_branch = {
        symbol = " ";
        style = "#aeb2b7";
        truncation_length = 24;
        truncation_symbol = "…";
        only_attached = true;
        format = "[$symbol$branch]($style) ";
      };
      git_commit = {
        only_detached = true;
        commit_hash_length = 7;
        style = "#aeb2b7";
        format = "[@$hash]($style) ";
      };
      git_status = {
        style = "#aeb2b7";
        format = "([$all_status$ahead_behind]($style))";
        conflicted = "[!$count](bold #f08080) ";
        staged = "[+$count](#a6cf8c) ";
        modified = "[~$count](#f2c477) ";
        untracked = "[?$count](#aeb2b7) ";
        deleted = "[-$count](#f08080) ";
        renamed = "[»$count](#aeb2b7) ";
        stashed = "[*$count](#aeb2b7) ";
        ahead = "[↑$count](#8eb6f5) ";
        behind = "[↓$count](#8eb6f5) ";
        diverged = "[↑$ahead_count ↓$behind_count](#f2c477) ";
        up_to_date = "";
      };
      git_state = {
        style = "bold #f2c477";
        format = "[$state( $progress_current/$progress_total)]($style) ";
      };
      python = { symbol = "py "; style = "#a6cf8c"; format = "[$symbol$version( $virtualenv)]($style) "; };
      nix_shell = { symbol = " "; style = "#8eb6f5"; format = "[$symbol$state]($style) "; };
      nodejs = { symbol = "node "; style = "#a6cf8c"; format = "[$symbol$version]($style) "; };
      rust = { symbol = "rs "; style = "#aeb2b7"; format = "[$symbol$version]($style) "; };
      golang = { symbol = "go "; style = "#79d4cb"; format = "[$symbol$version]($style) "; };
      status = { disabled = false; style = "#f08080"; format = "[exit $status]($style) "; };
      cmd_duration = { min_time = 1500; style = "#aeb2b7"; format = "[$duration]($style) "; };
      character = { success_symbol = "[❯](bold #e3e5e7)"; error_symbol = "[❯](bold #f08080)"; };
    };
  };
  programs.fzf = { enable = true; enableZshIntegration = true; colors = {
    bg = "#141517"; fg = "#e3e5e7"; "bg+" = "#292b2e"; "fg+" = "#f5f6f7"; hl = "#ff7417"; "hl+" = "#ff9a54"; pointer = "#ff7417"; prompt = "#ff7417"; border = "#56585b";
  }; };
  programs.zoxide = { enable = true; enableZshIntegration = true; };
}
