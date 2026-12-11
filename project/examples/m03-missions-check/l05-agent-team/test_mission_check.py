from mission_check import check_mission


def test_alles_erlaubt():
    assert check_mission(6.0, 5.8) == "Erlaubt"


def test_startmasse_genau_auf_der_grenze():
    assert check_mission(8.0, 6.5) == "Erlaubt"


def test_wind_zu_stark():
    assert check_mission(14.0, 5.8) == "Nicht erlaubt: Wind 14 m/s über dem Grenzwert 12 m/s"


def test_wind_knapp_zu_stark():
    assert check_mission(12.5, 5.8) == "Nicht erlaubt: Wind 12.5 m/s über dem Grenzwert 12 m/s"


def test_startmasse_zu_hoch():
    assert check_mission(6.0, 7.0) == "Nicht erlaubt: Startmasse 7 kg außerhalb 3.8 bis 6.5 kg"


def test_wind_passt_zur_reisegeschwindigkeit():
    assert check_mission(10.0, 5.8, 16.0) == "Erlaubt"


def test_wind_zu_stark_fuer_reisegeschwindigkeit():
    assert check_mission(10.0, 5.8, 12.0) == "Nicht erlaubt: Wind 10 m/s zu stark für 12 m/s Reisegeschwindigkeit"


def test_wind_genau_75_prozent():
    assert check_mission(9.0, 5.8, 12.0) == "Nicht erlaubt: Wind 9 m/s zu stark für 12 m/s Reisegeschwindigkeit"
