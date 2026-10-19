# 吕正旗策划制作，grok负责实现

from diffquill.providers.fake import FakeProvider


def test_fake_commit_path():
    p = FakeProvider(commit_message="fix: handle empty staged diff")
    out = p.complete(
        "You write Conventional Commits messages.",
        "Staged diff:\n\n```\ndiff --git a/x\n```\n\nWrite the commit message.",
    )
    assert out.startswith("fix:")


def test_fake_readme_path():
    p = FakeProvider(readme_text="# Hello\n")
    out = p.complete("Draft a README.", "Project files listed here.")
    assert out.startswith("# Hello")
