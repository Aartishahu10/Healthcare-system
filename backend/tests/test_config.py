from app.config import normalize_database_url


def test_database_url_removes_escaped_and_real_line_breaks():
    url = (
        "mysql+pymysql://user:password@gateway01.ap-northeast\\\\n"
        "1.prod.aws.tidbcloud.com:4000/test"
    )
    assert normalize_database_url(url) == (
        "mysql+pymysql://user:password@gateway01.ap-northeast"
        "1.prod.aws.tidbcloud.com:4000/test"
    )


def test_database_url_removes_actual_newlines():
    url = "mysql+pymysql://user:password@host\n.example.com/test"
    assert normalize_database_url(url) == (
        "mysql+pymysql://user:password@host.example.com/test"
    )
