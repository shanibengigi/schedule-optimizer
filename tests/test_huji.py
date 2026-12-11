from domains.huji import ms_to_minutes

def test_ms_to_minutes_1():
    result = ms_to_minutes(43200000)
    assert result == 720

def test_ms_to_minutes_2():
    result = ms_to_minutes(50400000)
    assert result == 840