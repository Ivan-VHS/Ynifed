import RepoBridgeC

/// Read-only validation helper for stable decision snapshot identifiers.
public enum YnifedNativeBridge {
    public static func isValidSnapshotID(_ identifier: String) -> Bool {
        identifier.withCString { ynifed_snapshot_id_valid($0, identifier.utf8.count + 1) != 0 }
    }
}
