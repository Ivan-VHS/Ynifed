import RepoBridgeC

/// Read-only validation helper for stable decision snapshot identifiers.
public enum YnifedNativeBridge {
    public static func isValidSnapshotID(_ identifier: String) -> Bool {
        // A C string cannot represent an embedded NUL. Reject it before crossing
        // the ABI so a valid prefix cannot be mistaken for the whole Swift value.
        guard !identifier.utf8.contains(0) else {
            return false
        }
        return identifier.withCString {
            ynifed_snapshot_id_valid($0, identifier.utf8.count + 1) != 0
        }
    }
}
