from tests.samples import SAMPLES


def test_example_database(sample_database):
    """Fills the database `example_credentials_api` with every sample record, so it can be browsed."""
    for collection, documents in SAMPLES.items():
        assert sample_database[collection].count_documents({}) == len(documents)
