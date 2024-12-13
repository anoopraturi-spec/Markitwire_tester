"""Extra attribute constants needed for compilation"""

extra_attrs = [

    # These symbols don't yet exist as attributes in the templates but have
    # been added intentionally so that clients can be ready to use them
    # if/when they are created.
    "Clearing Batch ID", "Margin Run Preference",

    # Used by the chat restore entity
    "Float Stub Pos", "Float Stub Pos 2",

    # Used by the duplication options dialog
    "Preserve Dates",

    # Used by future proofed additional payment handling
    "Additional Payment 7",

    # Used by Zero coupon rates products for selecting fixed amount ccy
    "ZC Fixed Amount Ccy",

    # Used by participant overlays
    "Other SPN Number",
    "Private Master Agreement",
]

