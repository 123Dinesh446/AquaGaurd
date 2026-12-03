from parser import parse_pond_message


def test_english_message():
    result = parse_pond_message(
        "pH 7.8, salinity 15, temperature 31, DO 3.5, water looks green"
    )

    assert result["ph"] == 7.8
    assert result["salinity"] == 15
    assert result["temperature"] == 31
    assert result["do"] == 3.5
    assert "green" in result["observations"]


def test_telugu_digits():
    result = parse_pond_message(
        "pH ౭.౮, salinity ౧౫, temperature ౩౧, DO ౩.౫"
    )

    assert result["ph"] == 7.8
    assert result["salinity"] == 15
    assert result["temperature"] == 31
    assert result["do"] == 3.5


def test_missing_values():
    result = parse_pond_message("pH 7.9, DO 5")

    assert "salinity" in result["missing"]
    assert "temperature" in result["missing"]


def test_foul_smell():
    result = parse_pond_message(
        "pH 8, salinity 18, temperature 30, DO 5, foul smell"
    )

    assert "foul smell" in result["observations"]


def test_shrimp_surface():
    result = parse_pond_message(
        "pH 8, salinity 18, temperature 30, DO 5, shrimp swimming at surface"
    )

    assert "shrimp swimming at surface" in result["observations"]