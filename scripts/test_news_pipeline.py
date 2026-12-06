import datetime as dt, unittest
from news_pipeline import canonical, parse_feed, select, validate
class PipelineTests(unittest.TestCase):
    def test_urls(self):
        self.assertEqual(canonical("https://www.openai.com/index/test/?x=1"),"https://openai.com/index/test")
        with self.assertRaises(ValueError): canonical("https://openai.com.evil.test/")
    def test_feed_and_duplicates(self):
        now=dt.datetime(2026,12,6,tzinfo=dt.timezone.utc)
        rss=b"<rss><channel><item><title>Example</title><link>https://openai.com/index/test/</link><pubDate>Sat, 05 Dec 2026 10:00:00 GMT</pubDate><description>Public example with sufficient text for a feed summary.</description></item></channel></rss>"
        rows=parse_feed(rss,"OpenAI",now)
        self.assertEqual(len(rows),1)
        self.assertIsNone(select(rows,{rows[0]["url"]}))
        self.assertEqual(select(rows+rows,set())["title"],"Example")
        self.assertEqual(parse_feed(rss,"Google AI",now),[])
    def test_language_guard(self):
        text="공식 발표를 확인하고 내용을 정리합니다"
        s={"caption":text,"voice":text,"visual":text}
        good={"title":text,"summary":text,"facts":[text]*3,"practical":text,"caution":text,"shorts":{"hook":text,"scenes":[s]*3,"cta":text}}
        self.assertEqual(validate(good),good)
        short={"caption":"핵심 소식","voice":text,"visual":"텍스트 카드"}
        good["shorts"]["scenes"]=[short]*3
        self.assertEqual(validate(good),good)
        with self.assertRaises(ValueError): validate(dict(good,shorts=dict(good["shorts"],scenes=[dict(short,caption="English")]*3)))
        with self.assertRaises(ValueError): validate(dict(good,title="English title"))
if __name__=="__main__": unittest.main()
