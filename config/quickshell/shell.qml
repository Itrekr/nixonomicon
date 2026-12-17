import QtQuick
import QtQuick.Layouts
import QtQuick.Controls
import QtQuick.Shapes
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Hyprland
import Quickshell.Services.Pipewire
import Quickshell.Services.UPower
import Quickshell.Services.Mpris
import Quickshell.Services.Notifications

ShellRoot {
    id: root
    property string page: ""
    property string transientPage: ""
    property bool initialized: false
    property string noticeApp: ""
    property string noticeTitle: ""
    property string noticeBody: ""
    property bool quiet: false
    property int unread: 0
    property string connection: "Checking network"
    property real brightness: -1
    property var sink: Pipewire.defaultAudioSink
    property real volume: sink && sink.audio ? sink.audio.volume : 0
    property bool muted: sink && sink.audio ? sink.audio.muted : false
    property var battery: UPower.displayDevice
    property bool hasBattery: battery && battery.ready && battery.isLaptopBattery && battery.isPresent
    property int batteryPercent: hasBattery ? Math.round(battery.percentage * 100) : 0
    property int activeWorkspace: Hyprland.focusedWorkspace ? Hyprland.focusedWorkspace.id : 1
    property var player: {
        let players = Mpris.players.values;
        for (let i = 0; i < players.length; i++) if (players[i].isPlaying) return players[i];
        return players.length ? players[0] : null;
    }
    property string mode: page !== "" ? page : transientPage !== "" ? transientPage : "idle"
    function openPage(name) { page = page === name ? "" : name; transientPage = ""; collapse.stop(); if (page === "controls") refreshBrightness(); if (page === "notice") unread = 0; }
    function closePage() { page = ""; transientPage = ""; collapse.stop(); }
    function flash(name, ms) { if (page !== "") return; if (transientPage === "notice" && name !== "notice") return; transientPage = name; collapse.interval = ms; collapse.restart(); }
    function launch(args) { closePage(); Quickshell.execDetached(args); }
    function workspace(n) { closePage(); Hyprland.dispatch(Hyprland.usingLua ? 'hl.dsp.focus({ workspace = ' + Number(n) + ' })' : 'workspace ' + n); }
    function refreshBrightness() { if (!backlight.running) backlight.running = true; }
    property string trackTitle: player ? player.trackTitle : ""
    onTrackTitleChanged: if (initialized && trackTitle !== "" && player && player.isPlaying) flash("media", 3500)
    onVolumeChanged: if (initialized) flash("volume", 1500)
    onMutedChanged: if (initialized) flash("volume", 1500)
    onActiveWorkspaceChanged: if (initialized) flash("workspace", 1100)
    Timer { interval: 1800; running: true; onTriggered: root.initialized = true }
    Timer { id: collapse; onTriggered: root.transientPage = "" }
    SystemClock { id: clock; precision: SystemClock.Minutes }
    PwObjectTracker { objects: root.sink ? [root.sink] : [] }
    Process {
        id: network
        command: ["nmcli", "-t", "-f", "STATE", "general"]
        stdout: StdioCollector { onStreamFinished: root.connection = text.trim() || "Unknown network" }
    }
    Timer { interval: 15000; repeat: true; running: true; triggeredOnStart: true; onTriggered: if (!network.running) network.running = true }
    Process {
        id: backlight
        command: ["brightnessctl", "-c", "backlight", "-m"]
        stdout: StdioCollector { onStreamFinished: { let m = text.match(/,([0-9]+)%,/); root.brightness = m ? Number(m[1]) / 100 : -1; } }
    }
    Timer { interval: 2000; repeat: true; running: root.page === "controls"; onTriggered: root.refreshBrightness() }
    NotificationServer {
        bodySupported: true
        bodyMarkupSupported: false
        actionsSupported: false
        onNotification: n => {
            root.noticeApp = n.appName || "Notification";
            root.noticeTitle = n.summary;
            root.noticeBody = n.body;
            root.unread += 1;
            Quickshell.execDetached(["nixonomicon-event", "notification"]);
            // Store only plain text; no notification HTML or commands are evaluated.
            n.tracked = true;
            n.expire();
            if (!root.quiet) root.flash("notice", 5500);
        }
    }
    IpcHandler {
        target: "island"
        function launcher(): void { root.openPage("launcher"); }
        function session(): void { root.openPage("session"); }
        function controls(): void { root.openPage("controls"); }
        function media(): void { root.openPage("media"); }
        function calendar(): void { root.openPage("calendar"); }
        function notifications(): void { root.openPage("notice"); }
        function workspaces(): void { root.openPage("workspaces"); }
        function close(): void { root.closePage(); }
    }

    component IslandText: Text {
        color: "#f2f2f2"; font.family: "Inter"; font.pixelSize: 13; textFormat: Text.PlainText
    }
    component Tile: Rectangle {
        id: tile
        property string title: ""
        property bool selected: false
        signal clicked()
        implicitHeight: 34; implicitWidth: 80; clip: true; radius: 11
        color: tile.selected ? "#ff7417" : mouse.containsMouse ? "#333333" : "#1c1c1c"
        Behavior on color { ColorAnimation { duration: 130 } }
        IslandText { anchors.centerIn: parent; width: Math.max(0, parent.width - 10); horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight; text: tile.title; color: tile.selected ? "#121212" : "#eeeeee"; font.pixelSize: 12 }
        MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: tile.clicked() }
    }
    component Meter: Rectangle {
        property real value: 0
        height: 5; implicitHeight: 5; radius: 3; color: "#343434"
        Rectangle { width: parent.width * Math.min(1, Math.max(0, parent.value)); height: parent.height; radius: 3; color: "#ff7417"; Behavior on width { NumberAnimation { duration: 150 } } }
    }
    PanelWindow {
        id: panel
        anchors { top: true; left: true; right: true }
        implicitHeight: 470
        exclusiveZone: 42
        color: "transparent"
        WlrLayershell.keyboardFocus: root.page !== "" ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None
        mask: Region { item: island }
        FocusScope {
            id: island
            focus: true
            Keys.onEscapePressed: event => { if (root.page !== "") { event.accepted = true; root.closePage(); } }
            Connections {
                target: root
                function onPageChanged() {
                    if (root.page !== "") island.forceActiveFocus();
                }
            }
            anchors.top: parent.top; anchors.horizontalCenter: parent.horizontalCenter
            // Explicit size budgets. The full width includes the two shoulders.
            readonly property int targetWidth: Math.min(Math.max(0, panel.width - 24),
                root.mode === "idle" ? 270 : root.mode === "launcher" ? 440 :
                root.mode === "session" ? 380 :
                root.mode === "volume" || root.mode === "workspace" ? 320 :
                root.mode === "calendar" ? 380 : root.mode === "controls" ? 460 :
                root.mode === "workspaces" ? 440 : 420)
            readonly property int targetHeight: root.mode === "idle" ? 38 :
                root.mode === "launcher" ? 446 : root.mode === "session" ? 390 : root.mode === "workspace" || root.mode === "volume" ? 80 :
                root.mode === "controls" ? 286 : root.mode === "calendar" ? 326 :
                root.mode === "workspaces" ? 174 : root.mode === "media" ? 186 : 164
            width: targetWidth; height: targetHeight
            Behavior on width { NumberAnimation { duration: 320; easing.type: Easing.OutCubic } }
            Behavior on height { NumberAnimation { duration: 360; easing.type: Easing.OutCubic } }
            IslandSilhouette { id: silhouette; anchors.fill: parent }
            // Every child is contained in the inscribed rectangle, not the
            // bounding rectangle of the painted shape. The lower corner radius
            // is included, so even the compact state's bottom edge is safe.
            readonly property real inset: Math.ceil(silhouette.shoulder + silhouette.corner + 8)
            Item {
                id: header
                width: Math.min(194, Math.max(0, island.width - 2 * island.inset))
                anchors.horizontalCenter: parent.horizontalCenter
                height: 34; y: 1; clip: true
                readonly property real sideWidth: Math.max(0, Math.min(64, (width - 54) / 2))
                Item {
                    anchors.left: parent.left; anchors.verticalCenter: parent.verticalCenter
                    width: header.sideWidth; height: 28; clip: true
                    visible: width >= 40
                    Row {
                        anchors.centerIn: parent; spacing: 4
                        Repeater {
                            model: 4
                            Rectangle {
                                required property int index
                                width: root.activeWorkspace === Math.floor((root.activeWorkspace - 1) / 4) * 4 + index + 1 ? 10 : 4
                                height: 6; radius: 3; color: width > 7 ? "#ff7417" : "#646464"
                                Behavior on width { NumberAnimation { duration: 180 } }
                            }
                        }
                    }
                    MouseArea { anchors.fill: parent; onClicked: root.openPage("workspaces"); cursorShape: Qt.PointingHandCursor }
                }
                Item {
                    anchors.centerIn: parent; width: 52; height: 28; clip: true
                    IslandText { anchors.centerIn: parent; text: Qt.formatDateTime(clock.date, "HH:mm"); font.pixelSize: 13; font.weight: Font.Medium }
                    MouseArea { anchors.fill: parent; onClicked: root.openPage("calendar"); cursorShape: Qt.PointingHandCursor }
                }
                Item {
                    anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
                    width: header.sideWidth; height: 28; clip: true; visible: width >= 40
                    Row {
                        anchors.centerIn: parent; spacing: 7
                        Item {
                            width: 14; height: 12
                            Row {
                                anchors.bottom: parent.bottom; anchors.horizontalCenter: parent.horizontalCenter; spacing: 2
                                Repeater {
                                    model: 3
                                    Rectangle { required property int index; width: 3; height: 4 + index * 3; anchors.bottom: parent.bottom; radius: 1; color: root.connection.indexOf("connected") === 0 ? "#dddddd" : "#666666" }
                                }
                            }
                            Rectangle { visible: root.unread > 0; width: 5; height: 5; radius: 3; color: "#ff7417"; anchors.top: parent.top; anchors.right: parent.right }
                        }
                        Item {
                            width: 23; height: 12; visible: root.hasBattery
                            Rectangle { x: 0; y: 1; width: 20; height: 10; radius: 3; color: "transparent"; border.color: "#aaaaaa"
                                Rectangle { x: 2; y: 2; height: 6; width: 16 * Math.max(0, Math.min(100, root.batteryPercent)) / 100; radius: 1; color: root.batteryPercent < 15 ? "#e99b90" : "#f2f2f2" }
                            }
                            Rectangle { x: 21; y: 4; width: 2; height: 4; radius: 1; color: "#aaaaaa" }
                        }
                        IslandText { visible: !root.hasBattery; text: "AC"; font.pixelSize: 10 }
                    }
                    MouseArea { anchors.fill: parent; onClicked: root.openPage("controls"); cursorShape: Qt.PointingHandCursor }
                }
            }
            Item {
                id: content
                x: island.inset; y: 42
                width: Math.max(0, island.width - 2 * x)
                height: Math.max(0, island.height - y - 18)
                clip: true
                // A fixed-size page is revealed into a growing viewport. Never
                // ask a layout to squeeze its children into an unfinished morph.
                readonly property real finalInset: Math.ceil(Math.min(island.targetWidth / 8, island.targetHeight * 0.35, 14) + Math.min(island.targetWidth / 5, island.targetHeight * 0.44, 24) + 8)
                readonly property real pageWidth: Math.max(0, island.targetWidth - 2 * finalInset)
                readonly property real pageHeight: Math.max(0, island.targetHeight - y - 18)
                readonly property bool ready: width >= pageWidth - 1 && height >= pageHeight - 1
                // A new component starts transparent; fades only once it fits.
                Loader {
                    id: pageLoader
                    anchors.top: parent.top; anchors.horizontalCenter: parent.horizontalCenter
                    width: content.pageWidth; height: content.pageHeight
                    active: root.mode !== "idle"
                    sourceComponent: root.mode === "launcher" ? launcherView : root.mode === "session" ? sessionView : root.mode === "volume" ? volumeView : root.mode === "workspace" ? workspaceView : root.mode === "workspaces" ? workspacesView : root.mode === "controls" ? controlsView : root.mode === "calendar" ? calendarView : root.mode === "media" ? mediaView : noticeView
                    enabled: active && (content.ready || root.mode === "launcher")
                    onLoaded: {
                        reveal.stop(); opacity = 0;
                        if (content.ready) reveal.restart();
                        if (root.mode === "launcher" && item) item.focusSearch();
                        else if (root.mode === "session" && item) item.focusSearch();
                    }
                    opacity: 0
                    NumberAnimation { id: reveal; target: pageLoader; property: "opacity"; to: 1; duration: 150; easing.type: Easing.OutCubic }
                    Connections {
                        target: content
                        function onReadyChanged() { if (content.ready && pageLoader.active) reveal.restart(); else { reveal.stop(); pageLoader.opacity = 0; } }
                    }
                    // Focus search as soon as the launcher exists, even during expansion.
                    onEnabledChanged: {
                        if (enabled && root.mode === "launcher" && item) item.focusSearch();
                        else if (enabled && root.mode === "session" && item) item.focusSearch();
                    }
                }
            }
        }
    }
    Component {
        id: launcherView
        IslandLauncher {
            onDismissed: root.closePage()
        }
    }
    Component {
        id: sessionView
        IslandSession {
            onDismissed: root.closePage()
            onRequested: action => {
                root.closePage();
                switch (action) {
                    case "lock": Quickshell.execDetached(["nixonomicon-lock", "--manual"]); break;
                    case "suspend": Quickshell.execDetached(["systemctl", "suspend"]); break;
                    case "logout": Hyprland.dispatch(Hyprland.usingLua ? "hl.dsp.exit()" : "exit"); break;
                    case "reboot": Quickshell.execDetached(["systemctl", "reboot"]); break;
                    case "poweroff": Quickshell.execDetached(["systemctl", "poweroff"]); break;
                }
            }
        }
    }
    Component { id: volumeView
        RowLayout {
            spacing: 9
            IslandText { text: root.muted ? "Muted" : "Volume"; color: "#bbbbbb" }
            Meter { Layout.fillWidth: true; value: root.muted ? 0 : root.volume }
            IslandText { text: Math.round(root.volume * 100) + "%" }
        }
    }
    Component { id: workspaceView
        IslandText { text: "WORKSPACE  /  " + ("0" + root.activeWorkspace).slice(-2); horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; font.letterSpacing: 2; font.pixelSize: 11 }
    }
    Component { id: workspacesView
        ColumnLayout {
            IslandText { text: "WORKSPACES"; font.letterSpacing: 2; font.pixelSize: 10; color: "#a0a0a0" }
            GridLayout { columns: 6; rowSpacing: 5; columnSpacing: 5
                Repeater { model: 12; Tile { required property int index; Layout.fillWidth: true; implicitWidth: 30; title: String(index + 1); selected: root.activeWorkspace === index + 1; onClicked: root.workspace(index + 1) } }
            }
            Item { Layout.fillHeight: true }
        }
    }
    Component { id: controlsView
        ColumnLayout {
            spacing: 7
            RowLayout { IslandText { text: "CONTROL CENTRE"; font.letterSpacing: 2; font.pixelSize: 10; color: "#a0a0a0"; Layout.fillWidth: true } IslandText { text: root.hasBattery ? root.batteryPercent + "%" : "AC power"; color: "#bdbdbd" } }
            RowLayout {
                IslandText { text: "Sound"; Layout.preferredWidth: 64 }
                Slider { Layout.fillWidth: true; from: 0; to: 1; value: Math.min(1, root.volume); enabled: !!root.sink && !!root.sink.audio; onMoved: if (root.sink && root.sink.audio) root.sink.audio.volume = value
                    background: Rectangle { x: parent.leftPadding; y: parent.topPadding + (parent.availableHeight - height)/2; width: parent.availableWidth; height: 4; radius: 2; color: "#363636"; Rectangle { width: parent.width * parent.parent.visualPosition; height: 4; radius: 2; color: "#ff7417" } }
                    handle: Rectangle { x: parent.leftPadding + parent.visualPosition * (parent.availableWidth - width); y: parent.topPadding + (parent.availableHeight - height)/2; width: 13; height: 13; radius: 7; color: "#ff7417" }
                }
                Tile { title: root.muted ? "Unmute" : "Mute"; implicitWidth: 60; onClicked: if (root.sink && root.sink.audio) root.sink.audio.muted = !root.muted }
            }
            RowLayout {
                IslandText { text: "Display"; Layout.preferredWidth: 64 }
                Meter { Layout.fillWidth: true; value: root.brightness }
                Tile { title: "−"; implicitWidth: 30; enabled: root.brightness >= 0; onClicked: Quickshell.execDetached(["brightnessctl", "-c", "backlight", "set", "5%-"]) }
                Tile { title: "+"; implicitWidth: 30; enabled: root.brightness >= 0; onClicked: Quickshell.execDetached(["brightnessctl", "-c", "backlight", "set", "+5%"]) }
            }
            RowLayout {
                Tile { Layout.fillWidth: true; title: "Network"; onClicked: root.launch(["nm-connection-editor"]) }
                Tile { Layout.fillWidth: true; title: "Media"; onClicked: root.openPage("media") }
                Tile { Layout.fillWidth: true; title: "Notices " + root.unread; onClicked: root.openPage("notice") }
            }
            RowLayout {
                Tile { Layout.fillWidth: true; title: "Quiet"; selected: root.quiet; onClicked: root.quiet = !root.quiet }
                Tile { Layout.fillWidth: true; title: "Audio"; onClicked: root.launch(["pavucontrol"]) }
                Tile { Layout.fillWidth: true; title: "Lock"; onClicked: root.launch(["nixonomicon-lock", "--manual"]) }
            }
            Item { Layout.fillHeight: true }
        }
    }
    Component { id: mediaView
        ColumnLayout {
            spacing: 5
            IslandText { text: root.player ? root.player.identity.toUpperCase() : "MEDIA"; font.pixelSize: 10; font.letterSpacing: 2; color: "#aaaaaa" }
            IslandText { text: root.player ? root.player.trackTitle || "Untitled" : "Nothing playing"; font.pixelSize: 16; font.weight: Font.Medium; Layout.fillWidth: true; elide: Text.ElideRight }
            IslandText { text: root.player ? root.player.trackArtist : "Open a media player to begin."; color: "#aaaaaa"; Layout.fillWidth: true; elide: Text.ElideRight }
            RowLayout {
                Tile { Layout.fillWidth: true; title: "Previous"; enabled: !!root.player && root.player.canGoPrevious; onClicked: root.player.previous() }
                Tile { Layout.fillWidth: true; title: root.player && root.player.isPlaying ? "Pause" : "Play"; enabled: !!root.player && root.player.canTogglePlaying; onClicked: root.player.togglePlaying() }
                Tile { Layout.fillWidth: true; title: "Next"; enabled: !!root.player && root.player.canGoNext; onClicked: root.player.next() }
            }
            Item { Layout.fillHeight: true }
        }
    }
    Component { id: noticeView
        ColumnLayout {
            IslandText { text: root.noticeApp.toUpperCase() || "NOTIFICATIONS"; color: "#aaaaaa"; font.letterSpacing: 1.6; font.pixelSize: 10; Layout.fillWidth: true; elide: Text.ElideRight }
            IslandText { text: root.noticeTitle || "All clear"; font.pixelSize: 16; font.weight: Font.Medium; Layout.fillWidth: true; elide: Text.ElideRight }
            IslandText { text: root.noticeBody || "No new notifications."; color: "#bdbdbd"; Layout.fillWidth: true; wrapMode: Text.Wrap; maximumLineCount: 2; elide: Text.ElideRight }
            Item { Layout.fillHeight: true }
        }
    }
    Component { id: calendarView
        ColumnLayout {
            spacing: 6
            IslandText { text: Qt.formatDateTime(clock.date, "dddd, d MMMM"); font.pixelSize: 17; font.weight: Font.Medium }
            GridLayout {
                columns: 7; columnSpacing: 3; rowSpacing: 3
                Repeater { model: ["M", "T", "W", "T", "F", "S", "S"]; IslandText { required property string modelData; text: modelData; color: "#888888"; Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter } }
                Repeater {
                    model: 42
                    Rectangle {
                        required property int index
                        property int offset: (new Date(clock.date.getFullYear(), clock.date.getMonth(), 1).getDay() + 6) % 7
                        property int day: index - offset + 1
                        property bool validDay: day > 0 && day <= new Date(clock.date.getFullYear(), clock.date.getMonth()+1, 0).getDate()
                        property bool today: validDay && day === clock.date.getDate()
                        Layout.fillWidth: true; implicitHeight: 24; radius: 8; color: today ? "#ff7417" : "transparent"
                        IslandText { anchors.centerIn: parent; text: parent.validDay ? parent.day : ""; color: parent.today ? "#121212" : "#eeeeee"; font.pixelSize: 12 }
                    }
                }
            }
            Item { Layout.fillHeight: true }
        }
    }
}
