import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Quickshell
import "Fuzzy.js" as Fuzzy

FocusScope {
    id: launcher
    signal dismissed()
    property var results: []
    function focusSearch() { search.forceActiveFocus(); }
    function filter() {
        if (!search || !list) return;
        const query = search.text.trim().toLowerCase();
        const terms = query.split(/\s+/).filter(t => t.length > 0);
        const apps = DesktopEntries.applications.values;
        let matches = [];
        for (let i = 0; i < apps.length; i++) {
            const app = apps[i];
            if (!app || app.noDisplay || !app.name || app.command.length === 0) continue;
            const name = app.name.toLowerCase();
            const other = [app.genericName || "", app.comment || "", app.id || "", (app.keywords || []).join(" "), (app.categories || []).join(" ")].join(" ").toLowerCase();
            const score = Fuzzy.rank(name, other, query);
            if (score >= 0) matches.push({ app: app, score: score });
        }
        matches.sort((a, b) => b.score - a.score || a.app.name.localeCompare(b.app.name));
        results = matches.map(m => m.app);
        list.currentIndex = results.length ? 0 : -1;
        if (results.length) list.positionViewAtBeginning();
    }
    function moveSelection(delta) {
        if (!results.length) return;
        list.currentIndex = Math.max(0, Math.min(results.length - 1, list.currentIndex + delta));
        list.positionViewAtIndex(list.currentIndex, ListView.Contain);
    }
    function activate(index) {
        if (index < 0 || index >= results.length) return;
        const app = results[index];
        // DesktopEntry.execute currently ignores Terminal=true; handle that
        // explicitly using Kitty and an argv array rather than a shell string.
        if (app.runInTerminal) {
            let argv = ["kitty"];
            if (app.workingDirectory) argv.push("--working-directory=" + app.workingDirectory);
            argv.push("--");
            for (const arg of app.command) argv.push(arg);
            Quickshell.execDetached(argv);
        } else app.execute();
        dismissed();
    }
    Component.onCompleted: filter()
    Connections {
        target: DesktopEntries
        function onApplicationsChanged() { launcher.filter(); }
    }
    ColumnLayout {
        anchors.fill: parent; spacing: 8
        Rectangle {
            Layout.fillWidth: true; Layout.preferredHeight: 40; radius: 11; color: "#1c1c1c"
            border.color: "#363636"; border.width: 1
            RowLayout {
                anchors.fill: parent; anchors.leftMargin: 12; anchors.rightMargin: 12; spacing: 10
                Item {
                    Layout.preferredWidth: 15; Layout.preferredHeight: 15
                    Rectangle { x: 1; y: 1; width: 10; height: 10; radius: 5; color: "transparent"; border.color: "#a5a5a5"; border.width: 1.5 }
                    Rectangle { x: 10; y: 10; width: 5; height: 1.5; radius: 1; rotation: 45; color: "#a5a5a5" }
                }
                TextField {
                    id: search
                    Layout.fillWidth: true; Layout.fillHeight: true
                    padding: 0; background: null
                    placeholderText: "Search applications"; placeholderTextColor: "#858585"
                    color: "#f2f2f2"; selectionColor: "#ff7417"; selectedTextColor: "#101112"
                    font.family: "Inter"; font.pixelSize: 14
                    onTextChanged: launcher.filter()
                    Keys.onPressed: event => {
                        if (event.key === Qt.Key_Down) { launcher.moveSelection(1); event.accepted = true; }
                        else if (event.key === Qt.Key_Up) { launcher.moveSelection(-1); event.accepted = true; }
                        else if (event.key === Qt.Key_Escape) { launcher.dismissed(); event.accepted = true; }
                        else if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) { launcher.activate(list.currentIndex); event.accepted = true; }
                    }
                }
                Text { text: "ESC"; color: "#858585"; font.family: "Inter"; font.pixelSize: 10
                    MouseArea { anchors.fill: parent; onClicked: launcher.dismissed() }
                }
            }
        }
        Text { Layout.fillWidth: true; Layout.leftMargin: 6; text: search.text.trim() ? "RESULTS" : "APPLICATIONS"; color: "#999999"; font.family: "Inter"; font.pixelSize: 10; font.letterSpacing: 1.4 }
        ListView {
            id: list
            Layout.fillWidth: true; Layout.fillHeight: true; clip: true
            model: launcher.results; spacing: 3; boundsBehavior: Flickable.StopAtBounds
            keyNavigationEnabled: false; highlightFollowsCurrentItem: true
            highlightMoveDuration: 110; highlightResizeDuration: 0
            highlight: Rectangle { radius: 10; color: "#242424"; border.color: "#ff7417" }
            delegate: Item {
                id: row
                required property var modelData
                required property int index
                width: ListView.view.width; height: 43
                RowLayout {
                    anchors.fill: parent; anchors.leftMargin: 10; anchors.rightMargin: 10; spacing: 11
                    Image {
                        Layout.preferredWidth: 24; Layout.preferredHeight: 24
                        source: Quickshell.iconPath(row.modelData.icon || "application-x-executable", "application-x-executable")
                        sourceSize.width: 48; sourceSize.height: 48; fillMode: Image.PreserveAspectFit; smooth: true; asynchronous: true
                    }
                    ColumnLayout {
                        Layout.fillWidth: true; spacing: 2
                        Text { Layout.fillWidth: true; text: row.modelData.name; textFormat: Text.PlainText; elide: Text.ElideRight; color: "#f2f2f2"; font.family: "Inter"; font.pixelSize: 13 }
                        Text { Layout.fillWidth: true; visible: text.length > 0; text: row.modelData.genericName || row.modelData.comment || ""; textFormat: Text.PlainText; elide: Text.ElideRight; color: "#999999"; font.family: "Inter"; font.pixelSize: 10 }
                    }
                    Text { text: "↵"; visible: row.index === list.currentIndex; color: "#ff7417"; font.pixelSize: 14 }
                }
                MouseArea { anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onPositionChanged: if (containsMouse) list.currentIndex = row.index; onClicked: launcher.activate(row.index) }
            }
            Text { anchors.centerIn: parent; visible: list.count === 0; text: "No matching applications"; color: "#999999"; font.family: "Inter"; font.pixelSize: 13 }
            ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
        }
        Item {
            Layout.fillWidth: true; Layout.preferredHeight: 18
            Text { anchors.left: parent.left; anchors.verticalCenter: parent.verticalCenter; text: launcher.results.length + " apps"; color: "#858585"; font.family: "Inter"; font.pixelSize: 11 }
            Text { anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter; text: "↑ ↓  Select     ↵  Open"; color: "#a0a0a0"; font.family: "Inter"; font.pixelSize: 11 }
        }
    }
}
