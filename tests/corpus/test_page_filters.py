from langid32.corpus.page_filters import page_excluder
from langid32.common.settings import load_config


def test_leipzig_news_rules():
    rule = load_config()["acquisition"]["source_rules"]["leipzig_news"]
    hr, sl = page_excluder(rule, "hr"), page_excluder(rule, "sl")
    assert hr("http://www.dnevniavaz.ba/vijesti/1") == "host"
    assert hr("http://www.setimes.com/cocoon/setimes/xhtml/sr_Latn/features/a.htm") == "language_url_pattern"
    assert hr("http://www.setimes.com/cocoon/setimes/xhtml/hr/features/a.htm") is None
    assert hr("http://www.dnevni-list.ba/clanak/1") is None          # Croatian-language outlet in BiH stays
    assert hr("http://www.sbiportal.hr/komentari04d3.html") == "url_pattern"
    assert sl("http://www.example.si/forum/x") == "url_pattern"       # forums excluded for every language
    assert sl("http://www.dnevniavaz.ba/vijesti/1") is None           # outlet list is hr-only
    assert hr(None) is None and hr("") is None


def test_fineweb2_serbian_domains_blocked_for_hr_only():
    rule = load_config()["acquisition"]["source_rules"]["fineweb2"]
    hr, sl = page_excluder(rule, "hr"), page_excluder(rule, "sl")
    assert hr("https://www.visitsubotica.rs/en/page") == "host_suffix"
    assert hr("https://zoomue.rs/x") == "host_suffix"
    assert hr("https://www.jutarnji.hr/vijesti/1") is None
    assert hr("https://example.com/rs/page") is None                  # path, not domain
    assert hr("https://news.rs.example.com/a") is None                # suffix only matches the domain end
    assert sl("https://www.visitsubotica.rs/en/page") is None
