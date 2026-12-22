from steady.adapters.seed import load_universe


def test_the_stock_list_has_about_500_distinct_stocks():
    universe = load_universe()
    assert len(universe) == 501
    assert len({listing.symbol for listing in universe}) == 501
    assert all(listing.name and listing.industry for listing in universe)
