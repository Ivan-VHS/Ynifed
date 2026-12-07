// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "YnifedNativeBridge",
    products: [.library(name: "YnifedNativeBridge", targets: ["YnifedNativeBridge"])],
    targets: [
        .target(name: "RepoBridgeC", path: "Sources/RepoBridgeC", publicHeadersPath: "include"),
        .target(name: "YnifedNativeBridge", dependencies: ["RepoBridgeC"], path: "Sources/RepoBridgeSwift"),
        .testTarget(name: "RepoBridgeTests", dependencies: ["YnifedNativeBridge"], path: "Tests/RepoBridgeTests")
    ]
)
