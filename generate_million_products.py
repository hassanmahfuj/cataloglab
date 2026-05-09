#!/usr/bin/env python3
"""Generate 1 million product entries with random sample data for PostgreSQL."""

import uuid
import random
import json
import argparse
from datetime import datetime, timedelta
from pathlib import Path

# ── Product Templates ──────────────────────────────────────────────────────────

MATERIALS = ["100% Cotton", "Polyester Blend", "Organic Cotton", "Bamboo Fabric", "Merino Wool", "Linen", "Silk Blend", "Fleece", "Denim", "Nylon"]
BRANDS_ELECTRONICS = ["ProBook", "VoltEdge", "NovaTech", "ZenithPro", "AeroByte", "CoreMax", "PulseTech", "NexGen", "AlphaChip", "ByteForce"]
CPU_MODELS = ["Intel Core i5-13th Gen", "Intel Core i7-13th Gen", "Intel Core i9-14th Gen", "AMD Ryzen 5 7600", "AMD Ryzen 7 7800X", "AMD Ryzen 9 7950X", "Apple M2", "Apple M3", "Apple M3 Pro", "Qualcomm Snapdragon X"]
SIZES = ["XS", "S", "M", "L", "XL", "XXL"]
COLORS = ["red", "blue", "black", "white", "green", "navy", "gray", "purple", "pink", "orange", "yellow", "teal", "brown", "beige"]
SHOE_SIZES = list(range(6, 14))
RAM_OPTIONS = ["4GB", "8GB", "16GB", "32GB", "64GB"]
STORAGE_OPTIONS = ["128GB SSD", "256GB SSD", "512GB SSD", "1TB SSD", "2TB SSD"]
PHONE_STORAGE = ["64GB", "128GB", "256GB", "512GB", "1TB"]
SCREEN_SIZES = ['"13.3 inch"', '"14 inch"', '"15.6 inch"', '"16 inch"', '"17.3 inch"']
OS_OPTIONS = ["Windows 11", "Windows 11 Pro", "macOS Sonoma", "macOS Ventura", "Ubuntu Linux", "Chrome OS"]
CARE_INSTRUCTIONS = ["Machine wash cold", "Machine wash warm", "Hand wash only", "Dry clean only", "Tumble dry low", "Do not bleach"]
BOOK_FORMATS = ["Hardcover", "Paperback", "eBook", "Audiobook"]
BOOK_GENRES = ["Fiction", "Non-Fiction", "Science Fiction", "Fantasy", "Mystery", "Romance", "Thriller", "Biography", "Self-Help", "History", "Science", "Technology"]
PHONE_BRANDS = ["Galaxy", "iPhone", "Pixel", "OnePlus", "Xiaomi", "Oppo", "Realme", "Vivo"]
FURNITURE_MATERIALS = ["Oak", "Pine", "Walnut", "MDF", "Metal", "Glass", "Marble", "Rattan"]
FURNITURE_COLORS = ["natural", "white", "black", "walnut", "oak", "gray", "navy"]
SUITCASE_SIZES = ["Carry-on 20in", "Medium 24in", "Large 28in", "X-Large 32in"]
FITNESS_TYPES = ["Yoga Mat", "Resistance Band Set", "Dumbbell Set", "Kettlebell", "Jump Rope", "Foam Roller", "Pull-up Bar", "Ab Roller"]
FITNESS_MATERIALS = ["Rubber", "Foam", "Steel", "Silicone", "TPE", "Cork"]

