# SPDX-License-Identifier: MIT
"""Return Reason Radar — COD return root-cause analysis for Bangladesh sellers."""

from .analyze import Order, Report, analyze, classify, parse_csv
from .taxonomy import CATEGORIES, Category

__version__ = "0.1.0"
__all__ = ["CATEGORIES", "Category", "Order", "Report", "analyze",
           "classify", "parse_csv", "__version__"]
