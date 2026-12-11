from mydb.database import Database


def test_parse_line_keeps_commas_in_the_value(tmp_path):
    db = Database(str(tmp_path))
    assert db.parse_line("list,milk,bread,eggs\n") == ("list", "milk,bread,eggs")


def test_parse_line_without_line_break(tmp_path):
    db = Database(str(tmp_path))
    assert db.parse_line("theme,dark") == ("theme", "dark")
