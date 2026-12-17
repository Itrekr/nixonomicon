import QtQuick
import "FaultArt.js" as FaultArt

// One scene texture and one GPU pass. Never capture the effect itself.
Item {
    id: effect
    property real intensity: 0
    property real seed: 0
    property bool dark: true
    property bool enableShock: true
    property Item sceneSource
    readonly property bool active: intensity > .001 && sceneSource !== null
    readonly property bool shaderAvailable: GraphicsInfo.api !== GraphicsInfo.Software && shader.status !== ShaderEffect.Error
    readonly property real energy: FaultArt.faultEnergy(intensity)
    readonly property real shock: enableShock ? FaultArt.shockPulse(intensity) : 0
    visible: active
    clip: true
    ShaderEffectSource {
        id: texture
        sourceItem: effect.active && effect.shaderAvailable ? effect.sceneSource : null
        visible: false; live: effect.active && effect.shaderAvailable
        hideSource: false; smooth: true; recursive: false
        textureSize: Qt.size(Math.max(1,Math.round(effect.width)),Math.max(1,Math.round(effect.height)))
    }
    ShaderEffect {
        id: shader; anchors.fill: parent
        visible: effect.active && effect.shaderAvailable
        property variant source: texture
        property real intensity: effect.energy
        property real progress: FaultArt.faultProgress(effect.intensity)
        property real shock: effect.shock
        property real seed: effect.seed
        fragmentShader: "fault.frag.qsb"
        onStatusChanged: if(status === ShaderEffect.Error) console.warn("Nixonomicon: fault shader failed", log)
    }
    // Software renderer fallback: keep the original eye visible and show a
    // restrained single contrast veil plus moving ASCII, without allocating
    // dozens of offscreen surfaces.
    Rectangle {
        anchors.fill: parent; visible: effect.active && !effect.shaderAvailable
        color: effect.dark ? '#eeeeeb' : '#101010'; opacity: effect.shock*.48
    }
    onIntensityChanged: if (!shaderAvailable) ink.requestPaint()
    onDarkChanged: if (!shaderAvailable) ink.requestPaint()
    Canvas {
        id: ink; anchors.fill: parent; visible: !effect.shaderAvailable
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
        onPaint: {
            var c=getContext('2d');c.reset();c.clearRect(0,0,width,height)
            FaultArt.drawFaultNoise(c,width,height,effect.intensity,effect.dark,effect.seed)
        }
    }
}
