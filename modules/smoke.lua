-- Conjuration: one portable package for all four events.
hl.config({
  decoration = { wobble = { enabled = false }, blur = { enabled = @conjuration_blur@ } },
  misc = { animate_manual_resizes = true, animate_mouse_windowdragging = false },
  plugin = { hyprimate = {
    window = { enabled = true, style = "smoke", during_workspace_switch = false,
      movement = { enabled = true, workspace_movement = false },
      open = { enabled = true, effect = "@conjuration_effect@",
        effect_duration = 850,
        effect_parameters = [[{"cfg_density":1.18,"cfg_variation":0.62,"cfg_strength":1.35,"cfg_turbulence":0.9,"cfg_trail":0.93,"cfg_drag_follow":0.08,"cfg_trail_length":0,"cfg_trail_lifetime":650,"cfg_trail_thickness":1.18,"cfg_reform":0.24,"cfg_settle_speed":1.6,"cfg_mass":0.36,"cfg_roundness":0.78,"cfg_transit_turbulence":0.82,"direction":2,"cfg_eye":false,"cfg_drag_hold":0.84,"cfg_grid":@conjuration_grid@}]] },
      close = { enabled = true, effect = "@conjuration_effect@",
        effect_duration = 950,
        effect_parameters = [[{"cfg_density":1.18,"cfg_variation":0.62,"cfg_strength":1.35,"cfg_turbulence":0.9,"cfg_trail":0.93,"cfg_drag_follow":0.08,"cfg_trail_length":0,"cfg_trail_lifetime":650,"cfg_trail_thickness":1.18,"cfg_reform":0.24,"cfg_settle_speed":1.6,"cfg_mass":0.36,"cfg_roundness":0.78,"cfg_transit_turbulence":0.82,"direction":2,"cfg_eye":false,"cfg_drag_hold":0.84,"cfg_grid":@conjuration_grid@}]] },
      move = { effect = "@conjuration_effect@",
        effect_duration = 380,
        effect_parameters = [[{"cfg_density":1.18,"cfg_variation":0.62,"cfg_strength":1.35,"cfg_turbulence":0.9,"cfg_trail":0.93,"cfg_drag_follow":0.08,"cfg_trail_length":0,"cfg_trail_lifetime":650,"cfg_trail_thickness":1.18,"cfg_reform":0.24,"cfg_settle_speed":1.6,"cfg_mass":0.36,"cfg_roundness":0.78,"cfg_transit_turbulence":0.82,"cfg_eye":false,"cfg_drag_hold":0.84,"cfg_grid":@conjuration_grid@,"direction":0}]] },
      resize = { effect = "@conjuration_effect@",
        effect_duration = 380,
        effect_parameters = [[{"cfg_density":1.18,"cfg_variation":0.62,"cfg_strength":1.35,"cfg_turbulence":0.9,"cfg_trail":0.93,"cfg_drag_follow":0.08,"cfg_trail_length":0,"cfg_trail_lifetime":650,"cfg_trail_thickness":1.18,"cfg_reform":0.24,"cfg_settle_speed":1.6,"cfg_mass":0.36,"cfg_roundness":0.78,"cfg_transit_turbulence":0.82,"cfg_eye":false,"cfg_drag_hold":0.84,"cfg_grid":@conjuration_grid@,"direction":0}]] },
    },
    workspace = { enabled = false },
  } },
})
