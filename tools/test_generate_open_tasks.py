#!/usr/bin/env python3

import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_open_tasks import (
    fetch_community_prs,
    fetch_linked_prs,
    fetch_pr_ids_with_linked_issues,
    generate_page,
    is_community_pr,
    make_summary,
    _CommunityPR,
    _Issue,
)


class GenerateOpenTasksTest(unittest.TestCase):
    def test_make_summary_strips_markdown_artifacts(self) -> None:
        body = """
        <!-- template metadata -->
        # Context

        ![screenshot](image.png)

        **DDR memory init code** is a tiny program that runs during early boot.
        """

        self.assertEqual(
            make_summary(body),
            "DDR memory init code is a tiny program that runs during early boot.",
        )

    def test_make_summary_uses_explicit_fallback(self) -> None:
        self.assertEqual(make_summary(""), "No description provided.")

    def test_generate_page_renders_empty_sections_and_comments_header(self) -> None:
        issues: list[_Issue] = [
            {
                "repository": {
                    "nameWithOwner": "flipperdevices/flipperone-linux-build-scripts"
                },
                "title": "Hardware Video Decoding",
                "number": 13,
                "url": "https://github.com/flipperdevices/flipperone-linux-build-scripts/issues/13",
                "body": "Hardware video decoding is currently supported only in BSP kernel.",
                "commentsCount": 10,
            }
        ]

        page = generate_page(
            issues,
            existing_created_at="Thu Apr 01 2077 17:29:37 GMT+0000 (Coordinated Universal Time)",
        )

        self.assertIn("# 🔌 Hardware tasks", page)
        self.assertIn(
            "The Hardware sub-project currently has no open `help wanted` tasks.", page
        )
        self.assertIn("# 🐧 Linux (CPU Software) tasks", page)
        self.assertIn("<p><strong>Comments</strong></p>", page)

    def test_generate_page_collects_issues_from_all_section_repos(self) -> None:
        issues: list[_Issue] = [
            {
                "repository": {"nameWithOwner": "flipperdevices/u-boot"},
                "title": "Bundle a newer zstd",
                "number": 36,
                "url": "https://github.com/flipperdevices/u-boot/issues/36",
                "body": "The bundled zstd is 1.5.2.",
                "commentsCount": 2,
            },
            {
                "repository": {"nameWithOwner": "flipperdevices/flipctl-fonts"},
                "title": "Add a bold font",
                "number": 1,
                "url": "https://github.com/flipperdevices/flipctl-fonts/issues/1",
                "body": "Menus need a bold variant.",
                "commentsCount": 0,
            },
            {
                "repository": {"nameWithOwner": "flipperdevices/flipperzero-firmware"},
                "title": "Not a Flipper One task",
                "number": 4000,
                "url": "https://github.com/flipperdevices/flipperzero-firmware/issues/4000",
                "body": "Should not be listed.",
                "commentsCount": 0,
            },
        ]

        page = generate_page(issues)
        linux = page.split("# 🐧 Linux (CPU Software) tasks", 1)[1].split("***", 1)[0]
        ui = page.split("# 🎨 User Interface tasks", 1)[1].split("***", 1)[0]

        self.assertIn(
            '<a href="https://github.com/flipperdevices/u-boot/issues/36">Bundle a newer zstd</a>',
            linux,
        )
        self.assertIn(
            '<a href="https://github.com/flipperdevices/flipctl-fonts/issues/1">Add a bold font</a>',
            ui,
        )
        self.assertNotIn("Not a Flipper One task", page)

    def test_generate_page_renders_linked_prs(self) -> None:
        issues: list[_Issue] = [
            {
                "repository": {
                    "nameWithOwner": "flipperdevices/flipperone-linux-build-scripts"
                },
                "title": "Hardware Video Decoding",
                "number": 13,
                "url": "https://github.com/flipperdevices/flipperone-linux-build-scripts/issues/13",
                "body": "Hardware video decoding lol.",
                "commentsCount": 10,
                "linkedPRs": [
                    {
                        "number": 99,
                        "url": "https://github.com/flipperdevices/flipperone-linux-build-scripts/pull/99",
                        "title": 'Add "<MPP>" decoder & fixes',
                        "isDraft": True,
                    }
                ],
            }
        ]

        page = generate_page(issues)

        # PR-provided title contains ", <, >, & — all must be HTML-escaped.
        self.assertIn(
            '<p>🔀 <a href="https://github.com/flipperdevices/flipperone-linux-build-scripts/pull/99">#99</a> Add &quot;&lt;MPP&gt;&quot; decoder &amp; fixes (draft)</p>',
            page,
        )

    def test_fetch_linked_prs_parses_nodes(self) -> None:
        payload = {
            "data": {
                "repository": {
                    "issue": {
                        "closedByPullRequestsReferences": {
                            "nodes": [
                                {
                                    "number": 99,
                                    "url": "u",
                                    "title": "t",
                                    "isDraft": True,
                                }
                            ]
                        }
                    }
                }
            }
        }
        with mock.patch("generate_open_tasks.subprocess.run") as run:
            run.return_value = mock.Mock(stdout=json.dumps(payload))
            prs = fetch_linked_prs("flipperdevices/repo", 13)

        self.assertEqual(
            prs,
            payload["data"]["repository"]["issue"]["closedByPullRequestsReferences"][
                "nodes"
            ],
        )
        # owner/repo split correctly passed to gh
        args = run.call_args[0][0]
        self.assertIn("owner=flipperdevices", args)
        self.assertIn("repo=repo", args)
        self.assertIn("number=13", args)

    def test_fetch_linked_prs_handles_missing_issue(self) -> None:
        with mock.patch("generate_open_tasks.subprocess.run") as run:
            run.return_value = mock.Mock(
                stdout=json.dumps({"data": {"repository": {"issue": None}}})
            )
            self.assertEqual(fetch_linked_prs("o/r", 1), [])

    def test_gh_retries_a_failed_call(self) -> None:
        failure = subprocess.CalledProcessError(1, ["gh"], stderr="HTTP 502")
        ok = mock.Mock(stdout=json.dumps({"data": {"repository": {"issue": None}}}))
        with mock.patch("generate_open_tasks.subprocess.run", side_effect=[failure, ok]) as run, \
                mock.patch("generate_open_tasks.time.sleep"):
            self.assertEqual(fetch_linked_prs("o/r", 1), [])
        self.assertEqual(run.call_count, 2)

    def test_gh_gives_up_and_logs_stderr(self) -> None:
        failure = subprocess.CalledProcessError(1, ["gh"], stderr="HTTP 502")
        with mock.patch("generate_open_tasks.subprocess.run", side_effect=failure) as run, \
                mock.patch("generate_open_tasks.time.sleep"), \
                mock.patch("sys.stderr", new_callable=io.StringIO) as err:
            with self.assertRaises(subprocess.CalledProcessError):
                fetch_linked_prs("o/r", 1)
        self.assertEqual(run.call_count, 3)
        self.assertIn("HTTP 502", err.getvalue())

    def test_gh_does_not_retry_when_signed_out(self) -> None:
        failure = subprocess.CalledProcessError(4, ["gh"], stderr="gh auth login")
        with mock.patch("generate_open_tasks.subprocess.run", side_effect=failure) as run, \
                mock.patch("generate_open_tasks.time.sleep") as sleep, \
                mock.patch("sys.stderr", new_callable=io.StringIO):
            with self.assertRaises(subprocess.CalledProcessError):
                fetch_linked_prs("o/r", 1)
        self.assertEqual(run.call_count, 1)
        sleep.assert_not_called()

    def test_is_community_pr_filters_members_and_bots(self) -> None:
        cases: list[tuple[_CommunityPR, bool]] = [
            ({"authorAssociation": "MEMBER", "author": {"login": "a"}}, False),
            ({"authorAssociation": "OWNER", "author": {"login": "b"}}, False),
            ({"authorAssociation": "NONE", "author": {"is_bot": True}}, False),
            ({"authorAssociation": "NONE", "author": {"login": "c"}}, True),
            ({"authorAssociation": "CONTRIBUTOR", "author": {"login": "d"}}, True),
        ]
        for pr, expected in cases:
            with self.subTest(pr=pr):
                self.assertEqual(is_community_pr(pr), expected)

    def test_fetch_pr_ids_with_linked_issues_batches_prs(self) -> None:
        payload = {
            "data": {
                "nodes": [
                    {
                        "id": "PR_1",
                        "closingIssuesReferences": {"totalCount": 0},
                    },
                    {
                        "id": "PR_2",
                        "closingIssuesReferences": {"totalCount": 2},
                    },
                    None,
                ]
            }
        }
        with mock.patch("generate_open_tasks.subprocess.run") as run:
            run.return_value = mock.Mock(stdout=json.dumps(payload))
            linked_ids = fetch_pr_ids_with_linked_issues(
                ["PR_1", "PR_2", "PR_MISSING"]
            )

        self.assertEqual(linked_ids, {"PR_2"})
        run.assert_called_once()
        args = run.call_args[0][0]
        self.assertIn("ids[]=PR_1", args)
        self.assertIn("ids[]=PR_2", args)
        self.assertIn("ids[]=PR_MISSING", args)

    def test_fetch_pr_ids_with_linked_issues_skips_empty_request(self) -> None:
        with mock.patch("generate_open_tasks.subprocess.run") as run:
            self.assertEqual(fetch_pr_ids_with_linked_issues([]), set())
            run.assert_not_called()

    def test_fetch_community_prs_covers_all_section_repos(self) -> None:
        prs = [
            {
                "id": f"PR_{repo}",
                "repository": {"nameWithOwner": f"flipperdevices/{repo}"},
                "number": 1,
                "title": "t",
                "url": "u",
                "author": {"login": "someone"},
                "authorAssociation": "NONE",
            }
            for repo in ("u-boot", "flipctl-slint", "flipperzero-firmware")
        ]
        with mock.patch("generate_open_tasks.subprocess.run") as run:
            run.side_effect = [
                mock.Mock(stdout=json.dumps(prs)),
                mock.Mock(stdout=json.dumps({"data": {"nodes": []}})),
            ]
            result = fetch_community_prs()

        self.assertEqual(
            [pr["repository"]["nameWithOwner"] for pr in result],
            ["flipperdevices/u-boot", "flipperdevices/flipctl-slint"],
        )

    def test_generate_page_renders_community_prs(self) -> None:
        community_prs: list[_CommunityPR] = [
            {
                "repository": {"nameWithOwner": "flipperdevices/flipperone-docs"},
                "number": 356,
                "title": 'Fix "typo" & stuff',
                "url": "https://github.com/flipperdevices/flipperone-docs/pull/356",
                "isDraft": False,
                "commentsCount": 3,
                "author": {"login": "someone"},
                "authorAssociation": "NONE",
            }
        ]

        page = generate_page([], community_prs=community_prs)

        self.assertIn("# 🔀 Community pull requests", page)
        self.assertIn(
            '<p>🔀 <a href="https://github.com/flipperdevices/flipperone-docs/pull/356">flipperone-docs#356</a> Fix &quot;typo&quot; &amp; stuff</p>',
            page,
        )
        self.assertIn("<p>by someone</p>", page)

    def test_generate_page_omits_community_section_when_empty(self) -> None:
        self.assertNotIn("# 🔀 Community pull requests", generate_page([]))


if __name__ == "__main__":
    unittest.main()
