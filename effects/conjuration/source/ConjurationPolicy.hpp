#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>

namespace conjuration {
// This helper belongs to the portable effect guest. No compositor handles,
// graphics API calls or changes to the host's source-authorisation checks.
struct Rect { double x=0, y=0, w=0, h=0; };
inline bool usable(Rect a) noexcept {
    return std::isfinite(a.x) && std::isfinite(a.y) && std::isfinite(a.w) &&
        std::isfinite(a.h) && a.w>0 && a.h>0 &&
        std::isfinite(a.x+a.w) && std::isfinite(a.y+a.h);
}
struct Delta { double x=0,y=0,w=0,h=0; };
inline Delta delta(Rect from, Rect to) noexcept {
    if (!usable(from) || !usable(to)) return {};
    return {to.x+to.w*.5-from.x-from.w*.5,
            to.y+to.h*.5-from.y-from.h*.5, to.w-from.w, to.h-from.h};
}
inline bool meaningful(Delta d) noexcept {
    return std::isfinite(d.x)&&std::isfinite(d.y)&&std::isfinite(d.w)&&std::isfinite(d.h)&&
        std::max({std::abs(d.x),std::abs(d.y),std::abs(d.w),std::abs(d.h)})>.01;
}
// Raw motion is preferred; presented geometry is a fallback, never an additional
// impulse. Pure focus changes and stationary layout samples do not acquire a floor.
inline Delta choose_motion(bool raw_available, Delta raw, bool presented_available,
                           Delta presented) noexcept {
    if (raw_available && meaningful(raw)) return raw;
    return presented_available && meaningful(presented) ? presented : Delta{};
}
struct MotionHold {
    double tail=0;
    double update(double elapsed, bool enabled, bool grabbed, bool actual_motion) noexcept {
        if (!enabled) { tail=0; return 0; }
        if (grabbed) { tail=0; return 1; }
        const double dt=std::isfinite(elapsed)?std::clamp(elapsed,0.,.1):0.;
        tail=actual_motion?.12:std::max(0.,tail-dt);
        return tail>0?.76:0.;
    }
};
// Keep the full native window capture inside the requested raster. Trim only
// effect padding that cannot be seen on the owner output. Keep the fluid domain
// unchanged; hypr_physical_window_uv() still maps each visible pixel correctly.
// This is an allocation hint, not permission to sample outside the source.
inline Rect visible_bounds(Rect effect, Rect capture, Rect screen) noexcept {
    if (!usable(effect) || !usable(capture) || !usable(screen)) return effect;
    const double l=std::max(effect.x,screen.x-capture.x);
    const double t=std::max(effect.y,screen.y-capture.y);
    const double r=std::min(effect.x+effect.w,screen.x+screen.w-capture.x);
    const double b=std::min(effect.y+effect.h,screen.y+screen.h-capture.y);
    if (r<=l || b<=t) return effect; // no visible owner: let host decide
    const double left=std::min(-2.,l),top=std::min(-2.,t);
    const double right=std::max(capture.w+2.,r),bottom=std::max(capture.h+2.,b);
    return {left,top,right-left,bottom-top};
}
struct Grid { std::uint32_t w,h; };
inline Grid grid(double w,double h,std::uint32_t limit) noexcept {
    limit=std::clamp(limit,128u,320u);
    if (!(w>0 && h>0 && std::isfinite(w) && std::isfinite(h))) return {limit,limit};
    const bool wide=w>=h;
    const auto shorter=static_cast<std::uint32_t>(std::max(16.,std::round(limit*(wide?h/w:w/h))));
    return wide?Grid{limit,shorter}:Grid{shorter,limit};
}
} // namespace conjuration
