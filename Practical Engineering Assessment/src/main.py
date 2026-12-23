"""Demo script for ConfigurationService.

Run from Practical Engineering Assessment/src/:
    python main.py

Run from Practical Engineering Assessment/:
    python src/main.py
"""

from config_service import ConfigurationService


def main() -> None:
    """Demonstrate all four operations and rules from the problem statement."""
    config = ConfigurationService()

    # 1. Set values using the problem example and other basic Python types
    config.set("DatabaseTimeout", 30)
    config.set("MaxRetryCount", 3)
    config.set("FeatureXEnabled", True)
    config.set("ApplicationName", "OrderService")
    config.set("RetryBackoffSeconds", 1.5)
    config.set("OptionalCallback", None)
    config.set("AllowedRegions", ["us-east-1", "eu-west-1"])
    config.set("Logging", {"level": "INFO", "json": False})

    print("1. Initial values")
    print("   DatabaseTimeout     :", config.get("DatabaseTimeout"))
    print("   MaxRetryCount       :", config.get("MaxRetryCount"))
    print("   FeatureXEnabled     :", config.get("FeatureXEnabled"))
    print("   ApplicationName     :", config.get("ApplicationName"))
    print("   RetryBackoffSeconds :", config.get("RetryBackoffSeconds"))
    print("   OptionalCallback    :", config.get("OptionalCallback"))
    print("   AllowedRegions      :", config.get("AllowedRegions"))
    print("   Logging             :", config.get("Logging"))

    # 2. Rule 1: Keys are case-insensitive (and surrounding spaces are ignored)
    print("\n2. Case-insensitive lookup")
    print("   databasetimeout     :", config.get("databasetimeout"))
    print("   FEATUREXENABLED     :", config.get("FEATUREXENABLED"))
    print("   '  maxretrycount  ' :", config.get("  maxretrycount  "))

    # 3. Rule 2: Setting an existing key updates its value (no duplicate created)
    config.set("DATABASETIMEOUT", 60)
    print("\n3. Update existing key (DATABASETIMEOUT -> 60)")
    print("   DatabaseTimeout     :", config.get("DatabaseTimeout"))

    # 4. contains() distinguishes a stored None value from a missing key
    print("\n4. contains() checks")
    print("   contains('DatabaseTimeout')  :", config.contains("DatabaseTimeout"))
    print("   contains('OptionalCallback') :", config.contains("OptionalCallback"))
    print("   contains('MissingKey')       :", config.contains("MissingKey"))

    # 5. Rule 3: Missing keys return None (or a custom default)
    print("\n5. Missing keys")
    print("   get('MissingKey')             :", config.get("MissingKey"))
    print("   get('MissingKey', 'fallback') :", config.get("MissingKey", "fallback"))

    # 6. Mutable values are isolated via deepcopy
    print("\n6. Mutable value isolation")
    regions = config.get("AllowedRegions")
    regions.append("ap-south-1")
    print("   Modified local copy   :", regions)
    print("   Stored AllowedRegions :", config.get("AllowedRegions"))

    # 7. remove() returns True when deleted, False when missing
    print("\n7. remove() keys")
    print("   remove('featurexenabled')       :", config.remove("featurexenabled"))
    print("   contains('FeatureXEnabled')     :", config.contains("FeatureXEnabled"))
    print("   remove('FeatureXEnabled') again :", config.remove("FeatureXEnabled"))

    # 8. Invalid keys raise TypeError (wrong type) or ValueError (empty/spaces)
    print("\n8. Invalid key handling")
    for bad_key in ("", "   ", None, 123):
        try:
            config.get(bad_key)  # type: ignore[arg-type]
        except (TypeError, ValueError) as exc:
            print(f"   get({bad_key!r}) -> {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()
