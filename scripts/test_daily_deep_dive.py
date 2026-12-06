import unittest
from daily_deep_dive import check_deep_dive,enhance_template
class DeepDiveTests(unittest.TestCase):
    def setUp(self):
        self.rows=[{"kind":k,"heading":"가상 뉴스 해설","body":"이 문장은 가상 시험용입니다. 실제 뉴스의 사실을 확인한 내용이 아니며 발행해서는 안 됩니다."} for k in ("background","concept","meaning")]
    def test_structure(self):
        self.assertEqual(check_deep_dive(self.rows),self.rows)
    def test_missing_context(self):
        self.rows[0]["kind"]="comparison"
        with self.assertRaises(ValueError):check_deep_dive(self.rows)
    def test_markup(self):
        self.rows[0]["body"]+="<script>"
        with self.assertRaises(ValueError):check_deep_dive(self.rows)
    def test_current_production_template(self):
        s="function showNewsArticle(n){if(Array.isArray(n.deepDive)){} } .dd-metrics{}"
        self.assertEqual(enhance_template(s),s)
    def test_template(self):
        s=enhance_template("add('h2','어떻게 활용할까?');")
        self.assertIn("n.deepDive",s)
        self.assertNotIn("innerHTML",s)
if __name__=="__main__":unittest.main()
