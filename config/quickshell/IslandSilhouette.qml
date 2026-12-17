import QtQuick
import QtQuick.Shapes

Shape {
    id: silhouette
    preferredRendererType: Shape.CurveRenderer
    antialiasing: true
    asynchronous: false
    // Radii depend on the *animated* geometry, not the selected state.
    // Compact and expanded shapes therefore have the same topology.
    readonly property real shoulder: Math.min(width / 8, height * 0.35, 14)
    readonly property real corner: Math.min(width / 5, height * 0.44, 24)
    readonly property real k: 0.5522847498307936
    ShapePath {
        strokeWidth: -1
        strokeColor: "transparent"
        fillColor: "#090909"
        startX: 0; startY: 0
        // Quarter-circle shoulder; horizontal tangent at screen edge,
        // vertical tangent at the wall. The other side mirrors it.
        PathCubic {
            control1X: silhouette.k * silhouette.shoulder; control1Y: 0
            control2X: silhouette.shoulder; control2Y: (1 - silhouette.k) * silhouette.shoulder
            x: silhouette.shoulder; y: silhouette.shoulder
        }
        PathLine { x: silhouette.shoulder; y: silhouette.height - silhouette.corner }
        PathCubic {
            control1X: silhouette.shoulder; control1Y: silhouette.height - (1 - silhouette.k) * silhouette.corner
            control2X: silhouette.shoulder + (1 - silhouette.k) * silhouette.corner; control2Y: silhouette.height
            x: silhouette.shoulder + silhouette.corner; y: silhouette.height
        }
        PathLine { x: silhouette.width - silhouette.shoulder - silhouette.corner; y: silhouette.height }
        PathCubic {
            control1X: silhouette.width - silhouette.shoulder - (1 - silhouette.k) * silhouette.corner; control1Y: silhouette.height
            control2X: silhouette.width - silhouette.shoulder; control2Y: silhouette.height - (1 - silhouette.k) * silhouette.corner
            x: silhouette.width - silhouette.shoulder; y: silhouette.height - silhouette.corner
        }
        PathLine { x: silhouette.width - silhouette.shoulder; y: silhouette.shoulder }
        PathCubic {
            control1X: silhouette.width - silhouette.shoulder; control1Y: (1 - silhouette.k) * silhouette.shoulder
            control2X: silhouette.width - silhouette.k * silhouette.shoulder; control2Y: 0
            x: silhouette.width; y: 0
        }
        PathLine { x: 0; y: 0 }
    }
}
