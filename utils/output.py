import csv
import os

def create_file(filename, rows):
    file_exists = os.path.isfile(filename)

    if not file_exists:
        with open(filename, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(rows)

def generate_issue_ids(issue_id, num_developers):
    issue_ids = []
    for i in range(num_developers):
        issue_ids.append(f"{issue_id}{chr(65 + i)}")

    return issue_ids

def save_strings_to_csv(issueID, title, description, comments, labels, assigned, committers, filename):
    rows = ["IssueID", "Title", "Description", "Comments", "Labels", "Assigned", "Committers"]  # "Diff",
    create_file(filename, rows)

    with open(filename, mode='a', newline='') as file:
        writer = csv.writer(file)
        if len(committers) > 1:
            issue_ids = generate_issue_ids(issueID, len(committers))

        i = 0
        for committer in committers:
            if len(committers) > 1:
                writer.writerow([issue_ids[i], title, description, comments, labels, assigned, committer])
            else:
                writer.writerow([issueID, title, description, comments, labels, assigned, committer])
            i += 1

def save_to_csv(filename, id, original_pick, llm_pick, reasoning):
    rows = ["id", "orignal_pick", "llm_pick", "reasoning"]
    create_file(filename, rows)

    with open(filename, "a") as f:
        read_file = csv.writer(f)
        read_file.writerow([id, original_pick, llm_pick, reasoning])