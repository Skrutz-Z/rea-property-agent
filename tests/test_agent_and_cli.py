from pathlib import Path

import pytest

from rea_agent import Listing, Preferences
from rea_agent.agent import answer
from rea_agent.cli import main
from rea_agent.fair_housing import FairHousingError
from rea_agent.listings import load_listings

SAMPLE = Path(__file__).resolve().parent.parent / "examples" / "listings.csv"


@pytest.fixture(scope="module")
def listings():
    return load_listings(SAMPLE)


def test_loads_sample_listings(listings):
    assert len(listings) == 40
    assert all(isinstance(listing, Listing) for listing in listings)


def test_top_and_why_are_consistent(listings):
    prefs = Preferences()
    top = answer("top 1", listings, prefs)
    assert "score" in top
    listing_id = next(listing.id for listing in listings if listing.address in top)
    assert "pts" in answer(f"why {listing_id}", listings, prefs)


def test_compare_and_mortgage(listings):
    assert "price:" in answer("compare 1 and 2", listings, Preferences())
    assert "per month" in answer("mortgage 1 down 20 rate 6.5 years 30", listings, Preferences())


def test_unknown_question_gets_help(listings):
    assert "I can't answer that" in answer("write me a poem", listings, Preferences())


def test_agent_refuses_protected_question(listings):
    with pytest.raises(FairHousingError):
        answer("top 3 but no families with kids", listings, Preferences())


def test_cli_rank_and_exit_codes(capsys):
    assert main(["rank", "--csv", str(SAMPLE), "--max-price", "600000", "--top", "2"]) == 0
    assert "score" in capsys.readouterr().out
    assert main(["rank", "--csv", str(SAMPLE), "--max-price", "1"]) == 2


def test_cli_fair_housing_exit_code(capsys):
    assert main(["ask", "--csv", str(SAMPLE), "top 3 excluding religious groups"]) == 4


def test_invalid_csv_exits_three(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("id,address\n1,x\n")
    assert main(["rank", "--csv", str(bad)]) == 3


def test_rejects_duplicate_and_out_of_range(tmp_path):
    from rea_agent.listings import load_listings as load

    header = "id,address,city,price,beds,baths,sqft,school_rating,commute_min\n"
    dup = tmp_path / "dup.csv"
    dup.write_text(header + "1,a,c,100,1,1,500,5,10\n1,b,c,100,1,1,500,5,10\n")
    with pytest.raises(ValueError, match="duplicate"):
        load(dup)
    rating = tmp_path / "rating.csv"
    rating.write_text(header + "1,a,c,100,1,1,500,11,10\n")
    with pytest.raises(ValueError, match="school_rating"):
        load(rating)
