// swift-tools-version: 6.0
import PackageDescription

// Three layers, each a target in src/ (docs/adr/0001): Core holds the app's logic and imports no UI framework,
// UI holds the SwiftUI views over it, App only starts the app. A target may use only the targets listed as its
// dependencies, so the direction App → UI → Core is checked by the compiler.
let package = Package(
    name: "{{module}}",
    platforms: [.macOS(.v14)],
    products: [
        .executable(name: "{{module}}", targets: ["{{module}}"])
    ],
    targets: [
        .target(name: "{{module}}Core", path: "src/{{module}}Core"),
        .target(name: "{{module}}UI", dependencies: ["{{module}}Core"], path: "src/{{module}}UI"),
        .executableTarget(name: "{{module}}", dependencies: ["{{module}}UI"], path: "src/{{module}}"),
        .testTarget(name: "{{module}}CoreTests", dependencies: ["{{module}}Core"], path: "tests/{{module}}CoreTests"),
    ]
)
