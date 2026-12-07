import XCTest
@testable import YnifedNativeBridge

final class RepoBridgeTests: XCTestCase {
    func testSnapshotIDBoundary() {
        XCTAssertTrue(YnifedNativeBridge.isValidSnapshotID("snapshot-2026.12.07"))
        XCTAssertFalse(YnifedNativeBridge.isValidSnapshotID("../escape"))
        XCTAssertFalse(YnifedNativeBridge.isValidSnapshotID("bad id"))
    }
}
