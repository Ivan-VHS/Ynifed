import XCTest
@testable import YnifedNativeBridge

final class RepoBridgeTests: XCTestCase {
    func testSnapshotIDBoundary() {
        XCTAssertTrue(YnifedNativeBridge.isValidSnapshotID("snapshot-2026.12.07"))
        XCTAssertTrue(YnifedNativeBridge.isValidSnapshotID(String(repeating: "a", count: 96)))
        XCTAssertFalse(YnifedNativeBridge.isValidSnapshotID(String(repeating: "a", count: 97)))
        XCTAssertFalse(YnifedNativeBridge.isValidSnapshotID(""))
        XCTAssertFalse(YnifedNativeBridge.isValidSnapshotID("../escape"))
        XCTAssertFalse(YnifedNativeBridge.isValidSnapshotID("bad id"))
        XCTAssertFalse(YnifedNativeBridge.isValidSnapshotID("снимок"))
    }

    func testEmbeddedNULIsRejectedBeforeCallingTheCABI() {
        XCTAssertFalse(YnifedNativeBridge.isValidSnapshotID("snapshot\0tail"))
    }
}
