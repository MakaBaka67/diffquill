# 吕正旗策划制作，grok负责实现

from diffquill.prompts import commit_system, readme_system


def test_language_switches():
    assert "Chinese" in commit_system("zh")
    assert "English" in commit_system("en")
    assert "Chinese" in readme_system("zh")
