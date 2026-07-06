"""
Static catalogue definitions for jewellery (Part 1) and clothing (Part 2 - bonus).
Each item points to a local product image stored under /catalogue.
"""

JEWELLERY_CATALOGUE = [
    {
        "id": "ring_gold_band",
        "name": "Classic Gold Band Ring",
        "type": "ring",
        "image": "catalogue/jewellery/classic-gold.jpeg",
        "description": "A plain polished 18k yellow gold band ring, smooth surface, no stones.",
    },
    {
        "id": "ring_diamond_solitaire",
        "name": "Diamond Solitaire Ring",
        "type": "ring",
        "image": "catalogue/jewellery/ring_diamond_solitaire.png",
        "description": "A silver/platinum band with a single round-cut diamond solitaire setting.",
    },
    {
        "id": "bracelet_silver_chain",
        "name": "Silver Chain Bracelet",
        "type": "bracelet",
        "image": "catalogue/jewellery/bracelet_silver_chain.png",
        "description": "A delicate sterling silver chain-link bracelet with a small clasp.",
    },
    {
        "id": "necklace_pendant",
        "name": "Gold Pendant Necklace",
        "type": "necklace",
        "image": "catalogue/jewellery/necklace_pendant.png",
        "description": "A thin gold chain necklace with a small teardrop pendant.",
    },
    {
        "id": "earring_hoop",
        "name": "Gold Hoop Earrings",
        "type": "earring",
        "image": "catalogue/jewellery/earring_hoop.png",
        "description": "A pair of medium-sized polished gold hoop earrings.",
    },
    {
        "id": "earring_studs",
        "name": "Pearl Stud Earrings",
        "type": "earring",
        "image": "catalogue/jewellery/earring_studs.png",
        "description": "A pair of round white pearl stud earrings on a small gold post.",
    },
]

CLOTHING_CATALOGUE = [
    {
        "id": "top_white_shirt",
        "name": "White Button-Up Shirt",
        "type": "top",
        "image": "catalogue/clothing/top_white_shirt.png",
        "description": "A crisp white cotton button-up collared shirt, long sleeves.",
    },
    {
        "id": "dress_red_summer",
        "name": "Red Summer Dress",
        "type": "dress",
        "image": "catalogue/clothing/dress_red_summer.png",
        "description": "A red sleeveless knee-length summer dress with a fitted waist.",
    },
    {
        "id": "trousers_black_formal",
        "name": "Black Formal Trousers",
        "type": "trousers",
        "image": "catalogue/clothing/trousers_black_formal.png",
        "description": "Tailored black formal straight-fit trousers.",
    },
    {
        "id": "top_denim_jacket",
        "name": "Blue Denim Jacket",
        "type": "top",
        "image": "catalogue/clothing/top_denim_jacket.png",
        "description": "A classic blue denim jacket with button front and collar.",
    },
    {
        "id": "dress_black_evening",
        "name": "Black Evening Dress",
        "type": "dress",
        "image": "catalogue/clothing/dress_black_evening.png",
        "description": "An elegant black knee-length evening dress, fitted silhouette.",
    },
]


def find_item(catalogue, item_id):
    for item in catalogue:
        if item["id"] == item_id:
            return item
    return None