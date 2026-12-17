import QtQuick
import "Theme.js" as Theme

Item {
    id: art
    // Geometry identical to wallpaper/index.html: centered 1440 × 900 design space.
    property real closure: 0
    property real fault: 0
    property real releaseWave: 0
    property bool verifying: false
    property bool dark: true
    property string colourPhase: dark ? "night" : "day"
    property bool vpnClosed: false
    property var frozenState: ({})
    property string plateSource: ""
    onUsePlateChanged: console.info("Nixonomicon: continuity plate active", usePlate)
    readonly property bool usePlate: plate.status === Image.Ready && (typeof frozenState.themeBlend !== "number" || (frozenState.themeBlend>.5) === dark)
    property bool authenticated: false
    property real reveal: 0
    property real orbitAngle: 0
    NumberAnimation on orbitAngle { from: 0; to: 360; duration: 48000; loops: Animation.Infinite; running: art.visible }
    readonly property real unit: Math.min(width/1440, height/900)
    readonly property real cx: width/2
    readonly property real cy: (height-900*unit)/2+414*unit
    readonly property real cell: 512*unit
    readonly property real d: 418*unit
    readonly property real startingOpen: frozenState && typeof frozenState.open === "number" ? frozenState.open : (vpnClosed ? 0 : 1)
    readonly property int frame: Math.max(0, Math.min(48, Math.round((1-(1-closure)*startingOpen)*48)))
    Item {
    id: scene; anchors.fill: parent
    Rectangle { anchors.fill: parent; color: Theme.tone("#e9e9e7", "#111111", art.colourPhase) }
    Image {
        id: plate; anchors.fill: parent; source: art.plateSource
        fillMode: Image.Stretch; cache: false; asynchronous: false
        visible: art.usePlate
    }
    Ocean { id: ocean; anchors.fill: parent; dark: art.dark; colourPhase: art.colourPhase; paintSky: !art.usePlate; frozenState: art.frozenState; closure: art.closure; authenticated: art.authenticated; reveal: art.reveal }
    Item {
        x: art.cx-width/2; y: art.cy-height/2; width: art.cell; height: width
        clip: true
        visible: !art.usePlate
        // Single texture per theme, no per-frame decoding or file access.
        Image {
            source: "desktop-art/seal-"+Theme.asset(art.colourPhase)+".png"
            width: parent.width*7; height: parent.height*7
            x: -(art.frame%7)*parent.width; y: -Math.floor(art.frame/7)*parent.height
            smooth: true; asynchronous: false; cache: true
        }
    }
    // Independently moving fine outer ring makes sealing visible even when VPN already closes the eye.
    Item {
        x: art.cx-width/2; y: art.cy-height/2; width: 478*art.unit; height: width
        rotation: (typeof art.frozenState.turn === "number" ? art.frozenState.turn*180/Math.PI : 0) + art.orbitAngle + 180*art.closure
        opacity: (.25 + .65*Math.sin(Math.PI*art.closure))*Math.min(1,art.closure*2)
        Repeater {
            model: 12
            Rectangle {
                required property int index
                width: (index%3===0 ? 13 : 4)*art.unit; height: 1.5*art.unit; radius: height/2
                x: parent.width/2 + Math.cos(index*Math.PI/6)*parent.width*.49-width/2
                y: parent.height/2 + Math.sin(index*Math.PI/6)*parent.height*.49-height/2
                rotation: index*30+90; color: art.dark ? "#c6c6c1" : "#30302e"
            }
        }
    }
    Rectangle {
        x: art.cx-width/2; y: art.cy-height/2
        width: art.d*(1+3.0*art.releaseWave); height: width; radius: width/2
        color: "transparent"; border.width: Math.max(1,1.4*art.unit)
        border.color: art.dark ? "#c6c6c1" : "#30302e"
        opacity: art.releaseWave>0 ? .55*Math.pow(1-art.releaseWave,1.4) : 0
    }
    Rectangle {
        x: art.cx-width/2; y: art.cy-height/2; width: 488*art.unit; height: width; radius: width/2
        color: "transparent"; border.width: 1; border.color: art.dark ? "#c6c6c1" : "#30302e"
        opacity: art.verifying ? .6 : 0; Behavior on opacity { NumberAnimation { duration: 200 } }
    }
    FaultEye {
        anchors.fill: parent; cx: art.cx; cy: art.cy; unit: art.unit
        dark: art.dark; colourPhase: art.colourPhase; intensity: art.fault; drawNormal: art.usePlate
        aperture: (1-art.closure)*art.startingOpen
        phase: art.frozenState.phase !== undefined ? art.frozenState.phase : ocean.phase
        visualTime: art.frozenState.t || 0
    }
    }
}
