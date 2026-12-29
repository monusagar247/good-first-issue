#!/usr/bin/env python
# -*- coding: utf-8 -*-
import unittest

import toml

from gfi.populate import parse_github_url


class TestParseGithubUrl(unittest.TestCase):
    """Regression tests for strict GitHub repository URL validation."""

    def test_valid_urls(self):
        """Accept exact github.com / www.github.com URLs with or without http(s) scheme."""
        expected = {"owner": "DeepSourceCorp", "name": "good-first-issue"}
        cases = [
            "github.com/DeepSourceCorp/good-first-issue",
            "github.com/DeepSourceCorp/good-first-issue/",
            "www.github.com/DeepSourceCorp/good-first-issue",
            "https://github.com/DeepSourceCorp/good-first-issue",
            "http://github.com/DeepSourceCorp/good-first-issue",
            "https://www.github.com/DeepSourceCorp/good-first-issue",
            "  https://GITHUB.COM/DeepSourceCorp/good-first-issue  ",
        ]
        for url in cases:
            with self.subTest(url=url):
                self.assertEqual(parse_github_url(url), expected)

    def test_rejects_invalid_hosts_and_substrings(self):
        """Reject look-alike hosts, unescaped dot matches, and github.com in paths."""
        cases = [
            "https://evilgithub.com/acme/widget",
            "https://notgithub.com/acme/widget",
            "https://githubXcom/acme/widget",
            "https://example.com/github.com/acme/widget",
            "evilgithub.com/acme/widget",
            "githubXcom/acme/widget",
        ]
        for url in cases:
            with self.subTest(url=url):
                self.assertEqual(parse_github_url(url), {})

    def test_rejects_non_http_schemes(self):
        """Reject non-HTTP(S) schemes."""
        cases = [
            "ftp://github.com/acme/widget",
            "ssh://github.com/acme/widget",
            "javascript://github.com/acme/widget",
            "git://github.com/acme/widget",
        ]
        for url in cases:
            with self.subTest(url=url):
                self.assertEqual(parse_github_url(url), {})

    def test_rejects_missing_or_invalid_segments(self):
        """Reject empty input, missing repo name, and dot/invalid path segments."""
        cases = [
            "",
            "   ",
            "github.com",
            "github.com/",
            "github.com/acme",
            "github.com/acme/",
            "https://github.com/../widget",
            "https://github.com/acme/.",
            "https://github.com/acme/wid get",
        ]
        for url in cases:
            with self.subTest(url=url):
                self.assertEqual(parse_github_url(url), {})

    def test_all_repositories_toml_entries_parse(self):
        """Ensure every existing entry in data/repositories.toml remains valid."""
        repos = toml.load("data/repositories.toml")["repositories"]
        invalid = [entry for entry in repos if not parse_github_url(entry)]
        self.assertEqual(invalid, [])


if __name__ == "__main__":
    unittest.main()
