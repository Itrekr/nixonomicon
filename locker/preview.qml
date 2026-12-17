import QtQuick
import QtQuick.Controls
import QtQuick.Window
import Quickshell
import "Theme.js" as Theme

ShellRoot {
    Window {
        id: win; visible: true; width: 1050; height: 700; title: "Nixonomicon — animation preview (not locked)"
        property real seed: 0; property string colourPhase: "night"; readonly property bool dark: colourPhase !== "day"; property bool vpnClosed: false; property real closure: 0; property real fault: 0; property real releaseWave: 0
        Item { id: previewScene; anchors.fill: parent
        Seal { id: artwork; anchors.fill: parent; dark: win.dark; colourPhase: win.colourPhase; vpnClosed: win.vpnClosed; closure: win.closure; fault: win.fault; releaseWave: win.releaseWave }
        NumberAnimation { id: closeAnim; target: win; property: "closure"; to: 1; duration: 820; easing.type: Easing.InOutCubic }
        NumberAnimation { id: openAnim; target: win; property: "closure"; to: 0; duration: 960; easing.type: Easing.InOutCubic }
        NumberAnimation { id: glitch; target: win; property: "fault"; from: 1; to: 0; duration: 920; easing.type: Easing.Linear }
        NumberAnimation { id: pulse; target: win; property: "releaseWave"; from: 0; to: 1; duration: 850; easing.type: Easing.OutCubic }
        TextField { anchors.horizontalCenter: parent.horizontalCenter; y: artwork.cy+252*artwork.unit; width: 260*artwork.unit; height: 40*artwork.unit; opacity: win.closure; placeholderText: "ᛈᚨᛊᛊᚹᛟᚱᛞ"; font.family: "Noto Sans Runic"; echoMode: TextInput.Password; horizontalAlignment: TextInput.AlignHCenter; onAccepted: { clear(); win.seed=Math.random()*1000; glitch.restart() } }
        }
        Fault { anchors.fill: parent; sceneSource: previewScene; dark: win.dark; intensity: win.fault; seed: win.seed }
        Row { anchors.bottom: parent.bottom; anchors.horizontalCenter: parent.horizontalCenter; anchors.bottomMargin: 24; spacing: 12
            Button { text: "Seal"; onClicked: { openAnim.stop(); closeAnim.restart() } }
            Button { text: "Open"; onClicked: { closeAnim.stop(); openAnim.restart(); pulse.restart() } }
            Button { text: "Fault"; onClicked: { win.seed=Math.random()*1000; glitch.restart() } }
            Button { text: "Theme"; onClicked: win.colourPhase = ({night:"dawn",dawn:"day",day:"dusk",dusk:"night"})[win.colourPhase] }
            Button { text: "VPN"; onClicked: win.vpnClosed = !win.vpnClosed }
        }
        onClosing: Qt.quit()
    }
}
