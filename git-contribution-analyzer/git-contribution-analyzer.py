import os
import subprocess
import git
import re
import argparse

from tqdm import tqdm

TAGS_TO_CHECKOUT = [
    "Second-Assignment",
    "SecondAssignment",
    "Presentation",
    "Release-2",
    "release-2",
    "Final_Release",
    "second-assignment",
]


def clone_repo(repo_url, repo_dir):
    if not os.path.exists(repo_dir):
        # print(f"Cloning repository from {repo_url}...")
        git.Repo.clone_from(repo_url, repo_dir)
    else:
        # print(f"Repository already exists at {repo_dir}. Pulling latest changes...")
        try:
            repo = git.Repo(repo_dir)
            # repo.remotes.origin.pull()
        except git.exc.GitCommandError as e:
            print(f"Error pulling changes for repository {repo_dir}: {e}")
            return False
    return True


def checkout_tag(repo, tags_to_checkout):
    for tag in tags_to_checkout:
        if tag in repo.tags:
            repo.git.checkout(tag)
            # print(f"Checked out tag: {tag}")
            return True
    print(
        f"None of the specified tags found in repository {repo.working_dir}. Available tags are {repo.tags} | Skipping..."
    )
    return False


def get_commit_diff_stats(commit):
    diff_stats = commit.stats
    loc_added = diff_stats.total["insertions"]
    loc_removed = diff_stats.total["deletions"]
    return loc_added, loc_removed


def analyze_commits(repo_dir):
    # print("Analyzing commits...")
    repo = git.Repo(repo_dir)
    contributions = {}

    for commit in repo.iter_commits():
        author = commit.author.name
        if author not in contributions:
            contributions[author] = {
                "commits": 0,
                "loc_added": 0,
                "loc_removed": 0,
                "template_commits": 0,
            }

        contributions[author]["commits"] += 1

        loc_added, loc_removed = get_commit_diff_stats(commit)
        contributions[author]["loc_added"] += loc_added
        contributions[author]["loc_removed"] += loc_removed

        # Check for template commits (you can adjust the pattern to your needs)
        template_pattern = re.compile(r"template", re.IGNORECASE)
        if template_pattern.search(commit.message):
            contributions[author]["template_commits"] += 1

    return contributions


def analyze_team(team_id, repo_url_template, tags_to_checkout):
    repo_url = repo_url_template.format(team_id)
    repo_dir = f"./repo_{team_id}"

    if not clone_repo(repo_url, repo_dir):
        return None

    repo = git.Repo(repo_dir)

    if not checkout_tag(repo, tags_to_checkout):
        return None

    contributions = analyze_commits(repo_dir)

    return contributions


def main():
    parser = argparse.ArgumentParser(
        description="Analyze git contributions for a list of teams."
    )
    parser.add_argument(
        "--url-template",
        required=True,
        help="Template for the repository URL, e.g., 'git@gitlab.example.com:course/project/submission-{}.git'",
    )
    parser.add_argument(
        "--teams", nargs="+", required=True, help="List of team IDs to analyze."
    )
    parser.add_argument(
        "--tags",
        nargs="+",
        default=TAGS_TO_CHECKOUT,
        help="List of tags to checkout.",
    )
    args = parser.parse_args()

    all_contributions = {}

    for team_id in tqdm(args.teams):
        contributions = analyze_team(team_id, args.url_template, args.tags)
        if contributions is not None:
            all_contributions[team_id] = contributions

    markdown_content = "# Overview of all teams:\n"
    for team_id, contributions in all_contributions.items():
        markdown_content += f"\n## Contributions for team {team_id}:\n"
        for author, data in contributions.items():
            markdown_content += (
                f"- **{author}**: {data['commits']} commits, {data['loc_added']} LOC added, "
                f"{data['loc_removed']} LOC removed, {data['template_commits']} template commits\n"
            )

    markdown_content += "\n# Summary of contributions:\n"
    for team_id, contributions in all_contributions.items():
        total_commits = sum(data["commits"] for data in contributions.values())
        total_loc_added = sum(data["loc_added"] for data in contributions.values())
        total_loc_removed = sum(data["loc_removed"] for data in contributions.values())
        total_template_commits = sum(
            data["template_commits"] for data in contributions.values()
        )
        markdown_content += (
            f"\n## Team {team_id}:\n"
            f"- **Total Commits**: {total_commits}\n"
            f"- **Total LOC Added**: {total_loc_added}\n"
            f"- **Total LOC Removed**: {total_loc_removed}\n"
            f"- **Total Template Commits**: {total_template_commits}\n"
        )

    with open("contributions_report.md", "w", encoding="utf-8") as file:
        file.write(markdown_content)


if __name__ == "__main__":
    main()
