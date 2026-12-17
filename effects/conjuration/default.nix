# Build a portable effect package from its own pinned upstream source.
# The host plugin never sees these guest patches.
{ lib, source, recipePackage, compatibility ? false }:
recipePackage.overrideAttrs (old: {
  pname = if compatibility then "nixonomicon-conjuration-compat" else "nixonomicon-conjuration";
  version = "1.2.0";
  src = source;
  patches = [ ./patches/eye-and-drag.patch ./patches/motion-and-bounds.patch ];
  postPatch = (old.postPatch or "") + ''
    cp ${./source/ConjurationPolicy.hpp} effects/wasm-smoke/ConjurationPolicy.hpp
  '';
  cmakeFlags = (builtins.filter (flag:
    !(lib.hasPrefix "-DHYPRIMATE_COMPOSITORS=" flag) &&
    !(lib.hasPrefix "-DHYPRLAND_EXECUTABLE=" flag) &&
    !(lib.hasPrefix "-DHYPRIMATE_SMOKE_PRESSURE_ITERATIONS=" flag)
  ) (old.cmakeFlags or [])) ++ [
    "-DHYPRIMATE_COMPOSITORS=none"
    "-DHYPRIMATE_SMOKE_PRESSURE_ITERATIONS=${if compatibility then "12" else "22"}"
  ];
  ninjaFlags = [ "wasm-smoke-package" ];
  dontStrip = true;
  installPhase = ''
    runHook preInstall
    mkdir -p "$out"
    cp -R generated-shaders/wasm-smoke/. "$out/"
    test -s "$out/effect.json"
    test -s "$out/simulation.wasm"
    test -s "$out/smoke.frag"
    cp ${source}/LICENSE "$out/LICENSE.hyprimate"
    if [ -f ${source}/NOTICE ]; then cp ${source}/NOTICE "$out/NOTICE.hyprimate"; fi
    runHook postInstall
  '';
})
