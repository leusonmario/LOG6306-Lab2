import logging
import time
import traceback
from datetime import datetime

import requests

from utils import output

# VARIABLES
OUTPUT_SAMPLE = "sample_issues_test.csv"
GITHUB_API = ""
PER_PAGE_RESULTS = 100
MAX_PAGES = 1
headers = {
    "Authorization": f"token {GITHUB_API}",
}


def get_user(user_link):
    response = requests.get(user_link, headers=headers)
    user_request_info = response.json()

    return user_request_info

def get_pull_request_information(pull_link):
    response = requests.get(pull_link, headers=headers)
    pull_request_info = response.json()

    return pull_request_info

def get_commiters(pull_link):
    commiters = []

    return commiters

def get_comments(pull_comments):
    comments = []

    return comments

def index_pull_request(pull_request_data: dict):
    try:
        pull_request_id: str = str(pull_request_data['number'])

        if 'pull_request' in pull_request_data:
            pull_data = get_pull_request_information(pull_request_data['pull_request']['url'])

            if 'merged_at' in pull_data and pull_data['merged_at'] is not None:
                assignees = []
                for assignee in pull_request_data['assignees']:
                    if assignee['type'] == "User":
                        assignees.append(assignee['login'])

                labels = []
                for label in pull_request_data['labels']:
                    if 'description' in label and label['description'] is not None:
                        labels.append(label['name']+" - "+label['description'])
                    else:
                        labels.append(label['name'])

                comments = get_comments(pull_request_data['comments_url'])

                committers = get_commiters(pull_data['commits_url'])

                output.save_strings_to_csv(pull_request_data['number'], pull_request_data['title'], pull_request_data['body'], str(comments),
                                           str(labels), str(assignees), committers, OUTPUT_SAMPLE)

    except Exception as e:
        print("Could not store pull request " % pull_request_id)
        print(e)
        logging.error(traceback.format_exc())

def fetch_issues(owner: str, repository: str, from_date: datetime, to_date: datetime, per_page: int) -> list:
    page = 0
    all_results = []

    while page < MAX_PAGES:
        url = f"https://api.github.com/repos/{owner}/{repository}/issues"
        params = {
            "state": "all",
            "since": from_date.isoformat(),
            "per_page": per_page,
            "page": page
        }

        response = requests.get(url, headers=headers, params=params)

        if response.status_code == 403 and "X-RateLimit-Reset" in response.headers:
            reset_time = int(response.headers["X-RateLimit-Reset"])
            sleep_duration = reset_time - int(time.time()) + 1
            print(f"\nRate limit hit. Sleeping for {sleep_duration} seconds...")
            time.sleep(max(sleep_duration, 1))
            continue

        if response.status_code != 200:
            print(f"\nError: {response.status_code} - {response.text}")
            break

        data = response.json()
        if not data:
            break

        for item in data:
            created_at = datetime.strptime(item["created_at"], "%Y-%m-%dT%H:%M:%SZ")
            if created_at > to_date:
                continue

            all_results.append(item)

        page += 1
        print(f"Fetched page {page} with {len(data)} items.")

    return all_results

def get_and_store(owner: str, repository: str):
    from_date = datetime(year=2023, month=10, day=1)
    to_date = datetime.now()

    print("Loading issue data from %s/%s. From %s to %s" % (owner, repository, from_date, to_date))
    all_issues = fetch_issues(owner, repository, from_date, to_date, PER_PAGE_RESULTS)

    for issue in all_issues:
        index_pull_request(issue)

if __name__ == "__main__":
    get_and_store(owner="kubernetes", repository="kubernetes")
