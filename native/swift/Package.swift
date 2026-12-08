// swift-tools-version: 6.0
import PackageDescription
let package = Package(name: "YnifedNativePreflight", products: [.library(name: "YnifedPreflightSwift", targets: ["YnifedPreflightSwift"])], targets: [
 .target(name: "YnifedPreflightCore", path: "Sources/YnifedPreflightCore", publicHeadersPath: "include", cSettings: [.unsafeFlags(["-std=c11"])]),
 .target(name: "YnifedPreflightSwift", dependencies: ["YnifedPreflightCore"], path: "Sources/YnifedPreflightSwift"),
 .testTarget(name: "YnifedPreflightSwiftTests", dependencies: ["YnifedPreflightSwift"], path: "Tests/YnifedPreflightSwiftTests")
])