DESCRIPTION_TEMPLATES = [
    "High-quality product designed for everyday use. Combines durability with modern aesthetics.",
    "Premium quality with attention to detail. Perfect for those who value both style and function.",
    "Crafted with care using the finest materials. A must-have for any modern lifestyle.",
    "Engineered for performance and built to last. Ideal for both professionals and enthusiasts.",
    "A versatile addition to your collection. Features exceptional build quality and sleek design.",
    "Designed with the user in mind. Offers unmatched comfort and reliability at a great price.",
    "Top-rated choice among customers. Combines cutting-edge technology with classic appeal.",
    "An excellent value proposition without compromising on quality. Highly recommended.",
    "Award-winning design meets practical functionality. Suitable for all age groups.",
    "Trusted by thousands of satisfied customers worldwide. Backed by our quality guarantee.",
    "The perfect blend of form and function. Made from sustainably sourced materials.",
    "Industry-leading quality at a competitive price point. Available in multiple configurations.",
    "Lightweight yet incredibly durable. Designed to withstand daily wear and tear.",
    "Ergonomically designed for maximum comfort during extended use. Eco-friendly construction.",
    "A best-seller for good reason. Outstanding performance meets elegant design.",
]

TSHIRT_NAMES = [
    "Classic T-Shirt", "Graphic Tee", "Vintage Wash Tee", "Oversized T-Shirt", "Slim Fit Tee",
    "Henley Shirt", "V-Neck Tee", "Pocket Tee", "Striped T-Shirt", "Long Sleeve Tee",
    "Performance Tee", "Athletic T-Shirt", "Triblend Tee", "Heavyweight Tee", "Ringer Tee",
]

LAPTOP_NAMES = [
    "ProBook Laptop", "UltraSlim Notebook", "Gaming Laptop", "Business Notebook", "Creative Studio Laptop",
    "Student Notebook", "Developer Pro Laptop", "CloudBook", "Workstation Laptop", "Enterprise Notebook",
]

SHOE_NAMES = [
    "Running Shoes", "Sneakers", "Walking Shoes", "Training Shoes", "Casual Shoes",
    "Trail Runners", "Cross-Training Shoes", "Basketball Shoes", "Skate Shoes", "Tennis Shoes",
]

PHONE_NAMES = [
    "Pro Max", "Ultra", "Standard", "Plus", "SE",
    "Lite", "Neo", "Flagship", "Mini", "Elite",
]

HEADPHONE_NAMES = [
    "Wireless Over-Ear Headphones", "Noise-Cancelling Headphones", "Studio Monitor Headphones",
    "Sport Earbuds", "True Wireless Earbuds", "Gaming Headset", "Bluetooth Neckband",
    "In-Ear Monitors", "Open-Back Headphones", "Foldable Travel Headphones",
]

BOOK_NAMES = [
    "The Last Horizon", "Echoes of Tomorrow", "Silent Waters", "Beyond the Stars", "The Lost City",
    "Digital Fortress", "The Art of Thinking", "Midnight Sun", "Parallel Worlds", "The Grand Design",
    "Code Breakers", "Deep Work", "Atomic Habits", "The Innovator", "Hidden Patterns",
    "River of Shadows", "The Blueprint", "Rising Storm", "Forgotten Realms", "The Final Chapter",
]

FURNITURE_NAMES = [
    "Dining Table", "Coffee Table", "Bookshelf", "TV Stand", "Desk",
    "Wardrobe", "Side Table", "Console Table", "Shoe Rack", "Display Cabinet",
]

SUITCASE_NAMES = [
    "Hard Shell Suitcase", "Soft Shell Suitcase", "Spinner Luggage", "Travel Case", "Hardside Spinner",
    "Carry-On Suitcase", "Expandable Luggage", "Business Travel Case", "Lightweight Suitcase", "Premium Trunk",
]

PRODUCT_CATEGORIES = [
    ("tshirt", 15),
    ("laptop", 10),
    ("shoes", 10),
    ("phone", 10),
    ("headphones", 10),
    ("book", 15),
    ("furniture", 8),
    ("suitcase", 7),
    ("fitness", 15),
]

CATEGORY_WEIGHTS = [w for _, w in PRODUCT_CATEGORIES]
TOTAL_WEIGHT = sum(CATEGORY_WEIGHTS)


def gen_uuid(n):
    """Generate a deterministic-ish UUID from a counter."""
    return f"{n:08x}-0000-0000-0000-{random.randint(0, 0xffffffff):012x}"


