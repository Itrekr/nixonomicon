import QtQuick

Item {
    id: bridge
    property var scene: ({})
    property real closure: 0
    property bool authenticated: false
    property real reveal: 0
    property real settle: 0
    property bool dark: true
    property bool useSnapshot: false
    property bool useWallpaper: false
    readonly property bool hasWindows: (scene.rects || []).length > 0
    function ease(t) { t=Math.max(0,Math.min(1,t)); return t*t*(3-2*t) }
    readonly property bool resumeReady: !scene.snapshot || resume.status === Image.Ready || resume.status === Image.Error
    function prepareReveal() {
        useSnapshot = authenticated && resume.status === Image.Ready
        useWallpaper = !useSnapshot && frozen.status === Image.Ready
        console.info("Nixonomicon: reveal target", useSnapshot ? "desktop snapshot" : useWallpaper ? "wallpaper only" : "native only", hasWindows ? "window crossfade" : "eye-first handoff")
    }
    // Never draw anonymous solid window placeholders. The manual pre-lock
    // overlay fades live windows into this exact wallpaper before acquiring lock.
    Image {
        id: frozen; anchors.fill: parent
        source: bridge.scene.wallpaper || ''
        fillMode: Image.Stretch; asynchronous: false; cache: false
        opacity: status !== Image.Ready ? 0 : bridge.authenticated ? (bridge.useWallpaper ? bridge.settle : 0) : 1-bridge.ease(bridge.closure/.10)
    }
    Image {
        id: resume; anchors.fill: parent
        // The private screenshot stays undecoded until PAM succeeds.
        source: bridge.authenticated && bridge.scene.snapshot ? bridge.scene.snapshot : ''
        // On an empty desktop do not superimpose a second, open eye over the
        // animated eyelid. Finish its motion first, then settle to exact pixels.
        opacity: bridge.authenticated && status===Image.Ready && bridge.useSnapshot ? (bridge.hasWindows ? bridge.reveal : bridge.settle) : 0
        fillMode: Image.Stretch; asynchronous: true; cache: false
    }
}
