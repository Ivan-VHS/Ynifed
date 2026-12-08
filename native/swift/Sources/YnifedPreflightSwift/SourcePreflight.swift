import Foundation
import YnifedPreflightCore

public struct YNISourceSummary: Equatable, Sendable { public let byteCount: UInt64; public let lineCount: UInt64 }
public enum YNIPreflightError: Error, Equatable { case invalidArgument, cannotOpen, exceedsByteLimit, forbiddenControlByte, readFailure }
public enum YNISourcePreflight {
    /// Checks bounded source bytes before the full native YNI grammar/semantic validator runs.
    public static func inspect(fileURL: URL, maxBytes: UInt64 = 8 * 1024 * 1024) throws -> YNISourceSummary {
        var bytes: UInt64 = 0; var lines: UInt64 = 0
        let status = fileURL.path.withCString { ynifed_source_preflight($0, maxBytes, &bytes, &lines) }
        switch status {
        case 0: return YNISourceSummary(byteCount: bytes, lineCount: lines)
        case -1: throw YNIPreflightError.invalidArgument
        case -2: throw YNIPreflightError.cannotOpen
        case -3: throw YNIPreflightError.exceedsByteLimit
        case -4: throw YNIPreflightError.forbiddenControlByte
        case -5: throw YNIPreflightError.readFailure
        default: throw YNIPreflightError.readFailure
        }
    }
}