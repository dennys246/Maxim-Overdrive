---
version: 1
id: an-owner-lan-endpoint-must-have-a-private-link-local-or
slug: an-owner-lan-endpoint-must-have-a-private-link-local-or
title: An owner_lan endpoint must have a private, link-local or CGNAT address
date: '2026-11-21'
legacy:
  rows:
  - log: inference_placement
    position: 12
    id_cell: —
    owner_section: ''
who: owner
owner_section: unknown
---
Kept by the owner: an `owner_lan` endpoint must have a private, link-local or CGNAT address, and `http://` to one needs `cleartext: true` (IG §7). Load failures wait on the same placement (§2.7). Cache pairing covers only the shared prefix (§4.2).
