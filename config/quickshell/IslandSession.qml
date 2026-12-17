import QtQuick
import QtQuick.Layouts
import QtQuick.Controls
import "Fuzzy.js" as Fuzzy

FocusScope {
    id: menu
    signal dismissed()
    signal requested(string action)
    property int current: 0
    property var results: []
    function focusSearch() { search.forceActiveFocus() }
    function filter() {
        if (!search || !actions) return;
        var ranked = actions.map((a,i)=>({action:a, index:i, score:Fuzzy.rank(a.label,a.key+" "+a.aliases,search.text)})).filter(a=>a.score>=0);
        ranked.sort((a,b)=>b.score-a.score || a.index-b.index);
        results=ranked.map(a=>a.action); current=results.length ? 0 : -1; pending="";
    }
    Component.onCompleted: filter()
    property string pending: ""
    readonly property var actions: [
        { key: "lock", label: "Lock screen", aliases: "secure screen lock", glyph: "󰌾" },
        { key: "suspend", label: "Suspend", aliases: "sleep standby", glyph: "󰒲" },
        { key: "logout", label: "Log out", aliases: "logout exit sign out", glyph: "󰍃" },
        { key: "reboot", label: "Restart", aliases: "reboot restart", glyph: "󰜉" },
        { key: "poweroff", label: "Shut down", aliases: "shutdown poweroff power off", glyph: "󰐥" }
    ]
    function activate(index) {
        if (index < 0 || index >= results.length) return;
        const action = results[index].key;
        if (action === "lock" || action === "suspend") { requested(action); return; }
        if (pending === action) { requested(action); return; }
        pending = action;
    }
    function move(delta) {
        if (!results.length) return;
        current = (current + delta + results.length) % results.length;
        pending = "";
    }
    ColumnLayout {
        anchors.fill: parent
        spacing: 5
        TextField {
            id: search
            Layout.fillWidth: true; Layout.preferredHeight: 40
            placeholderText: "Search session actions"; placeholderTextColor: "#858585"
            color: "#f2f2f2"; font.family: "Inter"; font.pixelSize: 14; leftPadding: 12
            background: Rectangle { radius: 11; color: "#1c1c1c"; border.color: "#363636" }
            onTextChanged: menu.filter()
            Keys.onPressed: event => {
                if (event.key === Qt.Key_Escape) { event.accepted = true; menu.dismissed() }
                else if (event.key === Qt.Key_Up || event.key === Qt.Key_Down) { menu.move(event.key === Qt.Key_Up ? -1 : 1); event.accepted = true }
                else if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) { if (!event.isAutoRepeat) menu.activate(menu.current); event.accepted = true }
            }
        }
        Text {
            Layout.fillWidth: true; Layout.preferredHeight: 20
            text: search.text.trim() ? "RESULTS" : "SESSION"; color: "#a0a0a0"; font.family: "Inter"; font.pixelSize: 10; font.letterSpacing: 2
        }
        Repeater {
            model: menu.results
            Rectangle {
                id: row
                required property int index
                required property var modelData
                Layout.fillWidth: true; Layout.preferredHeight: 40; radius: 10
                property bool selected: menu.current === index
                property bool confirm: menu.pending === modelData.key
                color: confirm ? "#422526" : selected ? "#292929" : "#171717"
                Behavior on color { ColorAnimation { duration: 120 } }
                RowLayout {
                    anchors.fill: parent; anchors.leftMargin: 12; anchors.rightMargin: 12; spacing: 12
                    Text { text: row.modelData.glyph; font.family: "JetBrainsMono Nerd Font"; font.pixelSize: 17; color: row.confirm ? "#ffa2a2" : "#dedede"; Layout.preferredWidth: 22 }
                    Text { text: row.confirm ? "Confirm " + row.modelData.label.toLowerCase() : row.modelData.label; color: row.confirm ? "#ffa2a2" : "#ededed"; font.family: "Inter"; font.pixelSize: 13; Layout.fillWidth: true; elide: Text.ElideRight }
                    Text { text: "↵"; color: "#ff7417"; visible: row.selected; font.pixelSize: 13 }
                }
                MouseArea {
                    anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                    onEntered: if (menu.current !== row.index) { menu.current = row.index; menu.pending = ""; }
                    onClicked: { menu.current = row.index; menu.focusSearch(); menu.activate(row.index); }
                }
            }
        }
        Text { Layout.fillWidth: true; visible: menu.results.length === 0; text: "No matching actions"; color: "#999999"; font.pixelSize: 13 }
        Text {
            Layout.fillWidth: true; Layout.preferredHeight: 20
            text: menu.pending ? "Enter again to confirm · Esc cancel" : "↑ ↓  Select     ↵  Open     Esc  Close"
            color: "#999999"; font.family: "Inter"; font.pixelSize: 11; elide: Text.ElideRight
        }
        Item { Layout.fillHeight: true }
    }
}
