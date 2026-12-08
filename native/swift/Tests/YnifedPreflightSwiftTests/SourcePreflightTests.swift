import Foundation
import XCTest
@testable import YnifedPreflightSwift
final class SourcePreflightTests: XCTestCase {
    private func temporaryFile(_ data: Data) throws -> URL {
        let url = FileManager.default.temporaryDirectory.appendingPathComponent("ynifed-\(UUID().uuidString).yni")
        try data.write(to: url); return url
    }
    func testCountsBoundedUTF8Lines() throws {
        let url = try temporaryFile(Data("federation \"demo\" version \"1.0\" {\n}\n".utf8)); defer { try? FileManager.default.removeItem(at: url) }
        XCTAssertEqual(try YNISourcePreflight.inspect(fileURL: url), YNISourceSummary(byteCount: 36, lineCount: 2))
    }
    func testRejectsFilesOverConfiguredLimit() throws {
        let url = try temporaryFile(Data(repeating: 0x61, count: 20)); defer { try? FileManager.default.removeItem(at: url) }
        XCTAssertThrowsError(try YNISourcePreflight.inspect(fileURL: url, maxBytes: 10)) { XCTAssertEqual($0 as? YNIPreflightError, .exceedsByteLimit) }
    }
    func testRejectsNulAndForbiddenControlBytes() throws {
        let url = try temporaryFile(Data([0x61, 0x00, 0x62])); defer { try? FileManager.default.removeItem(at: url) }
        XCTAssertThrowsError(try YNISourcePreflight.inspect(fileURL: url)) { XCTAssertEqual($0 as? YNIPreflightError, .forbiddenControlByte) }
    }
    func testMissingFileIsReported() {
        let url = FileManager.default.temporaryDirectory.appendingPathComponent("ynifed-missing-\(UUID().uuidString).yni")
        XCTAssertThrowsError(try YNISourcePreflight.inspect(fileURL: url)) { XCTAssertEqual($0 as? YNIPreflightError, .cannotOpen) }
    }
}