def pick_category():
    r = random.randint(1, TOTAL_WEIGHT)
    cumulative = 0
    for cat, weight in PRODUCT_CATEGORIES:
        cumulative += weight
        if r <= cumulative:
            return cat
    return PRODUCT_CATEGORIES[-1][0]


_variant_counter = 0

def next_variant_id():
    global _variant_counter
    _variant_counter += 1
    return gen_uuid(10000000 + _variant_counter)


def make_product(idx, category):
    product_id = gen_uuid(idx)
    created_at = datetime(2023, 1, 1) + timedelta(days=random.randint(0, 730), hours=random.randint(0, 23), minutes=random.randint(0, 59))
    updated_at = created_at + timedelta(days=random.randint(0, 180), hours=random.randint(0, 23))

    if category == "tshirt":
        name = f"{random.choice(TSHIRT_NAMES)} - {random.choice(['Series ' + str(random.randint(1,99)), 'Model ' + chr(random.randint(65,90)), 'Edition ' + str(random.randint(1,50))])}"
        base_price = round(random.uniform(12.99, 49.99), 2)
        n_sizes = random.randint(2, 5)
        n_colors = random.randint(2, 5)
        sizes = random.sample(SIZES, n_sizes)
        colors = random.sample(COLORS, n_colors)
        attrs = json.dumps({
            "material": random.choice(MATERIALS),
            "care": random.choice(CARE_INSTRUCTIONS),
            "sizes_available": sizes,
            "colors_available": colors,
        })
        variants = []
        for s in sizes:
            for c in colors:
                sku = f"TSHIRT-{s}-{c.upper()}-{idx}"
                price = round(base_price + (0 if s in ["S", "M"] else 2.00 if s in ["L", "XL"] else 3.00), 2)
                stock = random.randint(0, 200)
                variants.append((product_id, sku, json.dumps({"size": s, "color": c}), price, stock))

    elif category == "laptop":
        brand = random.choice(BRANDS_ELECTRONICS)
        base_name = random.choice(LAPTOP_NAMES)
        screen = random.choice(SCREEN_SIZES).strip('"')
        name = f"{brand} {base_name} {screen}"
        base_price = round(random.uniform(599.00, 2499.00), 2)
        cpu = random.choice(CPU_MODELS)
        os_ = random.choice(OS_OPTIONS)
        attrs = json.dumps({
            "brand": brand,
            "cpu": cpu,
            "screen_size": screen,
            "os": os_,
        })
        n_configs = random.randint(2, 4)
        configs = random.sample(list(zip(RAM_OPTIONS, STORAGE_OPTIONS)), min(n_configs, len(RAM_OPTIONS)))
        variants = []
        for ram, storage in configs:
            sku = f"LAPTOP-{ram}-{storage.replace(' ', '')}-{idx}"
            ram_gb = int(ram.replace("GB", ""))
            storage_mult = 1.0
            if "512" in storage:
                storage_mult = 1.3
            elif "1TB" in storage:
                storage_mult = 1.6
            elif "2TB" in storage:
                storage_mult = 2.0
            price = round(base_price * storage_mult * (1 + (ram_gb - 8) * 0.03), 2)
            stock = random.randint(0, 30)
            variants.append((product_id, sku, json.dumps({"ram": ram, "storage": storage}), price, stock))

    elif category == "shoes":
        name = f"{random.choice(['Nike', 'Adidas', 'Puma', 'Reebok', 'New Balance', 'ASICS', 'Skechers', 'Under Armour', 'Brooks', 'Hoka'])} {random.choice(SHOE_NAMES)}"
        base_price = round(random.uniform(49.99, 199.99), 2)
        n_sizes = random.randint(3, 6)
        n_colors = random.randint(2, 4)
        shoe_sizes = sorted(random.sample(SHOE_SIZES, n_sizes))
        colors = random.sample(COLORS, n_colors)
        attrs = json.dumps({
            "material": random.choice(["Mesh", "Leather", "Synthetic", "Canvas", "Knit", "Suede"]),
            "closure": random.choice(["Lace-up", "Slip-on", "Velcro", "BOA"]),
            "sizes_available": shoe_sizes,
            "colors_available": colors,
        })
        variants = []
        for sz in shoe_sizes:
            for c in colors:
                sku = f"SHOE-{sz}-{c.upper()}-{idx}"
                price = round(base_price + (5.00 if sz >= 12 else 0), 2)
                stock = random.randint(0, 100)
                variants.append((product_id, sku, json.dumps({"size": str(sz), "color": c}), price, stock))

    elif category == "phone":
        brand = random.choice(PHONE_BRANDS)
        model_name = random.choice(PHONE_NAMES)
        name = f"{brand} {model_name} {random.randint(1,25)}"
        base_price = round(random.uniform(299.00, 1499.00), 2)
        n_storage = random.randint(2, 4)
        n_colors = random.randint(2, 4)
        storages = random.sample(PHONE_STORAGE, n_storage)
        colors = random.sample(COLORS, n_colors)
        attrs = json.dumps({
            "brand": brand,
            "screen_size": random.choice(["5.8 inch", "6.1 inch", "6.4 inch", "6.7 inch", "6.9 inch"]),
            "battery": random.choice(["3000mAh", "3500mAh", "4000mAh", "4500mAh", "5000mAh", "5500mAh"]),
            "camera": random.choice(["12MP", "48MP", "50MP", "64MP", "108MP", "200MP"]),
        })
        variants = []
        for st in storages:
            for c in colors:
                sku = f"PHONE-{st}-{c.upper()}-{idx}"
                storage_mult = 1 + PHONE_STORAGE.index(st) * 0.12
                price = round(base_price * storage_mult, 2)
                stock = random.randint(0, 80)
                variants.append((product_id, sku, json.dumps({"storage": st, "color": c}), price, stock))

    elif category == "headphones":
        name = f"{random.choice(['SoundMax', 'AudioPro', 'BeatSync', 'BassWave', 'ClearTone', 'SonicPure', 'EarElite', 'NoiseFree'])} {random.choice(HEADPHONE_NAMES)}"
        base_price = round(random.uniform(29.99, 449.99), 2)
        n_colors = random.randint(2, 4)
        colors = random.sample(COLORS, n_colors)
        attrs = json.dumps({
            "brand": name.split()[0],
            "type": random.choice(["Over-Ear", "On-Ear", "In-Ear"]),
            "connectivity": random.choice(["Bluetooth 5.2", "Bluetooth 5.3", "Wired", "Bluetooth + Wired"]),
            "battery_life": random.choice(["8 hours", "12 hours", "20 hours", "30 hours", "40 hours", "60 hours"]),
        })
        variants = []
        for c in colors:
            sku = f"HP-{c.upper()}-{idx}"
            price = base_price
            stock = random.randint(0, 150)
            variants.append((product_id, sku, json.dumps({"color": c}), price, stock))

    elif category == "book":
        title = random.choice(BOOK_NAMES)
        author_first = random.choice(["James", "Sarah", "Michael", "Emily", "David", "Maria", "Robert", "Lisa", "John", "Anna", "Thomas", "Rachel", "Daniel", "Sophie", "Mark"])
        author_last = random.choice(["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Wilson", "Anderson", "Taylor", "Thomas", "Moore"])
        name = f"{title} - {author_first} {author_last}"
        base_price = round(random.uniform(9.99, 39.99), 2)
        n_formats = random.randint(1, 3)
        formats = random.sample(BOOK_FORMATS, n_formats)
        attrs = json.dumps({
            "author": f"{author_first} {author_last}",
            "genre": random.choice(BOOK_GENRES),
            "pages": random.randint(150, 800),
            "publisher": random.choice(["Penguin", "HarperCollins", "Simon & Schuster", "Random House", "O'Reilly", "Wiley", "Pearson", "Hachette", "Macmillan", "Springer"]),
            "isbn": f"978-{random.randint(0,1)}-{random.randint(10000,99999)}-{random.randint(1000,9999)}-{random.randint(0,9)}",
        })
        variants = []
        for fmt in formats:
            sku = f"BOOK-{fmt[:3].upper()}-{idx}"
            fmt_mult = {"Hardcover": 1.3, "Paperback": 1.0, "eBook": 0.7, "Audiobook": 1.1}[fmt]
            price = round(base_price * fmt_mult, 2)
            stock = random.randint(0, 500)
            variants.append((product_id, sku, json.dumps({"format": fmt}), price, stock))

    elif category == "furniture":
        name = f"{random.choice(['HomeCraft', 'WoodWorks', 'NordicHome', 'UrbanLiving', 'ClassicDesign', 'ModernEdge', 'RusticCharm'])} {random.choice(FURNITURE_NAMES)}"
        base_price = round(random.uniform(99.99, 1999.99), 2)
        n_colors = random.randint(2, 4)
        colors = random.sample(FURNITURE_COLORS, n_colors)
        attrs = json.dumps({
            "material": random.choice(FURNITURE_MATERIALS),
            "dimensions": f'{random.randint(40,200)}x{random.randint(30,150)}x{random.randint(30,120)} cm',
            "weight": f"{random.randint(5,80)} kg",
            "assembly": random.choice(["Required", "Pre-assembled", "Partial"]),
        })
        variants = []
        for c in colors:
            sku = f"FURN-{c.upper()}-{idx}"
            price = base_price
            stock = random.randint(0, 40)
            variants.append((product_id, sku, json.dumps({"color": c}), price, stock))

    elif category == "suitcase":
        name = f"{random.choice(['TravelPro', 'Samsonite', 'Delsey', 'Victorinox', 'Rimowa', 'Away', 'Atlantic', 'Traveler'])} {random.choice(SUITCASE_NAMES)}"
        base_price = round(random.uniform(59.99, 599.99), 2)
        n_sizes = random.randint(2, 4)
        sizes = random.sample(SUITCASE_SIZES, n_sizes)
        n_colors = random.randint(2, 3)
        colors = random.sample(COLORS, n_colors)
        attrs = json.dumps({
            "material": random.choice(["Polycarbonate", "ABS", "Aluminum", "Nylon", "Polypropylene"]),
            "wheels": random.choice(["4 Spinner", "2 Wheel"]),
            "lock": random.choice(["TSA Lock", "Combination Lock", "Key Lock", "None"]),
        })
        variants = []
        for sz in sizes:
            for c in colors:
                sku = f"SUIT-{sz.split()[0][:3].upper()}-{c.upper()}-{idx}"
                size_mult = {"Car": 0.7, "Med": 0.9, "Lar": 1.1, "X-L": 1.3}.get(sz[:3], 1.0)
                price = round(base_price * size_mult, 2)
                stock = random.randint(0, 60)
                variants.append((product_id, sku, json.dumps({"size": sz, "color": c}), price, stock))

    elif category == "fitness":
        name = f"{random.choice(['FitPro', 'PowerGrip', 'IronCore', "FlexZone", 'ZenFit', 'ActiveGear', 'StrengthCo'])} {random.choice(FITNESS_TYPES)}"
        base_price = round(random.uniform(9.99, 149.99), 2)
        n_colors = random.randint(1, 3)
        colors = random.sample(COLORS, n_colors)
        weight_options = random.sample(
            ["Light (2-5kg)", "Medium (5-10kg)", "Heavy (10-20kg)", "Extra Heavy (20+kg)"],
            random.randint(1, 3)
        ) if "Dumbbell" in name or "Kettlebell" in name else []
        attrs = json.dumps({
            "material": random.choice(FITNESS_MATERIALS),
            "weight": random.choice(["0.5kg", "1kg", "2kg", "3kg", "5kg", "10kg", "15kg", "20kg"]),
            "dimensions": f'{random.randint(20,200)}x{random.randint(10,100)}x{random.randint(5,50)} cm',
        })
        variants = []
        if weight_options:
            for w in weight_options:
                for c in colors:
                    sku = f"FIT-{w.split()[0][:3].upper()}-{c.upper()}-{idx}"
                    w_mult = 1.0 if "Light" in w else 1.5 if "Medium" in w else 2.0 if "Heavy" in w else 2.8
                    price = round(base_price * w_mult, 2)
                    stock = random.randint(0, 100)
                    variants.append((product_id, sku, json.dumps({"weight": w, "color": c}), price, stock))
        else:
            for c in colors:
                sku = f"FIT-{c.upper()}-{idx}"
                price = base_price
                stock = random.randint(0, 120)
                variants.append((product_id, sku, json.dumps({"color": c}), price, stock))
    else:
        raise ValueError(f"Unknown category: {category}")

    description = random.choice(DESCRIPTION_TEMPLATES)

    enriched_variants = []
    for vid, sku, options, price, stock in variants:
        var_id = next_variant_id()
        var_created = created_at + timedelta(days=random.randint(0, 60), hours=random.randint(0, 23))
        is_active = random.random() > 0.05
        enriched_variants.append((var_id, var_created.isoformat(), is_active, sku, options, price, stock, vid))

    return (product_id, name, description, base_price, attrs, created_at.isoformat(), updated_at.isoformat()), enriched_variants


