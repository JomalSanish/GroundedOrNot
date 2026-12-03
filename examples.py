"""Fictional policies and answers with expected support verdicts."""

EXAMPLES = (
    (
        "Supported",
        "Customers can pause their subscription once per billing cycle. "
        "Access stays active until the end of the current billing period.",
        "Customers can pause their subscription once per billing cycle.",
        ("supported",),
        "",
    ),
    (
        "Unsupported",
        "The plan includes email support on weekdays.",
        "The plan includes phone support on weekends.",
        ("unsupported",),
        "",
    ),
    (
        "Mixed",
        "Unopened items can be returned within 30 days of delivery. "
        "Customers pay return shipping.",
        "Unopened items can be returned within 30 days of delivery, "
        "and we'll email you a prepaid shipping label.",
        ("supported", "unsupported"),
        "Customers pay return shipping.",
    ),
    (
        "Contradicts the policy",
        "Customers cannot transfer store credit to another account.",
        "Customers can transfer store credit to another account.",
        ("contradicted",),
        "",
    ),
    (
        "Off topic",
        "Digital receipts are available in order history.",
        "Octopuses have three hearts.",
        ("unsupported",),
        "",
    ),
)
