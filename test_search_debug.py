# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core.storage_service import StorageService
from collections import defaultdict

storage = StorageService()

# user_id=7 is "rg"
user_id = 7

# Step 1: Get user's keywords
user_keywords = set(storage.get_user_search_keywords(user_id))
print("rg(uid=7) keywords:", user_keywords)

# Step 2: Get all search records
all_records = storage.get_all_search_records()
user_keyword_map = defaultdict(set)
for record in all_records:
    user_keyword_map[record.user_id].add(record.keyword)

print("\nAll users' keywords:")
for uid, keywords in sorted(user_keyword_map.items()):
    print("  uid=%d: %s" % (uid, keywords))

# Step 3: Find common keywords with each user
print("\nCommon keywords check:")
for uid, keywords in user_keyword_map.items():
    if uid == user_id:
        continue
    common = user_keywords & keywords
    if common:
        new_kws = keywords - user_keywords
        print("  uid=%d common=%s, new=%s" % (uid, common, new_kws))

# Step 4: Check products matching new keywords
print("\nProduct title matching:")
co_occurrence = defaultdict(int)
for uid, keywords in user_keyword_map.items():
    common = user_keywords & keywords
    if common and uid != user_id:
        new_keywords = keywords - user_keywords
        for new_kw in new_keywords:
            co_occurrence[new_kw] += len(common)

print("co_occurrence:", dict(co_occurrence))

if co_occurrence:
    user_product_ids = {p.product_id for p in storage.get_user_recommended_products(user_id)}
    print("user's own product_ids:", user_product_ids)
    
    all_products = storage.get_all_products()
    for kw, count in sorted(co_occurrence.items(), key=lambda x: -x[1])[:10]:
        matches = []
        for p in all_products:
            if p.product_id not in user_product_ids:
                if kw in (p.title or "") or kw in (p.tags_model or ""):
                    matches.append(p.product_id)
        print("  keyword=[%s] co_count=%d, matching_products=%s" % (kw, count, matches))

storage.conn.close()
