# SPDX-License-Identifier: MIT
"""Return-reason taxonomy for Bangladesh COD / F-commerce orders.

Keywords cover English, Banglish (Roman Bangla) and Bangla script as sellers
actually write them in courier remarks and order sheets. Matching is
substring based on normalised text; categories are checked in priority order
so a specific cause (damaged, wrong size) wins over a generic one
(changed mind).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Category:
    key: str
    label_en: str
    label_bn: str
    owner: str  # seller | courier | customer | product
    preventable: bool
    keywords: tuple[str, ...]
    action_en: str
    action_bn: str


CATEGORIES: tuple[Category, ...] = (
    Category(
        "quality_damage", "Damaged / defective product", "ক্ষতিগ্রস্ত / ত্রুটিপূর্ণ পণ্য",
        "product", True,
        ("damaged", "broken", "defect", "torn", "cracked", "not working", "faulty",
         "vanga", "bhanga", "chera", "noshto", "nosto", "kharap product",
         "ভাঙা", "ছেঁড়া", "নষ্ট", "ত্রুটি", "ক্ষতিগ্রস্ত"),
        "Add a pre-dispatch QC photo check and stronger packaging for this SKU; claim courier damage with photos where applicable.",
        "পাঠানোর আগে QC ছবি যাচাই ও মজবুত প্যাকেজিং যোগ করুন; প্রযোজ্য হলে ছবিসহ কুরিয়ারে ড্যামেজ ক্লেইম করুন।",
    ),
    Category(
        "size_fit", "Wrong size / fit", "সাইজ / ফিট মেলেনি",
        "product", True,
        ("size", "too small", "too big", "fit", "tight", "loose",
         "size mile nai", "size hoyni", "boro hoyeche", "choto hoyeche", "tight hoy",
         "সাইজ", "বড় হয়েছে", "ছোট হয়েছে", "ফিট"),
        "Publish a Bangla size chart with inch measurements and confirm size in the confirmation call.",
        "ইঞ্চি মাপসহ বাংলা সাইজ চার্ট দিন এবং কনফার্মেশন কলে সাইজ নিশ্চিত করুন।",
    ),
    Category(
        "product_mismatch", "Product not as shown", "ছবির মতো পণ্য নয়",
        "seller", True,
        ("not as shown", "different color", "colour mismatch", "color mismatch",
         "wrong product", "wrong item", "different from picture", "fake product",
         "chobir moto na", "rong alada", "color alada", "onno product", "vul product",
         "ছবির মতো না", "রং আলাদা", "ভুল পণ্য", "অন্য পণ্য"),
        "Reshoot with real, unfiltered photos/video and state colour/fabric limits in the listing.",
        "আসল, ফিল্টারছাড়া ছবি/ভিডিও দিন এবং লিস্টিংয়ে রং/কাপড়ের সীমা স্পষ্ট লিখুন।",
    ),
    Category(
        "wrong_address", "Wrong / incomplete address", "ভুল / অসম্পূর্ণ ঠিকানা",
        "seller", True,
        ("wrong address", "address wrong", "incomplete address", "address not found",
         "house not found", "location not found",
         "thikana vul", "vul thikana", "thikana mile nai", "basa khuje pay nai",
         "ভুল ঠিকানা", "ঠিকানা মেলেনি", "বাসা খুঁজে পায়নি"),
        "Confirm district, area, landmark and holding/road in the confirmation message before dispatch.",
        "পাঠানোর আগে জেলা, এলাকা, ল্যান্ডমার্ক ও হোল্ডিং/রোড কনফার্মেশন মেসেজে নিশ্চিত করুন।",
    ),
    Category(
        "unreachable_phone", "Customer unreachable by phone", "ফোনে পাওয়া যায়নি",
        "customer", True,
        ("unreachable", "phone off", "switched off", "no answer", "not responding",
         "phone dhore nai", "phone dhore na", "call dhore nai", "phone bondho",
         "number bondho", "jogajog kora jay nai",
         "ফোন ধরেনি", "ফোন বন্ধ", "যোগাযোগ করা যায়নি"),
        "Verify the number with a confirmation call/message before dispatch and note an alternate number.",
        "পাঠানোর আগে কনফার্মেশন কল/মেসেজে নম্বর যাচাই করুন এবং বিকল্প নম্বর নিন।",
    ),
    Category(
        "delivery_charge_surprise", "Delivery-charge surprise", "ডেলিভারি চার্জ নিয়ে আপত্তি",
        "seller", True,
        ("delivery charge", "charge beshi", "delivery charge beshi", "charge niye",
         "free delivery", "charge dite chaay na", "charge dibe na",
         "ডেলিভারি চার্জ", "চার্জ বেশি", "চার্জ দেবে না"),
        "State the exact delivery charge in the listing, inbox reply and confirmation message — before dispatch.",
        "লিস্টিং, ইনবক্স রিপ্লাই ও কনফার্মেশন মেসেজে সঠিক ডেলিভারি চার্জ আগেই জানান।",
    ),
    Category(
        "price_dispute", "Price dispute / discount demand", "দাম নিয়ে আপত্তি",
        "customer", True,
        ("price high", "too expensive", "discount", "dam beshi", "dam kom", "kom dam",
         "offer chaay", "দাম বেশি", "দাম কম", "ডিসকাউন্ট"),
        "Repeat total payable (product + delivery) in confirmation; do not renegotiate at the doorstep.",
        "কনফার্মেশনে মোট পরিশোধযোগ্য (পণ্য + ডেলিভারি) আবার জানান; দরজায় দামাদামি নয়।",
    ),
    Category(
        "late_delivery", "Delivered too late", "দেরিতে ডেলিভারি",
        "courier", True,
        ("late delivery", "too late", "delayed", "deri hoyeche", "onek deri",
         "deri kore", "সময়মতো পায়নি", "দেরি হয়েছে", "অনেক দেরি"),
        "Set a realistic delivery-day promise per district and escalate parcels past SLA before the customer gives up.",
        "জেলা অনুযায়ী বাস্তবসম্মত ডেলিভারির দিন বলুন এবং SLA পেরোলেই কাস্টমার হাল ছাড়ার আগে এসকেলেট করুন।",
    ),
    Category(
        "courier_issue", "Courier service issue", "কুরিয়ার সার্ভিস সমস্যা",
        "courier", False,
        ("courier rude", "rider rude", "delivery man", "courier problem",
         "rider ashe nai", "delivery man ashe nai", "courier kharap",
         "রাইডার আসেনি", "কুরিয়ার খারাপ"),
        "Log rider/courier complaints with parcel ID and raise them in the weekly courier review.",
        "পার্সেল আইডিসহ রাইডার/কুরিয়ার অভিযোগ লগ করুন এবং সাপ্তাহিক কুরিয়ার রিভিউতে তুলুন।",
    ),
    Category(
        "cash_unavailable", "Cash not available at delivery", "ডেলিভারির সময় টাকা ছিল না",
        "customer", True,
        ("no cash", "cash nai", "taka nai", "taka chilo na", "salary pay nai",
         "bikash e dibe", "টাকা ছিল না", "টাকা নেই", "বেতন পায়নি"),
        "Confirm payment readiness and offer bKash/Nagad advance for repeat cash-unavailable cases.",
        "পেমেন্ট প্রস্তুতি নিশ্চিত করুন; বারবার এমন হলে বিকাশ/নগদ অ্যাডভান্স অফার করুন।",
    ),
    Category(
        "duplicate_order", "Duplicate order", "ডুপ্লিকেট অর্ডার",
        "seller", True,
        ("duplicate", "already ordered", "double order", "dui bar order",
         "agei order koreche", "ডুপ্লিকেট", "দুইবার অর্ডার"),
        "Deduplicate by phone number across page, inbox and website before dispatch.",
        "পাঠানোর আগে পেজ, ইনবক্স ও ওয়েবসাইট জুড়ে ফোন নম্বর দিয়ে ডুপ্লিকেট যাচাই করুন।",
    ),
    Category(
        "fake_or_no_intent", "Fake / no-intent order", "ভুয়া / অনিচ্ছুক অর্ডার",
        "customer", True,
        ("fake order", "fake", "refused", "refuse", "cancelled by customer",
         "customer cancel", "order kore nai", "ami order kori nai", "nebe na",
         "nite chaay na", "vua order", "ভুয়া অর্ডার", "অর্ডার করেনি", "নেবে না", "ক্যানসেল"),
        "Require confirmation call for all orders and delivery-charge advance for risky numbers/areas.",
        "সব অর্ডারে কনফার্মেশন কল বাধ্যতামূলক করুন; ঝুঁকিপূর্ণ নম্বর/এলাকায় ডেলিভারি চার্জ অ্যাডভান্স নিন।",
    ),
    Category(
        "changed_mind", "Changed mind", "মন বদলেছে",
        "customer", False,
        ("changed mind", "no longer need", "lagbe na", "dorkar nai", "mon bodleche",
         "লাগবে না", "দরকার নেই", "মন বদলেছে"),
        "Shorten dispatch time and send a dispatch notification so impulse orders are delivered while intent is warm.",
        "ডিসপ্যাচের সময় কমান এবং ডিসপ্যাচ নোটিফিকেশন পাঠান যাতে আগ্রহ থাকতেই ডেলিভারি হয়।",
    ),
)

UNKNOWN = Category(
    "unknown", "Unknown / unrecorded reason", "অজানা / লেখা নেই",
    "seller", True, (),
    "Make the courier return remark a required field in your sheet; unrecorded reasons cannot be fixed.",
    "শিটে কুরিয়ারের রিটার্ন মন্তব্য বাধ্যতামূলক করুন; লেখা না থাকলে সমস্যা ঠিক করা যায় না।",
)

BY_KEY = {c.key: c for c in CATEGORIES}
BY_KEY[UNKNOWN.key] = UNKNOWN