def escape_sql_str(s):
    return s.replace("'", "''")


def generate_sql(num_products, output_dir, batch_size=10000):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    product_file = output_dir / "01_products.sql"
    variant_file = output_dir / "02_product_variants.sql"

    random.seed(42)

    product_buf = []
    variant_buf = []
    total_variants = 0

    for i in range(1, num_products + 1):
        category = pick_category()
        product, variants = make_product(i, category)
        pid, name, description, base_price, attrs, created_at, updated_at = product

        product_buf.append(
            f"('{pid}', '{escape_sql_str(name)}', '{escape_sql_str(description)}', {base_price}, '{escape_sql_str(attrs)}', '{created_at}', '{updated_at}')"
        )

        for var_id, var_created, is_active, sku, options, price, stock, _ in variants:
            is_active_sql = "TRUE" if is_active else "FALSE"
            variant_buf.append(
                f"('{var_id}', '{var_created}', {is_active_sql}, '{escape_sql_str(sku)}', '{escape_sql_str(options)}', {price}, {stock}, '{pid}')"
            )
            total_variants += 1

        if i % batch_size == 0:
            with open(product_file, "a") as f:
                f.write("INSERT INTO products (id, name, description, base_price, attributes, created_at, updated_at) VALUES\n")
                f.write(",\n".join(product_buf))
                f.write(";\n\n")
            product_buf.clear()

            with open(variant_file, "a") as f:
                f.write("INSERT INTO product_variants (id, created_at, is_active, sku, options, price, stock_qty, product_id) VALUES\n")
                f.write(",\n".join(variant_buf))
                f.write(";\n\n")
            variant_buf.clear()

            print(f"  Progress: {i:,} / {num_products:,} products  ({i * 100 // num_products}%)")

    if product_buf:
        with open(product_file, "a") as f:
            f.write("INSERT INTO products (id, name, description, base_price, attributes, created_at, updated_at) VALUES\n")
            f.write(",\n".join(product_buf))
            f.write(";\n")
        with open(variant_file, "a") as f:
            f.write("INSERT INTO product_variants (id, created_at, is_active, sku, options, price, stock_qty, product_id) VALUES\n")
            f.write(",\n".join(variant_buf))
            f.write(";\n")

    print(f"\nDone! Generated {num_products:,} products with {total_variants:,} variants")
    print(f"Output files:")
    print(f"  {product_file}")
    print(f"  {variant_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate 1M product SQL seed data")
    parser.add_argument("--count", type=int, default=1_000_000, help="Number of products to generate")
    parser.add_argument("--output", type=str, default="./seed_data", help="Output directory for SQL files")
    parser.add_argument("--batch-size", type=int, default=10000, help="Batch size for INSERT statements")
    args = parser.parse_args()
    generate_sql(args.count, args.output, args.batch_size)
