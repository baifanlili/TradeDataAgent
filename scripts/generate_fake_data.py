"""Generate synthetic demo data for selected business domains."""

from pathlib import Path

from faker import Faker


def main() -> None:
    fake = Faker("zh_CN")
    output_dir = Path("examples/datasets")
    output_dir.mkdir(parents=True, exist_ok=True)
    sample_supplier = {
        "supplier_name": fake.company(),
        "contact_name": fake.name(),
        "city": fake.city(),
    }
    print(f"Demo supplier sample: {sample_supplier}")
    print("Supported domains planned for v0.1: ecommerce, b2b_trade.")
    print("Full synthetic dataset generation will be implemented in v0.1.")


if __name__ == "__main__":
    main()
