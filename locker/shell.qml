import QtQuick
import QtQuick.Controls
import Quickshell
import Quickshell.Wayland
import Quickshell.Services.Pam
import Quickshell.Io
import "Theme.js" as Theme

ShellRoot {
    id: root
    property bool authenticated: false
    property var scenes: ({})
    property real reveal: 0
    property real settle: 0
    property real preFade: 0
    property bool preLock: false
    property bool manualFade: Quickshell.env("NIXONOMICON_MANUAL_FADE") === "1"
    property real faultSeed: 0
    property var bridges: []
    property double resumeDeadline: 0
    property double submittedAt: 0
    property bool pending: false
    property bool enableShock: Quickshell.env("NIXONOMICON_FAULT_SHOCK") !== "0"
    function registerBridge(b) { bridges = bridges.concat([b]) }
    function removeBridge(b) { bridges = bridges.filter(x => x !== b) }
    function startOpening() {
        if (!authenticated || !lock.secure) return
        for (var b of bridges) b.prepareReveal()
        revealDesktop.start(); releasePulse.start(); opening.start()
    }
    Timer { id: waitForResume; interval: 20; repeat: true; onTriggered: { if (root.bridges.every(b => b.resumeReady) || Date.now() >= root.resumeDeadline) { stop(); root.startOpening() } } }
    Timer { id: finishRelease; interval: 65; onTriggered: { if (root.authenticated && lock.secure) { lock.locked = false; Quickshell.execDetached(["nixonomicon-render-lock", "unlocked"]); console.info("Nixonomicon: unlock animation completed"); exitTimer.start() } } }
    // Only manual locking gets the short, live compositor fade. No private
    // screenshot is presented before authentication, including in this overlay.
    // Timed/idle/suspend locking acquires the session lock directly.
    function acquire() { if (lock.locked) return; lock.locked = true; if (!lock.secure) acquireTimeout.start() }
    function canFade() {
        if (!manualFade) return false
        var screens = Quickshell.screens
        var anyWindows = false
        if (!screens.length) return false
        for (var i=0; i<screens.length; i++) {
            var sc = sceneFor(screens[i].name)
            if (!sc.wallpaper) return false
            if ((sc.rects || []).length>0) anyWindows=true
        }
        return anyWindows
    }
    NumberAnimation { id: fadeWindows; target: root; property: "preFade"; from: 0; to: 1; duration: 240; easing.type: Easing.InOutCubic; onFinished: root.acquire() }
    Timer { id: fadeStart; interval: 35; onTriggered: fadeWindows.start() }
    // Bound the optional cosmetic prelude even if the animation stalls.
    Timer { id: fadeDeadline; interval: 340; onTriggered: if (!lock.locked) root.acquire() }
    Variants {
        model: Quickshell.screens
        PanelWindow {
            required property var modelData
            screen: modelData
            visible: root.preLock && !lock.secure
            anchors { top: true; bottom: true; left: true; right: true }
            exclusionMode: ExclusionMode.Ignore
            WlrLayershell.layer: WlrLayer.Overlay
            WlrLayershell.namespace: "nixonomicon-prelock"
            WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
            color: "transparent"
            Image {
                anchors.fill: parent
                source: root.preLock ? (root.sceneFor(modelData.name).wallpaper || "") : ""
                fillMode: Image.Stretch; asynchronous: false; cache: false
                opacity: root.preFade
            }
        }
    }
    function sceneFor(name) { return name && scenes[name] ? scenes[name] : ({}) }
    property string themeMode: Quickshell.env("NIXONOMICON_THEME") || "auto"
    property bool systemDark: Quickshell.env("NIXONOMICON_SYSTEM_DARK") === "1"
    property string colourPhase: "night"
    readonly property bool dark: colourPhase !== "day"
    property bool vpnClosed: false
    function updateTheme() { var solar = Quickshell.env("NIXONOMICON_SOLAR_PHASE") || "day"; var keys=Object.keys(scenes); if(keys.length && scenes[keys[0]].visual && scenes[keys[0]].visual.ambientPhase) colourPhase=scenes[keys[0]].visual.ambientPhase; else colourPhase=Theme.phase(themeMode,solar,systemDark) }
    Timer { interval: 10000; repeat: true; running: true; onTriggered: root.updateTheme() }
    Process {
        id: stateReader
        command: ["curl", "-fsS", "--max-time", "0.5", "http://127.0.0.1:"+(Quickshell.env("NIXONOMICON_PORT") || "18765")+"/api/state"]
        stdout: StdioCollector { onStreamFinished: { try { root.vpnClosed = JSON.parse(text).vpn === "connected" } catch (e) {} } }
    }
    Timer { interval: 2000; repeat: true; running: lock.secure && !root.authenticated; onTriggered: if (!stateReader.running) stateReader.running = true }

    property real closure: 0
    property real fault: 0
    property real releaseWave: 0
    property int promptGeneration: 0
    property string status: ""
    property bool failed: false
    property bool ready: lock.secure && !authenticated
    function begin() {
        if (!ready || pam.active) return
        status = ""; failed = false
        if (!pam.start()) { status = "Authentication unavailable. Retry."; failed = true }
    }
    function submit(value) {
        if (ready && pam.active && pam.responseRequired) { submittedAt=Date.now(); pending=true; pam.respond(value) }
    }
    NumberAnimation { id: sealing; target: root; property: "closure"; to: 1; duration: 820; easing.type: Easing.InOutCubic }
    NumberAnimation { id: opening; target: root; property: "closure"; to: 0; duration: 780; easing.type: Easing.InOutCubic; onFinished: settling.start() }
    NumberAnimation { id: settling; target: root; property: "settle"; from: 0; to: 1; duration: 200; easing.type: Easing.InOutCubic; onFinished: finishRelease.start() }
    NumberAnimation { id: faultFade; target: root; property: "fault"; from: 1; to: 0; duration: 920; easing.type: Easing.Linear }
    SequentialAnimation {
        id: revealDesktop
        PauseAnimation { duration: 180 }
        NumberAnimation { target: root; property: "reveal"; from: 0; to: 1; duration: 680; easing.type: Easing.InOutCubic }
    }
    NumberAnimation { id: releasePulse; target: root; property: "releaseWave"; from: 0; to: 1; duration: 850; easing.type: Easing.OutCubic }
    Timer { id: exitTimer; interval: 90; onTriggered: Qt.quit() }
    Timer { id: retry; interval: 180; onTriggered: root.begin() }
    // Report acquisition delay, never release a lock on a timeout.
    Timer { id: acquireTimeout; interval: 5000; onTriggered: { if (!lock.secure) { console.error("Nixonomicon: lock not confirmed; inspect compositor") } } }
    PamContext {
        id: pam
        config: "nixonomicon-lock"
        onPamMessage: { root.promptGeneration++; root.status = messageIsError ? message : "" }
        onCompleted: result => {
            root.promptGeneration++
            root.pending=false
            if(root.submittedAt>0) console.info("Nixonomicon: PAM completed after", Date.now()-root.submittedAt, "ms")
            root.submittedAt=0
            if (!root.ready) return
            if (result === PamResult.Success) {
                root.authenticated = true; console.info("Nixonomicon: PAM success; opening seal"); root.status = ""; sealing.stop(); faultFade.stop(); root.fault = 0; root.resumeDeadline = Date.now()+650; waitForResume.start()
            } else {
                root.failed = true; root.status = result === PamResult.Failed ? "Authentication failed" : "Authentication unavailable — retry";
                if (result === PamResult.Failed) {
                    root.faultSeed=Math.random()*1000; root.fault=1; faultFade.restart(); retry.restart()
                }
            }
        }
    }
    WlSessionLock {
        id: lock
        onSecureChanged: if (secure) { root.preLock=false; fadeDeadline.stop(); fadeWindows.stop(); acquireTimeout.stop(); console.info("Nixonomicon: secure session confirmed; sealing"); Quickshell.execDetached(["nixonomicon-render-lock", "locked"]); stateReader.running = true; sealing.start(); Qt.callLater(root.begin) }
        WlSessionLockSurface {
            id: surface
            Item {
                anchors.fill: parent
                Rectangle {
                id: lockComposition; anchors.fill: parent; color: Theme.tone("#e9e9e7", "#111111", root.colourPhase)
                Seal { id: artwork; anchors.fill: parent; dark: root.dark; colourPhase: root.colourPhase; vpnClosed: root.vpnClosed; closure: root.closure; fault: root.fault; releaseWave: root.releaseWave; verifying: root.pending; plateSource: root.sceneFor(surface.screen ? surface.screen.name : "").plate || ""; frozenState: root.sceneFor(surface.screen ? surface.screen.name : "").visual || ({}); authenticated: root.authenticated; reveal: root.reveal }
                SceneBridge {
                    id: bridge; anchors.fill: parent; scene: root.sceneFor(surface.screen ? surface.screen.name : ""); closure: root.closure; authenticated: root.authenticated; reveal: root.reveal; settle: root.settle; dark: root.dark
                    Component.onCompleted: root.registerBridge(bridge)
                    Component.onDestruction: root.removeBridge(bridge)
                }
                Column {
                    anchors.horizontalCenter: parent.horizontalCenter
                    y: Math.min(artwork.cy+252*artwork.unit, parent.height-implicitHeight-14); spacing: 8
                    opacity: root.ready && root.closure>.65 ? 1 : 0
                    Behavior on opacity { NumberAnimation { duration: 160 } }
                    TextField {
                        id: field; width: Math.min(260*artwork.unit,parent.parent.width*.65); height: Math.max(34,40*artwork.unit)
                        enabled: root.ready && pam.active && pam.responseRequired
                        echoMode: TextInput.Password
                        placeholderText: "ᛈᚨᛊᛊᚹᛟᚱᛞ"
                        font.family: "Noto Sans Runic"; font.pixelSize: Math.max(12,14*artwork.unit)
                        Accessible.name: "Password"
                        color: Theme.tone("#222222", "#e4e1d8", root.colourPhase); placeholderTextColor: Theme.tone("#777775", "#a4a19a", root.colourPhase); horizontalAlignment: TextInput.AlignHCenter
                        inputMethodHints: Qt.ImhSensitiveData | Qt.ImhNoPredictiveText | Qt.ImhNoAutoUppercase
                        selectByMouse: false
                        background: Rectangle { radius: height/2; color: Theme.tone("#f4f4f1", "#202021", root.colourPhase); border.color: root.fault > .01 ? "#ed7b2b" : root.pending ? (root.dark ? "#d6d6d0" : "#333332") : "#77746e"; border.width: root.pending ? 2 : 1; Behavior on border.color { ColorAnimation { duration: 100 } } }
                        onEnabledChanged: if (enabled) forceActiveFocus()
                        Component.onCompleted: if (enabled) forceActiveFocus()
                        onAccepted: { if (enabled) { var value = text; clear(); root.submit(value); value = "" } }
                        Connections { target: root; function onPromptGenerationChanged() { field.clear(); if (field.enabled) field.forceActiveFocus() } }
                    }
                    Text { anchors.horizontalCenter: parent.horizontalCenter; color: root.failed ? "#ed7b2b" : root.dark ? "#bdbab1" : "#343432"; text: root.status; font.pixelSize: 12; visible: text.length>0 }
                    Button { anchors.horizontalCenter: parent.horizontalCenter; text: "Retry"; visible: root.ready && !pam.active && root.failed; onClicked: root.begin() }
                }
                }
                Fault { anchors.fill: parent; sceneSource: lockComposition; dark: root.dark; intensity: root.fault; enableShock: root.enableShock; seed: root.faultSeed }
            }
        }
    }
    Component.onCompleted: { try { root.scenes = JSON.parse(Quickshell.env("NIXONOMICON_SCENES") || "{}") } catch(e) { root.scenes = ({}) }; root.updateTheme(); if (root.canFade()) { root.preLock=true; fadeStart.start(); fadeDeadline.start(); console.info("Nixonomicon: live-window fade before secure lock") } else { root.acquire() } }
}
