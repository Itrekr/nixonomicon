-- Argent / Hyprland 0.57 native Lua configuration
local home = os.getenv("HOME")
local function run(command) return hl.dsp.exec_cmd(command) end
hl.monitor({ output = "", mode = "preferred", position = "auto", scale = "auto" })
hl.env("XCURSOR_SIZE", "24")
hl.env("XCURSOR_THEME", "Bibata-Modern-Ice")
-- Window policy follows NixSeason home/desktop/hyprland.lua (blob 7b0356e).
-- Keep appearance independent from tiling and input policy.
hl.config({
  general = { gaps_in = 8, gaps_out = 12, border_size = 2, layout = "dwindle", resize_on_border = true,
    col = { active_border = "rgba(b1b5b9e6)", inactive_border = "rgba(56585b99)" } },
  decoration = { rounding = 12, active_opacity = 1.0, inactive_opacity = 1.0,
    blur = { enabled = true, size = 8, passes = 3, variant = "kawase", ignore_opacity = true,
      new_optimizations = true, xray = false, noise = 0.008, vibrancy = 0.0 },
    shadow = { enabled = true, range = 12, render_power = 3, color = "rgba(00000055)" } },
  input = { kb_layout = "us", kb_options = "caps:escape", follow_mouse = 0, touchpad = { natural_scroll = true } },
  animations = { enabled = true },
  misc = { disable_hyprland_logo = true, disable_splash_rendering = true },
})
-- No custom Dwindle settings or forced application tiling rules.
-- NixSeason neutral native motion profile, with an independent curve name.
hl.curve("argentNeutral", { type = "bezier", points = { {0.25, 0.1}, {0.25, 1.0} } })
hl.animation({ leaf = "windows", enabled = true, speed = 2.2, bezier = "argentNeutral" })
hl.animation({ leaf = "windowsIn", enabled = true, speed = 2.2, bezier = "argentNeutral", style = "popin 87%" })
hl.animation({ leaf = "windowsOut", enabled = true, speed = 1.8, bezier = "argentNeutral", style = "popin 87%" })
hl.animation({ leaf = "windowsMove", enabled = true, speed = 2.2, bezier = "argentNeutral" })
hl.animation({ leaf = "fadeIn", enabled = true, speed = 1.8, bezier = "argentNeutral" })
hl.animation({ leaf = "fadeOut", enabled = true, speed = 1.8, bezier = "argentNeutral" })
hl.animation({ leaf = "workspaces", enabled = true, speed = 2.2, bezier = "argentNeutral", style = "fade" })
hl.animation({ leaf = "workspacesIn", enabled = true, speed = 2.2, bezier = "argentNeutral", style = "fade" })
hl.animation({ leaf = "workspacesOut", enabled = true, speed = 2.2, bezier = "argentNeutral", style = "fade" })
hl.on("hyprland.start", function()
  hl.exec_cmd("dbus-update-activation-environment --systemd WAYLAND_DISPLAY XDG_CURRENT_DESKTOP HYPRLAND_INSTANCE_SIGNATURE")
  hl.exec_cmd("nixonomicon-start || swaybg -i " .. home .. "/.config/nixonomicon/fallback.png -m fill")
  hl.exec_cmd("nixonomicon-effects start")
  hl.exec_cmd("quickshell")
  hl.exec_cmd("hypridle")
end)
-- Reapply the profile if Hyprland reloads its Lua configuration.
hl.on("config.reloaded", function()
  hl.exec_cmd("nixonomicon-effects reload")
end)
hl.on("hyprland.shutdown", function()
  hl.exec_cmd("nixonomicon-stop")
end)
hl.bind("SUPER + RETURN", run("kitty"))
hl.bind("SUPER + B", run("zen-beta"))
hl.bind("SUPER + E", run("thunar"))
hl.bind("SUPER + D", run("quickshell ipc call island launcher"))
hl.bind("SUPER + SHIFT + D", run("quickshell ipc call island session"))
hl.bind("SUPER + Q", hl.dsp.window.close())
hl.bind("SUPER + V", hl.dsp.window.float({ action = "toggle" }))
hl.bind("SUPER + SHIFT + V", hl.dsp.window.float({ action = "unset" }))
hl.bind("SUPER + F", hl.dsp.window.fullscreen({ action = "toggle" }))
hl.bind("SUPER + CTRL + L", run("nixonomicon-lock --manual"))
hl.bind("SUPER + SHIFT + ESCAPE", hl.dsp.exit())
hl.bind("SUPER + SHIFT + S", run("grim -g \"$(slurp)\" - | wl-copy --type image/png"))
hl.bind("SUPER + SPACE", hl.dsp.workspace.toggle_special("scratch"))
hl.bind("SUPER + SHIFT + SPACE", hl.dsp.window.move({ workspace = "special:scratch" }))
for key, direction in pairs({ H = "left", J = "down", K = "up", L = "right" }) do
  hl.bind("SUPER + " .. key, hl.dsp.focus({ direction = direction }))
  hl.bind("SUPER + SHIFT + " .. key, hl.dsp.window.move({ direction = direction }))
  -- Explicit tile swap, matching the upstream animation demonstration.
  hl.bind("SUPER + ALT + " .. key, hl.dsp.window.swap({ direction = direction }))
end
-- Same mouse drag and resize dispatchers as NixSeason.
hl.bind("SUPER + mouse:272", hl.dsp.window.drag(), { mouse = true })
hl.bind("SUPER + mouse:273", hl.dsp.window.resize(), { mouse = true })
for i, key in ipairs({"1","2","3","4","5","6","7","8","9","0","minus","equal"}) do
  hl.bind("SUPER + " .. key, hl.dsp.focus({ workspace = i }))
  hl.bind("SUPER + SHIFT + " .. key, hl.dsp.window.move({ workspace = i }))
end
hl.bind("XF86AudioRaiseVolume", run("wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+"), { repeating = true })
hl.bind("XF86AudioLowerVolume", run("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-"), { repeating = true })
hl.bind("XF86AudioMute", run("wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle"))
hl.bind("XF86MonBrightnessUp", run("brightnessctl -c backlight set +5%"), { repeating = true })
hl.bind("XF86MonBrightnessDown", run("brightnessctl -c backlight set 5%-"), { repeating = true })
hl.bind("XF86AudioPlay", run("playerctl play-pause"))
hl.bind("XF86AudioNext", run("playerctl next"))
hl.bind("XF86AudioPrev", run("playerctl previous"))

-- Island controls. Super+D opens the integrated application launcher.
hl.bind("SUPER + I", run("quickshell ipc call island controls"))
hl.bind("SUPER + M", run("quickshell ipc call island media"))
hl.bind("SUPER + C", run("quickshell ipc call island calendar"))
hl.bind("SUPER + N", run("quickshell ipc call island notifications"))
hl.bind("SUPER + TAB", run("quickshell ipc call island workspaces"))
hl.bind("SUPER + ESCAPE", run("quickshell ipc call island close"))
